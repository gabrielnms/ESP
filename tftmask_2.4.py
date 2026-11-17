# DIAGNOSTICO COMPLETO - ESP32 + ST7789 V5.2
# Instrumenta o driver em tempo de execucao, sem editar st7789.py.
# Mantem as mesmas frases, posicoes, cores, icones, fontes e intervalos do teste original.

from machine import Pin, SPI, I2C
import st7789
import time
import dht
import gc
from ds3231 import DS3231

DIAG_CYCLES = 6

# ---------------------------------------------------------------------------
# 1) Instrumentacao: cronometra funcoes com tempo inclusivo e exclusivo.
# INCLUSIVO = tempo total da funcao, incluindo chamadas internas instrumentadas.
# PROPRIO   = tempo da funcao menos o tempo gasto nas chamadas internas medidas.
# ---------------------------------------------------------------------------
_PROFILE = {}
_STACK = []
_COUNTS = {}
_PATCHED_INSTANCE_METHODS = []
_PATCHED_MODULE_FUNCTIONS = []


def _counter_add(name, value=1):
    _COUNTS[name] = _COUNTS.get(name, 0) + value


def _profile_call(name, original, args, kwargs):
    start = time.ticks_us()
    frame = [name, 0]
    _STACK.append(frame)
    try:
        result = original(*args, **kwargs)
    finally:
        elapsed = time.ticks_diff(time.ticks_us(), start)
        child_time = frame[1]
        _STACK.pop()

        stat = _PROFILE.get(name)
        if stat is None:
            # [chamadas, tempo inclusivo us, tempo proprio us, maximo us]
            stat = [0, 0, 0, 0]
            _PROFILE[name] = stat
        stat[0] += 1
        stat[1] += elapsed
        own_time = elapsed - child_time
        if own_time < 0:
            own_time = 0
        stat[2] += own_time
        if elapsed > stat[3]:
            stat[3] = elapsed

        if _STACK:
            _STACK[-1][1] += elapsed
    return result


def _wrap_instance_method(obj, name, before=None, after=None):
    original = getattr(obj, name)

    def wrapped(*args, **kwargs):
        if before is not None:
            before(args, kwargs)
        result = _profile_call(name, original, args, kwargs)
        if after is not None:
            after(args, kwargs, result)
        return result

    setattr(obj, name, wrapped)
    _PATCHED_INSTANCE_METHODS.append(name)


def _wrap_module_function(module, name):
    original = getattr(module, name)

    def wrapped(*args, **kwargs):
        return _profile_call(name, original, args, kwargs)

    setattr(module, name, wrapped)
    _PATCHED_MODULE_FUNCTIONS.append((module, name, original))


# ---------------------------------------------------------------------------
# 2) Medicao direta do SPI: tempo real dentro de spi.write() e bytes enviados.
# ---------------------------------------------------------------------------
class _SPIProbe:
    def __init__(self, original_spi):
        self.original_spi = original_spi
        self.calls = 0
        self.bytes = 0
        self.total_us = 0
        self.max_us = 0

    def write(self, data):
        self.calls += 1
        self.bytes += len(data)
        start = time.ticks_us()
        try:
            return _profile_call("SPI.write", self.original_spi.write, (data,), {})
        finally:
            elapsed = time.ticks_diff(time.ticks_us(), start)
            self.total_us += elapsed
            if elapsed > self.max_us:
                self.max_us = elapsed


# ---------------------------------------------------------------------------
# 3) Abertura/leitura dos arquivos .mask medida separadamente.
# ---------------------------------------------------------------------------
_REAL_OPEN = open


class _MaskFileProbe:
    def __init__(self, handle):
        self.handle = handle

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.handle.close()
        return False

    def read(self, size=-1):
        start = time.ticks_us()
        try:
            data = self.handle.read(size)
            return data
        finally:
            _counter_add("MASK_READ_CALLS")
            elapsed = time.ticks_diff(time.ticks_us(), start)
            _counter_add("MASK_READ_US", elapsed)
            if 'data' in locals():
                _counter_add("MASK_READ_BYTES", len(data))


def _profiled_open(path, mode="r", *args, **kwargs):
    is_mask = str(path).endswith(".mask") and mode == "rb"
    if not is_mask:
        return _REAL_OPEN(path, mode, *args, **kwargs)

    start = time.ticks_us()
    handle = _REAL_OPEN(path, mode, *args, **kwargs)
    _counter_add("MASK_OPEN_CALLS")
    _counter_add("MASK_OPEN_US", time.ticks_diff(time.ticks_us(), start))
    return _MaskFileProbe(handle)


# ---------------------------------------------------------------------------
# 4) Hardware: mesma configuracao e mesmo programa de teste.
# ---------------------------------------------------------------------------
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
rtc = DS3231(i2c)

sensor = dht.DHT11(Pin(15))
temperatura = "--.-"
umidade = "--.-"
ultimo_dht = time.ticks_ms() - 2000

spi = SPI(
    2,
    baudrate=40000000,
    polarity=1,
    phase=1,
    sck=Pin(18),
    mosi=Pin(23)
)

tft = st7789.ST7789(
    spi,
    240,
    280,
    reset=Pin(4),
    dc=Pin(2),
    cs=Pin(5)
)

init_start = time.ticks_us()
tft.init()
init_us = time.ticks_diff(time.ticks_us(), init_start)

# Instala o medidor SPI sem alterar o arquivo st7789.py.
_spi_probe = _SPIProbe(tft.spi)
tft.spi = _spi_probe

# Categoriza os bytes de pixels enviados por write_data().
def _before_write_data(args, kwargs):
    data = args[0]
    count = len(data)
    if tft._window_active:
        if tft._rendering_text:
            _counter_add("TEXT_PIXEL_BYTES", count)
            _counter_add("TEXT_PIXEL_WRITES")
        elif tft._history_suspended:
            _counter_add("FILL_PIXEL_BYTES", count)
            _counter_add("FILL_PIXEL_WRITES")
        else:
            _counter_add("GRAPHIC_PIXEL_BYTES", count)
            _counter_add("GRAPHIC_PIXEL_WRITES")


def _before_register(args, kwargs):
    txt = args[0]
    x = args[1]
    y = args[2]
    scale = args[3] if len(args) > 3 else kwargs.get("scale", 1)
    font = args[4] if len(args) > 4 else kwargs.get("font", 1)
    found = None
    for region in tft._text_regions:
        if (region["origin_x"] == x and region["origin_y"] == y and
                region["scale"] == scale and region["font"] == font):
            found = region
            break
    if found is None:
        _counter_add("REGION_NEW")
    elif found["text"] == txt:
        _counter_add("REGION_UNCHANGED")
    else:
        _counter_add("REGION_TEXT_CHANGED")


def _before_glyph_spans(args, kwargs):
    font = args[0]
    char = args[1]
    scale = args[3]
    suffix = "_F{}".format(font)
    if (font, char, scale) in tft._glyph_span_cache:
        _counter_add("GLYPH_CACHE_HIT")
        _counter_add("GLYPH_CACHE_HIT" + suffix)
    else:
        _counter_add("GLYPH_CACHE_MISS")
        _counter_add("GLYPH_CACHE_MISS" + suffix)


def _before_mask_fill(args, kwargs):
    length = args[0]
    if length in tft._mask_fill_cache:
        _counter_add("MASK_FILL_CACHE_HIT")
    else:
        _counter_add("MASK_FILL_CACHE_MISS")


def _before_color_line(args, kwargs):
    color = args[0]
    if color in tft._text_color_cache:
        _counter_add("COLOR_CACHE_HIT")
    else:
        _counter_add("COLOR_CACHE_MISS")


def _after_groups(args, kwargs, result):
    _counter_add("TEXT_GROUPS", len(result))
    area = 0
    for group in result:
        area += (group[2] - group[0]) * (group[3] - group[1])
    _counter_add("TEXT_GROUP_AREA_PIXELS", area)


def _after_history_lookup(args, kwargs, result):
    if result is not None:
        _counter_add("ICON_HISTORY_BUFFER_REUSE")
    else:
        _counter_add("ICON_HISTORY_BUFFER_NEW")


# Driver methods: nenhum algoritmo e substituido; apenas envolvidos por cronometro.
_wrap_instance_method(tft, "write_cmd")
_wrap_instance_method(tft, "write_data", before=_before_write_data)
_wrap_instance_method(tft, "set_window")
_wrap_instance_method(tft, "fill")
_wrap_instance_method(tft, "fill_rect")
_wrap_instance_method(tft, "draw_icon")
_wrap_instance_method(tft, "text")
_wrap_instance_method(tft, "register_text_region", before=_before_register)
_wrap_instance_method(tft, "_get_glyph_spans", before=_before_glyph_spans)
_wrap_instance_method(tft, "_mask_fill", before=_before_mask_fill)
_wrap_instance_method(tft, "_build_mask_runs")
_wrap_instance_method(tft, "_find_history_buffer", after=_after_history_lookup)
_wrap_instance_method(tft, "_find_text_region")
_wrap_instance_method(tft, "_text_rects_merge")
_wrap_instance_method(tft, "_begin_draw_history")
_wrap_instance_method(tft, "_capture_draw_history")
_wrap_instance_method(tft, "_store_draw_history")
_wrap_instance_method(tft, "_close_pending_history")
_wrap_instance_method(tft, "_queue_text_region")
_wrap_instance_method(tft, "_begin_text_frame")
_wrap_instance_method(tft, "_end_text_frame")
_wrap_instance_method(tft, "draw_text_buffer")
_wrap_instance_method(tft, "_build_text_groups", after=_after_groups)
_wrap_instance_method(tft, "_get_text_color_line", before=_before_color_line)
_wrap_instance_method(tft, "_build_text_paint_rows")
_wrap_instance_method(tft, "_render_text_regions")

# Funcoes globais usadas internamente por register_text_region().
_wrap_module_function(st7789, "get_font_data")
_wrap_module_function(st7789, "get_glyph_data")

# intercepta open() somente para arquivos de mascara do proprio driver.
_MODULE_HAD_OPEN = hasattr(st7789, "open")
_MODULE_OLD_OPEN = getattr(st7789, "open", None)
st7789.open = _profiled_open

# ---------------------------------------------------------------------------
# 5) Mede a preparacao inicial separadamente (fill + icone fixo).
# ---------------------------------------------------------------------------
setup_fill_start = time.ticks_us()
tft.fill(st7789.ORANGE)
setup_fill_us = time.ticks_diff(time.ticks_us(), setup_fill_start)

setup_icon_start = time.ticks_us()
tft.draw_icon(
    "chat 2thermometer.mask",
    150, 100,
    48, 48,
    st7789.BLUE,
    st7789.ORANGE
)
setup_icon_us = time.ticks_diff(time.ticks_us(), setup_icon_start)

# A preparacao fica fora das estatisticas dos ciclos, mas seus tempos acima
# sao preservados. A coleta de lixo ocorre antes da primeira medicao.
gc.collect()
_PROFILE = {}
_STACK = []
_COUNTS = {}
_PATCHED_INSTANCE_METHODS = []
_PATCHED_MODULE_FUNCTIONS = []
_spi_probe.calls = 0
_spi_probe.bytes = 0
_spi_probe.total_us = 0
_spi_probe.max_us = 0
mem_start = gc.mem_free()

print("DIAGNOSTICO COMPLETO ST7789 V5.2")
print("Instrumentacao no script; st7789.py nao foi alterado.")
print("INIT={} ms | FILL={} ms | ICONE_FIXO={} ms".format(
    init_us / 1000, setup_fill_us / 1000, setup_icon_us / 1000
))
print("Iniciando {} ciclos; o primeiro inclui caches frios.".format(DIAG_CYCLES))

# ---------------------------------------------------------------------------
# 6) Executa o mesmo ciclo original, agora com medicao detalhada.
# ---------------------------------------------------------------------------
_TOTAL_CYCLE_US = 0
_TOTAL_SLEEP_US = 0
_TOTAL_DHT_US = 0
_TOTAL_RTC_US = 0
_TOTAL_ICON_US = 0
_TOTAL_TEXT_US = 0

for ciclo in range(1, DIAG_CYCLES + 1):
    counts_before = _COUNTS.copy()
    profile_before = {}
    for key in _PROFILE:
        profile_before[key] = _PROFILE[key][0]
    ciclo_inicio = time.ticks_us()
    dht_us = 0
    rtc_us = 0
    icon1_us = 0
    text1_us = 0
    icon2_us = 0
    text2_us = 0
    sleep_us = 0

    if time.ticks_diff(time.ticks_ms(), ultimo_dht) >= 2000:
        etapa = time.ticks_us()
        sensor.measure()
        temperatura = "{:.1f}".format(sensor.temperature())
        umidade = "{:.1f}".format(sensor.humidity())
        ultimo_dht = time.ticks_ms()
        dht_us = time.ticks_diff(time.ticks_us(), etapa)

    etapa = time.ticks_us()
    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.GREEN,
        st7789.ORANGE
    )
    icon1_us = time.ticks_diff(time.ticks_us(), etapa)

    etapa = time.ticks_us()
    a, m, d, dow, h, mi, s = rtc.datetime()
    hora = "{:02d}:{:02d}:{:02d}".format(h, mi, s)
    data = "{:02d}/{:02d}/{}".format(d, m, a)
    rtc_us = time.ticks_diff(time.ticks_us(), etapa)

    etapa = time.ticks_us()
    with tft.text_frame():
        tft.text(hora, 50, 5, st7789.GREEN, 2)
        tft.text(data, 170, 5, st7789.RED, 2)

        tft.text("TEMP: " + temperatura, 5, 30, st7789.YELLOW)
        tft.text("UMID: " + umidade, 5, 45, st7789.YELLOW)

        tft.text("DISPLAY", 100, 30, st7789.ORANGE)
        tft.text("MICRO", 185, 30, st7789.BLUE)

        tft.text("SENSOR", 150, 60, st7789.RED)
        tft.text("TESTE 2", 5, 80, st7789.ORANGE)
        tft.text("12345", 170, 80, st7789.YELLOW)

        tft.text("TEMPERATURA", 80, 120, st7789.BLUE, font=2)
        tft.text("PRESSAO", 90, 120, st7789.GREEN)

        tft.text("HYDROGEN", 5, 140, st7789.RED)
        tft.text("ENERGIA", 90, 140, st7789.ORANGE)

        tft.text("TESTE 3", 5, 160, st7789.YELLOW)
        tft.text("ABC 123", 155, 160, st7789.BLUE)

        tft.text("GOOD DAY", 5, 190, st7789.GREEN)
        tft.text("MOTOR", 165, 190, st7789.RED)

        tft.text("Arial Rounded", 5, 210, st7789.ORANGE, font=3)
        tft.text("ESP32 OK", 145, 210, st7789.YELLOW)

        tft.text("Fonte 5x7", 5, 235, st7789.BLUE, font=2)
        tft.text("123456", 165, 235, st7789.GREEN)

        tft.text("Arial Regular!", 5, 260, st7789.RED, font=1)
        tft.text("WORLD!", 170, 260, st7789.ORANGE)
    text1_us = time.ticks_diff(time.ticks_us(), etapa)

    etapa = time.ticks_us()
    time.sleep(0.5)
    sleep_us += time.ticks_diff(time.ticks_us(), etapa)

    etapa = time.ticks_us()
    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.BLACK,
        st7789.ORANGE
    )
    icon2_us = time.ticks_diff(time.ticks_us(), etapa)

    etapa = time.ticks_us()
    with tft.text_frame():
        tft.text(hora, 50, 5, st7789.BLACK, 2)
        tft.text(data, 170, 5, st7789.GREEN, 2)

        tft.text("DISPLAY", 100, 30, st7789.BLUE)
        tft.text("MICRO", 185, 30, st7789.YELLOW)

        tft.text("SENSOR", 150, 60, st7789.GREEN)
        tft.text("TESTE 2", 5, 80, st7789.BLUE)
        tft.text("12345", 170, 80, st7789.RED)

        tft.text("TEMPERATURA", 80, 120, st7789.GREEN, font=2)
        tft.text("PRESSAO", 90, 120, st7789.WHITE)

        tft.text("HYDROGEN", 5, 140, st7789.ORANGE)
        tft.text("ENERGIA", 90, 140, st7789.BLUE)

        tft.text("TESTE 3", 5, 160, st7789.RED)
        tft.text("ABC 123", 155, 160, st7789.GREEN)

        tft.text("GOOD DAY", 5, 190, st7789.YELLOW)
        tft.text("MOTOR", 165, 190, st7789.BLUE)

        tft.text("Arial Rounded", 5, 210, st7789.YELLOW, font=3)
        tft.text("ESP32 OK", 145, 210, st7789.ORANGE)

        tft.text("Fonte 5x7", 5, 235, st7789.BLACK, font=2)
        tft.text("123456", 165, 235, st7789.YELLOW)

        tft.text("Arial Regular!", 5, 260, st7789.BLUE, font=1)
        tft.text("WORLD!", 170, 260, st7789.RED)
    text2_us = time.ticks_diff(time.ticks_us(), etapa)

    etapa = time.ticks_us()
    time.sleep(0.5)
    sleep_us += time.ticks_diff(time.ticks_us(), etapa)

    ciclo_us = time.ticks_diff(time.ticks_us(), ciclo_inicio)
    etapas_us = dht_us + rtc_us + icon1_us + text1_us + icon2_us + text2_us + sleep_us
    outros_us = ciclo_us - etapas_us
    if outros_us < 0:
        outros_us = 0

    _TOTAL_CYCLE_US += ciclo_us
    _TOTAL_SLEEP_US += sleep_us
    _TOTAL_DHT_US += dht_us
    _TOTAL_RTC_US += rtc_us
    _TOTAL_ICON_US += icon1_us + icon2_us
    _TOTAL_TEXT_US += text1_us + text2_us

    print("CICLO {} | DHT={} RTC={} ICON1={} TEXTO1={} ICON2={} TEXTO2={} ESPERA={} OUTROS={} TOTAL={} ms".format(
        ciclo,
        dht_us // 1000,
        rtc_us // 1000,
        icon1_us // 1000,
        text1_us // 1000,
        icon2_us // 1000,
        text2_us // 1000,
        sleep_us // 1000,
        outros_us // 1000,
        ciclo_us // 1000
    ))
    print("  REGIOES neste ciclo: novas={} alteradas={} iguais={} | glyph hit/miss={}/{} | planos criados={} | RAM livre={} bytes".format(
        _COUNTS.get("REGION_NEW", 0) - counts_before.get("REGION_NEW", 0),
        _COUNTS.get("REGION_TEXT_CHANGED", 0) - counts_before.get("REGION_TEXT_CHANGED", 0),
        _COUNTS.get("REGION_UNCHANGED", 0) - counts_before.get("REGION_UNCHANGED", 0),
        (_COUNTS.get("GLYPH_CACHE_HIT", 0) - counts_before.get("GLYPH_CACHE_HIT", 0)),
        (_COUNTS.get("GLYPH_CACHE_MISS", 0) - counts_before.get("GLYPH_CACHE_MISS", 0)),
        (_PROFILE.get("_build_text_paint_rows", [0])[0] - profile_before.get("_build_text_paint_rows", 0)),
        gc.mem_free()
    ))

# ---------------------------------------------------------------------------
# 7) Relatorio final: custos internos, cache, SPI, historico e memoria.
# ---------------------------------------------------------------------------
print("\n========== TEMPOS INTERNOS DO DRIVER ==========")
print("Funcao: chamadas | inclusivo ms | proprio ms | maior chamada ms")

_REPORT_ORDER = [
    "draw_icon", "_render_text_regions", "_build_text_groups",
    "_build_text_paint_rows", "register_text_region", "_build_mask_runs",
    "_get_glyph_spans", "_mask_fill", "get_glyph_data", "get_font_data",
    "draw_text_buffer", "text", "_end_text_frame", "_queue_text_region",
    "_capture_draw_history", "_store_draw_history", "_begin_draw_history",
    "_find_history_buffer", "_find_text_region", "_text_rects_merge",
    "_close_pending_history", "set_window",
    "write_data", "write_cmd", "_get_text_color_line", "fill", "fill_rect"
]

for name in _REPORT_ORDER:
    stat = _PROFILE.get(name)
    if stat is not None:
        print("{:<25} {:>5} | {:>9.2f} | {:>8.2f} | {:>8.2f}".format(
            name, stat[0], stat[1] / 1000, stat[2] / 1000, stat[3] / 1000
        ))

print("\n========== SPI E VOLUME DE DADOS ==========")
spi_stat = _PROFILE.get("SPI.write", [0, 0, 0, 0])
processing_us = _TOTAL_CYCLE_US - _TOTAL_SLEEP_US
spi_share = 0
if processing_us > 0:
    spi_share = (spi_stat[1] * 100) // processing_us
print("SPI.write: chamadas={} bytes={} tempo={} ms maior={} ms | {}% do processamento medido".format(
    _spi_probe.calls, _spi_probe.bytes,
    spi_stat[1] // 1000, spi_stat[3] // 1000, spi_share
))
print("Soma dos ciclos: total={} ms; esperas programadas={} ms; processamento restante={} ms".format(
    _TOTAL_CYCLE_US // 1000, _TOTAL_SLEEP_US // 1000, processing_us // 1000
))
print("Etapas externas: DHT={} ms RTC={} ms | icones={} ms | quadros de texto={} ms".format(
    _TOTAL_DHT_US // 1000, _TOTAL_RTC_US // 1000,
    _TOTAL_ICON_US // 1000, _TOTAL_TEXT_US // 1000
))
print("Pixels de TEXTO: {} bytes em {} escritas".format(
    _COUNTS.get("TEXT_PIXEL_BYTES", 0), _COUNTS.get("TEXT_PIXEL_WRITES", 0)
))
print("Pixels de ICONES/DESENHOS: {} bytes em {} escritas".format(
    _COUNTS.get("GRAPHIC_PIXEL_BYTES", 0), _COUNTS.get("GRAPHIC_PIXEL_WRITES", 0)
))
print("Pixels de FILL: {} bytes em {} escritas".format(
    _COUNTS.get("FILL_PIXEL_BYTES", 0), _COUNTS.get("FILL_PIXEL_WRITES", 0)
))
print("Arquivos MASK: aberturas={} tempo_abertura={} ms leituras={} bytes={} tempo_leitura={} ms".format(
    _COUNTS.get("MASK_OPEN_CALLS", 0),
    _COUNTS.get("MASK_OPEN_US", 0) // 1000,
    _COUNTS.get("MASK_READ_CALLS", 0),
    _COUNTS.get("MASK_READ_BYTES", 0),
    _COUNTS.get("MASK_READ_US", 0) // 1000
))

print("\n========== CACHE E RECONSTRUCAO DE TEXTO ==========")
print("Glyph: hits={} misses={} entradas={}".format(
    _COUNTS.get("GLYPH_CACHE_HIT", 0),
    _COUNTS.get("GLYPH_CACHE_MISS", 0),
    len(tft._glyph_span_cache)
))
print("Preenchimento de mascara: hits={} misses={} entradas={}".format(
    _COUNTS.get("MASK_FILL_CACHE_HIT", 0),
    _COUNTS.get("MASK_FILL_CACHE_MISS", 0),
    len(tft._mask_fill_cache)
))
print("Linhas de cor: hits={} misses={} entradas={}".format(
    _COUNTS.get("COLOR_CACHE_HIT", 0),
    _COUNTS.get("COLOR_CACHE_MISS", 0),
    len(tft._text_color_cache)
))
for font_id in (1, 2, 3):
    print("  Fonte {}: glyph hits={} misses={}".format(
        font_id,
        _COUNTS.get("GLYPH_CACHE_HIT_F{}".format(font_id), 0),
        _COUNTS.get("GLYPH_CACHE_MISS_F{}".format(font_id), 0)
    ))
print("Planos de pintura construidos={} grupos processados={} area acumulada={} pixels".format(
    _PROFILE.get("_build_text_paint_rows", [0])[0],
    _COUNTS.get("TEXT_GROUPS", 0),
    _COUNTS.get("TEXT_GROUP_AREA_PIXELS", 0)
))

region_pixels = 0
region_runs = 0
visible_regions = 0
font_regions = {1: [0, 0, 0], 2: [0, 0, 0], 3: [0, 0, 0]}
for region in tft._text_regions:
    area = region["width"] * region["height"]
    runs_count = len(region["runs"]) // 4
    region_pixels += area
    region_runs += runs_count
    if region.get("visible", False):
        visible_regions += 1
    font_id = region["font"]
    if font_id in font_regions:
        font_regions[font_id][0] += 1
        font_regions[font_id][1] += area
        font_regions[font_id][2] += runs_count

print("Regioes de texto={} visiveis={} pixels de mascara={} runs={}".format(
    len(tft._text_regions), visible_regions, region_pixels, region_runs
))
for font_id in (1, 2, 3):
    values = font_regions[font_id]
    print("  Fonte {}: regioes={} area={} pixels runs={}".format(
        font_id, values[0], values[1], values[2]
    ))
print("Caches finais: glyph={} mask_fill={} paint_plan={} color={}".format(
    len(tft._glyph_span_cache), len(tft._mask_fill_cache),
    len(tft._text_paint_cache), len(tft._text_color_cache)
))

print("\n========== HISTORICO GRAFICO E RAM ==========")
print("Historico: retangulos={} bytes={} limite={} indisponiveis={}".format(
    len(tft._draw_history), tft._history_bytes, tft._history_limit,
    len(tft._history_unavailable)
))
print("Buffer linha={} bytes | buffer base={} bytes".format(
    len(tft._text_line_buffer), len(tft._text_base_line)
))
mem_end = gc.mem_free()
print("GC: livre_inicio={} bytes livre_final={} bytes diferenca={} bytes alocados_final={} bytes".format(
    mem_start, mem_end, mem_start - mem_end, gc.mem_alloc()
))
# Restaura tudo que foi interceptado durante o diagnostico. Assim, nem mesmo
# a sessao atual fica com metodos do driver substituidos apos o relatorio.
for method_name in _PATCHED_INSTANCE_METHODS:
    try:
        delattr(tft, method_name)
    except AttributeError:
        pass

for module, function_name, original_function in _PATCHED_MODULE_FUNCTIONS:
    setattr(module, function_name, original_function)

if _MODULE_HAD_OPEN:
    st7789.open = _MODULE_OLD_OPEN
else:
    try:
        delattr(st7789, "open")
    except AttributeError:
        pass

tft.spi = _spi_probe.original_spi
print("\nFIM DO DIAGNOSTICO. Instrumentacao removida; st7789.py permaneceu intacto.")
