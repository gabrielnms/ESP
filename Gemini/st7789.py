from micropython import const
import micropython
import time
from array import array
from font_bitmap import FONT_1, FONT_3
#Codigo otimizado pelo GEMINI

# ==============================================================================
# GUIA RAPIDO (HELP) - MODULO st7789
# ==============================================================================
# Constantes de cores (RGB565) acessiveis via st7789.<COR>:
#   st7789.BLACK   | st7789.WHITE  | st7789.RED    | st7789.GREEN
#   st7789.BLUE    | st7789.ORANGE | st7789.YELLOW
#
# Fontes disponiveis no parametro font=<id>:
#   font=1 -> FONT_1 (fonte bitmap do font_bitmap.py, layout por linhas)
#   font=2 -> FONT_2 (fonte 5x7 interna do driver, layout por colunas)
#   font=3 -> FONT_3 (fonte bitmap do font_bitmap.py, layout por linhas)
#
# ------------------------------------------------------------------------------
# 1. INICIALIZACAO DO DISPLAY
# ------------------------------------------------------------------------------
# tft = st7789.ST7789(spi, width, height, reset, dc, cs)
#   - spi    : objeto machine.SPI configurado (ex: SPI(2, baudrate=60000000, ...))
#   - width  : largura logica da tela em pixels (ex: 240)
#   - height : altura logica da tela em pixels (ex: 280)
#   - reset  : objeto machine.Pin de reset (ex: Pin(4))
#   - dc     : objeto machine.Pin data/command (ex: Pin(2))
#   - cs     : objeto machine.Pin chip select (ex: Pin(5))
#
# tft.init()
#   - Executa o reset de hardware e envia os comandos iniciais do controlador ST7789.
#
# tft.reset_display()
#   - Aciona apenas o pulso fisico no pino de reset do display.
#
# ------------------------------------------------------------------------------
# 2. PREENCHIMENTO E PIXELS
# ------------------------------------------------------------------------------
# tft.fill(color)
#   - Preenche a tela inteira com uma cor (ex: tft.fill(st7789.RED)).
#   - Define essa cor como fundo padrao e limpa o historico grafico anterior.
#
# tft.fill_rect(x, y, w, h, color)
#   - Desenha um retangulo solido a partir de (x, y) com largura w e altura h.
#
# tft.pixel(x, y, color)
#   - Desenha um unico pixel na coordenada (x, y) com a cor informada.
#
# ------------------------------------------------------------------------------
# 3. TEXTOS E QUADROS DE TEXTO
# ------------------------------------------------------------------------------
# tft.text(txt, x, y, color, scale=1, font=1)
#   - Escreve a string txt na posicao (x, y) com a cor color.
#   - scale : multiplicador de tamanho inteiro (>= 1; padrao 1).
#   - font  : id da fonte (1, 2 ou 3; padrao 1).
#   - Se houver desenho/icone no historico atras do texto, recompoe o fundo sem
#     deixar bloco solido; se mudar de cor a cada ciclo, gera efeito de piscar.
#
# with tft.text_frame():
#   - Agrupa varias chamadas tft.text(...) e envia os quadros ao final do bloco.
#
# tft.text_off(txt, x, y, scale=1, font=1)
#   - Oculta uma regiao de texto ja registrada e recompoe o fundo/sobreposicoes.
#
# tft.draw_char(x, y, char, color)
#   - Desenha um caractere unico usando a fonte interna 5x7 (FONT).
#
# ------------------------------------------------------------------------------
# 4. ICONES COM MASCARA E IMAGENS RAW
# ------------------------------------------------------------------------------
# tft.draw_icon(mask_path, x, y, width, height, color_objeto, color_fundo=None)
#   - mask_path    : caminho do arquivo binario .mask gerado pelo conversor de imagem.
#   - x, y         : posicao superior esquerda do icone na tela (ex: 90, 100).
#   - width, height: dimensoes do icone em pixels (ex: 48, 48).
#   - color_objeto : cor principal aplicada ao icone (ex: st7789.GREEN).
#   - color_fundo  : cor de fundo opcional; se omitido (None) ou usar outra cor para que o icone tenho um fudo diferente.
#
# tft.draw_rgb565(path, x, y, width, height)
#   - Le um arquivo binario bruto em formato RGB565 e envia em blocos para (x, y)
#     com dimensoes width x height.
# ==============================================================================

# Driver ST7789 - V6.2 (Viper completo + draw_icon com fundo opcional)
_SWRESET = const(0x01)
_SLPOUT  = const(0x11)
_COLMOD  = const(0x3A)
_MADCTL  = const(0x36)
_CASET   = const(0x2A)
_RASET   = const(0x2B)
_RAMWR   = const(0x2C)
_DISPON  = const(0x29)

# Cores (RGB565)
BLACK  = 0x0000
WHITE  = 0xffff
RED    = 0xe800
GREEN  = 0x07e0
BLUE   = 0x001f
ORANGE = 0xfd20
YELLOW = 0xffe0

FONT = {
    "A": [0x7E, 0x11, 0x11, 0x11, 0x7E],
    "B": [0x7F, 0x49, 0x49, 0x49, 0x36],
    "C": [0x3E, 0x41, 0x41, 0x41, 0x22],
    "D": [0x7F, 0x41, 0x41, 0x22, 0x1C],
    "E": [0x7F, 0x49, 0x49, 0x49, 0x41],
    "F": [0x7F, 0x09, 0x09, 0x09, 0x01],
    "G": [0x3E, 0x41, 0x49, 0x49, 0x7A],
    "H": [0x7F, 0x08, 0x08, 0x08, 0x7F],
    "I": [0x00, 0x41, 0x7F, 0x41, 0x00],
    "J": [0x20, 0x40, 0x41, 0x3F, 0x01],
    "K": [0x7F, 0x08, 0x14, 0x22, 0x41],
    "L": [0x7F, 0x40, 0x40, 0x40, 0x40],
    "M": [0x7F, 0x02, 0x0C, 0x02, 0x7F],
    "N": [0x7F, 0x04, 0x08, 0x10, 0x7F],
    "O": [0x3E, 0x51, 0x49, 0x45, 0x3E],
    "P": [0x7F, 0x09, 0x09, 0x09, 0x06],
    "Q": [0x3E, 0x41, 0x51, 0x21, 0x5E],
    "R": [0x7F, 0x09, 0x19, 0x29, 0x46],
    "S": [0x46, 0x49, 0x49, 0x49, 0x31],
    "T": [0x01, 0x01, 0x7F, 0x01, 0x01],
    "U": [0x3F, 0x40, 0x40, 0x40, 0x3F],
    "V": [0x1F, 0x20, 0x40, 0x20, 0x1F],
    "W": [0x7F, 0x20, 0x18, 0x20, 0x7F],
    "X": [0x63, 0x14, 0x08, 0x14, 0x63],
    "Y": [0x07, 0x08, 0x70, 0x08, 0x07],
    "Z": [0x61, 0x51, 0x49, 0x45, 0x43],

    "a": [0x20, 0x54, 0x54, 0x54, 0x78],
    "b": [0x7F, 0x48, 0x44, 0x44, 0x38],
    "c": [0x38, 0x44, 0x44, 0x44, 0x20],
    "d": [0x38, 0x44, 0x44, 0x48, 0x7F],
    "e": [0x38, 0x54, 0x54, 0x54, 0x18],
    "f": [0x08, 0x7E, 0x09, 0x01, 0x02],
    "g": [0x0C, 0x52, 0x52, 0x52, 0x3E],
    "h": [0x7F, 0x08, 0x04, 0x04, 0x78],
    "i": [0x00, 0x44, 0x7D, 0x40, 0x00],
    "j": [0x20, 0x40, 0x44, 0x3D, 0x00],
    "k": [0x7F, 0x10, 0x28, 0x44, 0x00],
    "l": [0x00, 0x41, 0x7F, 0x40, 0x00],
    "m": [0x7C, 0x04, 0x18, 0x04, 0x78],
    "n": [0x7C, 0x08, 0x04, 0x04, 0x78],
    "o": [0x38, 0x44, 0x44, 0x44, 0x38],
    "p": [0x7C, 0x14, 0x14, 0x14, 0x08],
    "q": [0x08, 0x14, 0x14, 0x18, 0x7C],
    "r": [0x7C, 0x08, 0x04, 0x04, 0x08],
    "s": [0x48, 0x54, 0x54, 0x54, 0x20],
    "t": [0x04, 0x3F, 0x44, 0x40, 0x20],
    "u": [0x3C, 0x40, 0x40, 0x20, 0x7C],
    "v": [0x1C, 0x20, 0x40, 0x20, 0x1C],
    "w": [0x3C, 0x40, 0x30, 0x40, 0x3C],
    "x": [0x44, 0x28, 0x10, 0x28, 0x44],
    "y": [0x0C, 0x50, 0x50, 0x50, 0x3C],
    "z": [0x44, 0x64, 0x54, 0x4C, 0x44],

    "0": [0x3E, 0x51, 0x49, 0x45, 0x3E],
    "1": [0x00, 0x42, 0x7F, 0x40, 0x00],
    "2": [0x62, 0x51, 0x49, 0x45, 0x42],
    "3": [0x21, 0x41, 0x45, 0x4B, 0x31],
    "4": [0x18, 0x14, 0x12, 0x7F, 0x10],
    "5": [0x27, 0x45, 0x45, 0x45, 0x39],
    "6": [0x3C, 0x4A, 0x49, 0x49, 0x30],
    "7": [0x01, 0x71, 0x09, 0x05, 0x03],
    "8": [0x36, 0x49, 0x49, 0x49, 0x36],
    "9": [0x06, 0x49, 0x49, 0x29, 0x1E],

    " ": [0x00, 0x00, 0x00, 0x00, 0x00],
    "!": [0x00, 0x00, 0x5F, 0x00, 0x00],
    ".": [0x00, 0x60, 0x60, 0x00, 0x00],
    ",": [0x00, 0x40, 0x20, 0x00, 0x00],
    ":": [0x00, 0x36, 0x36, 0x00, 0x00],
    "-": [0x08, 0x08, 0x08, 0x08, 0x08],
    "+": [0x08, 0x08, 0x3E, 0x08, 0x08],
    "/": [0x20, 0x10, 0x08, 0x04, 0x02],
    "?": [0x02, 0x01, 0x51, 0x09, 0x06]
}

FONT_2 = {
    "glyphs": FONT,
    "width": 5,
    "height": 7,
    "line_height": 7,
    "spacing": 1,
    "layout": "columns",
}

FONTS = {
    1: FONT_1,
    2: FONT_2,
    3: FONT_3,
}


# Funcoes nativas Viper para manipulacao direta da RAM em velocidade de C
@micropython.viper
def _viper_fill16(buf_ptr: ptr16, count: int, color_be: int):
    for i in range(count):
        buf_ptr[i] = color_be


@micropython.viper
def _viper_copy16(dst_ptr: ptr16, src_ptr: ptr16, count: int):
    for i in range(count):
        dst_ptr[i] = src_ptr[i]


@micropython.viper
def _viper_apply_runs(buf_ptr: ptr16, runs_ptr: ptr16, num_runs: int,
                      stride: int, off_x: int, off_y: int,
                      clip_w: int, clip_h: int, color_be: int):
    idx = 0
    for _ in range(num_runs):
        ry = int(runs_ptr[idx]) + off_y
        rx = int(runs_ptr[idx + 1]) + off_x
        rlen = int(runs_ptr[idx + 2])
        idx += 3

        if ry < 0 or ry >= clip_h:
            continue
        x0 = rx if rx > 0 else 0
        x1 = rx + rlen
        if x1 > clip_w:
            x1 = clip_w
        if x0 < x1:
            row_start = ry * stride + x0
            n = x1 - x0
            for k in range(n):
                buf_ptr[row_start + k] = color_be


@micropython.viper
def _viper_blend_mask(dst_ptr: ptr16, mask_ptr: ptr8, total: int,
                      fg_r: int, fg_g: int, fg_b: int,
                      bg_r: int, bg_g: int, bg_b: int):
    for i in range(total):
        alpha = int(mask_ptr[i])
        inv = 255 - alpha
        r = (fg_r * alpha + bg_r * inv + 127) // 255
        g = (fg_g * alpha + bg_g * inv + 127) // 255
        b = (fg_b * alpha + bg_b * inv + 127) // 255
        pix = (r << 11) | (g << 5) | b
        dst_ptr[i] = ((pix & 0xFF) << 8) | (pix >> 8)


def get_font_data(font_id):
    if font_id not in FONTS:
        raise ValueError("Fonte nao cadastrada: {}".format(font_id))
    return FONTS[font_id]


def get_glyph_data(font_id, char):
    font_data = get_font_data(font_id)
    glyph = font_data["glyphs"].get(char)
    if glyph is None:
        return None

    if isinstance(glyph, (list, tuple, bytearray)):
        glyph_width = font_data["width"]
        glyph_height = font_data["height"]
        bitmap = glyph
        x_offset = 0
        y_offset = 0
        advance = glyph_width + font_data.get("spacing", 0)
    elif isinstance(glyph, dict):
        bitmap = glyph["bitmap"]
        glyph_width = glyph["width"]
        glyph_height = glyph["height"]
        x_offset = glyph.get("x_offset", 0)
        y_offset = glyph.get("y_offset", 0)
        advance = glyph.get("advance", glyph_width + font_data.get("spacing", 0))
    else:
        raise ValueError("Formato de caractere invalido: {}".format(char))

    return {
        "bitmap": bitmap,
        "width": glyph_width,
        "height": glyph_height,
        "x_offset": x_offset,
        "y_offset": y_offset,
        "advance": advance,
        "layout": font_data.get("layout", "columns"),
        "line_height": font_data.get("line_height", font_data["height"]),
    }


class ST7789:
    def __init__(self, spi, width, height, reset, dc, cs):
        self.spi = spi
        self.width = width
        self.height = height
        self.reset = reset
        self.dc = dc
        self.cs = cs

        self.cs(1)
        self.dc(1)
        self.x_offset = 0
        self.y_offset = 20

        self._window_active = False
        self._window_x0 = 0
        self._window_y0 = 0
        self._window_width = 0
        self._window_height = 0
        self._text_regions = {}

        self._text_line_buffer = bytearray(8192)
        self._rendering_text = False
        self._fill_color = BLACK

        self._history_limit = 48 * 1024
        self._history_bytes = 0
        self._draw_history = []
        self._history_unavailable = []
        self._history_pending = None
        self._history_suspended = False
        self._history_version = 0

        self._text_frame_depth = 0
        self._text_frame_dirty = []
        self._text_order_counter = 0

        self._icon_cache = {}
        self._glyph_runs_cache = {}
        self._cmd_buf1 = bytearray(1)
        self._cmd_buf4 = bytearray(4)

    def write_cmd(self, cmd):
        self._window_active = False
        self._cmd_buf1[0] = cmd
        self.cs(0)
        self.dc(0)
        self.spi.write(self._cmd_buf1)
        self.cs(1)
        if cmd == _RAMWR:
            self._window_active = True

    def write_data(self, data):
        if self._window_active and not self._rendering_text:
            if not self._history_suspended:
                self._capture_draw_history(data)

        self.cs(0)
        self.dc(1)
        self.spi.write(data)
        self.cs(1)

    def _close_pending_history(self):
        pending = self._history_pending
        if pending is None:
            return
        if pending['received'] != pending['expected']:
            rect = pending['rect']
            if rect not in self._history_unavailable:
                self._history_unavailable.append(rect)
        self._history_pending = None

    def _find_history_buffer(self, x, y, width, height):
        rect = (x, y, width, height)
        for old_rect, pixels in reversed(self._draw_history):
            if old_rect == rect and isinstance(pixels, bytearray):
                if len(pixels) == width * height * 2:
                    return pixels
        return None

    def _begin_draw_history(self):
        self._close_pending_history()
        x = self._window_x0
        y = self._window_y0
        w = self._window_width
        h = self._window_height
        expected = w * h * 2
        if expected <= 0:
            return

        rect = (x, y, w, h)
        reusable = self._find_history_buffer(x, y, w, h)
        old_size = len(reusable) if reusable is not None else 0
        available = self._history_limit - self._history_bytes + old_size
        skip = reusable is None and expected > available
        if skip and rect not in self._history_unavailable:
            self._history_unavailable.append(rect)

        self._history_pending = {
            'rect': rect,
            'expected': expected,
            'received': 0,
            'data': None,
            'reuse': False,
            'skip': skip,
        }

    def _store_draw_history(self, rect, pixels):
        x, y, w, h = rect
        x1 = x + w
        y1 = y + h
        kept = []
        kept_bytes = 0

        for old_rect, old_pixels in self._draw_history:
            ox, oy, ow, oh = old_rect
            if (x <= ox and y <= oy and x1 >= ox + ow and y1 >= oy + oh):
                continue
            kept.append((old_rect, old_pixels))
            kept_bytes += len(old_pixels)

        self._draw_history = kept
        self._history_bytes = kept_bytes

        if len(pixels) > self._history_limit - self._history_bytes:
            if rect not in self._history_unavailable:
                self._history_unavailable.append(rect)
            return

        self._draw_history.append((rect, pixels))
        self._history_bytes += len(pixels)
        self._history_version += 1

        unknown = []
        for old_rect in self._history_unavailable:
            ox, oy, ow, oh = old_rect
            if not (x <= ox and y <= oy and x1 >= ox + ow and y1 >= oy + oh):
                unknown.append(old_rect)
        self._history_unavailable = unknown

    def _capture_draw_history(self, data):
            pending = self._history_pending
            if pending is None:
                return

            count = len(data)
            received_before = pending['received']
            pending['received'] += count

            if not pending['skip']:
                expected = pending['expected']
                stored = pending['data']

                if stored is None:
                    if received_before == 0 and count == expected:
                        pending['data'] = data
                    elif received_before == 0:
                        pending['data'] = bytearray(data)
                    else:
                        pending['data'].extend(data)
                else:
                    stored.extend(data)

            if pending['received'] == pending['expected']:
                if not pending['skip']:
                    self._store_draw_history(pending['rect'], pending['data'])
                self._history_pending = None
            elif pending['received'] > pending['expected']:
                if pending['rect'] not in self._history_unavailable:
                    self._history_unavailable.append(pending['rect'])
                self._history_pending = None

    def reset_display(self):
        self.reset(1)
        time.sleep_ms(50)
        self.reset(0)
        time.sleep_ms(50)
        self.reset(1)
        time.sleep_ms(150)

    def init(self):
        self.reset_display()
        self.write_cmd(_SWRESET)
        time.sleep_ms(150)
        self.write_cmd(_SLPOUT)
        time.sleep_ms(120)
        self.write_cmd(_COLMOD)
        self.write_data(bytearray([0x55]))
        self.write_cmd(_MADCTL)
        self.write_data(bytearray([0x00]))
        self.write_cmd(0x21)
        self.write_cmd(_DISPON)
        time.sleep_ms(100)

    def set_window(self, x0, y0, x1, y1):
        if not self._history_suspended and not self._rendering_text:
            self._close_pending_history()

        self._window_x0 = x0
        self._window_y0 = y0
        self._window_width = x1 - x0 + 1
        self._window_height = y1 - y0 + 1

        x0 += self.x_offset
        x1 += self.x_offset
        y0 += self.y_offset
        y1 += self.y_offset

        b4 = self._cmd_buf4
        self.write_cmd(_CASET)
        b4[0] = x0 >> 8
        b4[1] = x0 & 0xFF
        b4[2] = x1 >> 8
        b4[3] = x1 & 0xFF
        self.write_data(b4)

        self.write_cmd(_RASET)
        b4[0] = y0 >> 8
        b4[1] = y0 & 0xFF
        b4[2] = y1 >> 8
        b4[3] = y1 & 0xFF
        self.write_data(b4)

        self.write_cmd(_RAMWR)
        if not self._history_suspended and not self._rendering_text:
            self._begin_draw_history()

    def fill(self, color):
        self._fill_color = color
        self._close_pending_history()
        self._draw_history = []
        self._history_unavailable = []
        self._history_bytes = 0
        self._history_version += 1
        self._history_suspended = True
        try:
            self.set_window(0, 0, self.width - 1, self.height - 1)
            total_pixels = self.width * self.height
            chunk = 1024
            buf = bytes([color >> 8, color & 0xFF]) * chunk
            for _ in range(total_pixels // chunk):
                self.write_data(buf)
            rem = total_pixels % chunk
            if rem:
                self.write_data(buf[:rem * 2])
        finally:
            self._history_suspended = False

    def fill_rect(self, x, y, w, h, color):
        self.set_window(x, y, x + w - 1, y + h - 1)
        total_pixels = w * h
        chunk = 512
        buf = bytes([color >> 8, color & 0xFF]) * chunk
        for _ in range(total_pixels // chunk):
            self.write_data(buf)
        rem = total_pixels % chunk
        if rem:
            self.write_data(buf[:rem * 2])

    def _get_char_runs(self, font, char):
        key = (font, char)
        cached = self._glyph_runs_cache.get(key)
        if cached is not None:
            return cached

        g = get_glyph_data(font, char)
        if g is None:
            return None

        bitmap = g["bitmap"]
        gw = g["width"]
        gh = g["height"]
        layout = g["layout"]
        x_off = g["x_offset"]
        y_off = g["y_offset"]
        adv = g["advance"]

        char_runs = []
        if gw > 0 and gh > 0:
            for r in range(gh):
                c = 0
                if layout == "columns":
                    bit_mask = 1 << r
                    while c < gw:
                        while c < gw and not (bitmap[c] & bit_mask):
                            c += 1
                        if c >= gw:
                            break
                        start = c
                        while c < gw and (bitmap[c] & bit_mask):
                            c += 1
                        char_runs.append((y_off + r, x_off + start, c - start))
                else:
                    row_bits = bitmap[r]
                    while c < gw:
                        while c < gw and not (row_bits & (1 << c)):
                            c += 1
                        if c >= gw:
                            break
                        start = c
                        while c < gw and (row_bits & (1 << c)):
                            c += 1
                        char_runs.append((y_off + r, x_off + start, c - start))

        res = (char_runs, x_off, y_off, gw, gh, adv)
        self._glyph_runs_cache[key] = res
        return res

    def register_text_region(self, txt, x, y, scale=1, font=1):
        reg_key = (x, y, scale, font)
        region = self._text_regions.get(reg_key)

        if region is not None and region['text'] == txt:
            return region

        font_data = get_font_data(font)
        cursor_x = 0
        min_x = None
        max_x = None
        min_y = None
        max_y = None
        parsed = []

        for char in txt:
            c_info = self._get_char_runs(font, char)
            if c_info is None:
                cursor_x += font_data.get("width", 0) + font_data.get("spacing", 0)
                continue

            char_runs, x_off, y_off, gw, gh, adv = c_info
            parsed.append((char_runs, cursor_x))

            if gw > 0 and gh > 0:
                gx0 = cursor_x + x_off
                gx1 = gx0 + gw
                gy1 = y_off + gh
                min_x = gx0 if min_x is None else min(min_x, gx0)
                max_x = gx1 if max_x is None else max(max_x, gx1)
                min_y = y_off if min_y is None else min(min_y, y_off)
                max_y = gy1 if max_y is None else max(max_y, gy1)

            cursor_x += adv

        if min_x is None:
            return None

        full_width = (max_x - min_x) * scale
        full_height = (max_y - min_y) * scale
        if full_width <= 0 or full_height <= 0:
            return None

        text_x = x + min_x * scale
        text_y = y + min_y * scale
        clip_x0 = max(0, text_x)
        clip_y0 = max(0, text_y)
        clip_x1 = min(self.width, text_x + full_width)
        clip_y1 = min(self.height, text_y + full_height)
        new_width = clip_x1 - clip_x0
        new_height = clip_y1 - clip_y0
        if new_width <= 0 or new_height <= 0:
            return None

        if region is None:
            region_x = clip_x0
            region_y = clip_y0
            region_width = new_width
            region_height = new_height
            region = {
                'origin_x': x,
                'origin_y': y,
                'x': region_x,
                'y': region_y,
                'width': region_width,
                'height': region_height,
                'scale': scale,
                'font': font,
                'flat_runs': None,
                'num_runs': 0,
                'text': txt,
                'color': None,
                'visible': False,
                'order': 0,
                'bg_cache': None,
                'bg_ver': -1,
            }
            self._text_regions[reg_key] = region
        else:
            region_x = min(region['x'], clip_x0)
            region_y = min(region['y'], clip_y0)
            region_x1 = max(region['x'] + region['width'], clip_x1)
            region_y1 = max(region['y'] + region['height'], clip_y1)
            region_width = region_x1 - region_x
            region_height = region_y1 - region_y
            region['x'] = region_x
            region['y'] = region_y
            region['width'] = region_width
            region['height'] = region_height
            region['text'] = txt
            region['bg_ver'] = -1

        flat = array('H')
        rx_end = region_x + region_width
        ry_end = region_y + region_height

        for char_runs, cx in parsed:
            base_x = x + cx * scale
            for r_rel, c_rel, r_len in char_runs:
                sx0 = base_x + c_rel * scale
                sx1 = sx0 + r_len * scale
                if sx1 <= region_x or sx0 >= rx_end:
                    continue
                if sx0 < region_x:
                    sx0 = region_x
                if sx1 > rx_end:
                    sx1 = rx_end
                local_x = sx0 - region_x
                local_w = sx1 - sx0

                sy0 = y + r_rel * scale
                for sy in range(sy0, sy0 + scale):
                    if region_y <= sy < ry_end:
                        flat.append(sy - region_y)
                        flat.append(local_x)
                        flat.append(local_w)

        region['flat_runs'] = flat
        region['num_runs'] = len(flat) // 3
        return region

    def text(self, txt, x, y, color, scale=1, font=1):
        region = self.register_text_region(txt, x, y, scale, font)
        if region is not None:
            self._text_order_counter += 1
            region['color'] = color
            region['visible'] = True
            region['order'] = self._text_order_counter
            if self._text_frame_depth:
                if region not in self._text_frame_dirty:
                    self._text_frame_dirty.append(region)
            else:
                self._render_text_regions([region])

    def text_frame(self):
        return _TextFrame(self)

    def _begin_text_frame(self):
        if self._text_frame_depth == 0:
            self._text_frame_dirty = []
        self._text_frame_depth += 1

    def _end_text_frame(self):
        if self._text_frame_depth <= 0:
            raise RuntimeError("text_frame() nao foi iniciado")
        self._text_frame_depth -= 1
        if self._text_frame_depth == 0:
            dirty = self._text_frame_dirty
            self._text_frame_dirty = []
            self._render_text_regions(dirty)

    def text_off(self, txt, x, y, scale=1, font=1):
        region = self._text_regions.get((x, y, scale, font))
        if region is None:
            raise ValueError("Regiao de texto nao encontrada")
        if region['width'] == 0 or region['height'] == 0:
            return
        region['visible'] = False
        if self._text_frame_depth:
            if region not in self._text_frame_dirty:
                self._text_frame_dirty.append(region)
        else:
            self._render_text_regions([region])

    def _get_region_bg(self, region):
        if region['bg_ver'] == self._history_version and region['bg_cache'] is not None:
            return region['bg_cache']

        x0 = region['x']
        y0 = region['y']
        w = region['width']
        h = region['height']
        x1 = x0 + w
        y1 = y0 + h

        for hx, hy, hw, hh in self._history_unavailable:
            if hx < x1 and hx + hw > x0 and hy < y1 and hy + hh > y0:
                raise MemoryError("Historico insuficiente na area do texto")

        has_overlap = False
        for rect, _ in self._draw_history:
            hx, hy, hw, hh = rect
            if hx < x1 and hx + hw > x0 and hy < y1 and hy + hh > y0:
                has_overlap = True
                break

        if not has_overlap:
            region['bg_cache'] = None
            region['bg_ver'] = self._history_version
            return None

        bg_buf = bytearray(w * h * 2)
        c_be = ((self._fill_color & 0xFF) << 8) | (self._fill_color >> 8)
        _viper_fill16(bg_buf, w * h, c_be)

        mv = memoryview(bg_buf)
        for rect, pixels in self._draw_history:
            hx, hy, hw, hh = rect
            left = x0 if x0 > hx else hx
            right = x1 if x1 < hx + hw else hx + hw
            top = y0 if y0 > hy else hy
            bottom = y1 if y1 < hy + hh else hy + hh
            if left >= right or top >= bottom:
                continue
            size = (right - left) * 2
            for sy in range(top, bottom):
                src = ((sy - hy) * hw + left - hx) * 2
                dst = ((sy - y0) * w + left - x0) * 2
                mv[dst:dst + size] = pixels[src:src + size]

        region['bg_cache'] = bg_buf
        region['bg_ver'] = self._history_version
        return bg_buf

    def _render_text_regions(self, dirty_regions):
        if not dirty_regions:
            return

        all_regions = list(self._text_regions.values())
        fill_be = ((self._fill_color & 0xFF) << 8) | (self._fill_color >> 8)
        out_buf = self._text_line_buffer
        out_mv = memoryview(out_buf)

        self._rendering_text = True
        try:
            for region in dirty_regions:
                x0 = region['x']
                y0 = region['y']
                w = region['width']
                h = region['height']
                if w <= 0 or h <= 0:
                    continue

                needed = w * h * 2
                if needed > len(out_buf):
                    out_buf = bytearray(needed)
                    self._text_line_buffer = out_buf
                    out_mv = memoryview(out_buf)

                bg_cached = self._get_region_bg(region)
                if bg_cached is None:
                    _viper_fill16(out_buf, w * h, fill_be)
                else:
                    _viper_copy16(out_buf, bg_cached, w * h)

                x1 = x0 + w
                y1 = y0 + h
                layers = []
                for cand in all_regions:
                    if not cand['visible']:
                        continue
                    cx0 = cand['x']
                    cy0 = cand['y']
                    if cx0 < x1 and cx0 + cand['width'] > x0 and cy0 < y1 and cy0 + cand['height'] > y0:
                        layers.append(cand)

                if len(layers) > 1:
                    layers.sort(key=lambda item: item['order'])

                for layer in layers:
                    col = layer['color']
                    col_be = ((col & 0xFF) << 8) | (col >> 8)
                    _viper_apply_runs(
                        out_buf,
                        layer['flat_runs'],
                        layer['num_runs'],
                        w,
                        layer['x'] - x0,
                        layer['y'] - y0,
                        w,
                        h,
                        col_be
                    )

                self.set_window(x0, y0, x1 - 1, y1 - 1)
                self.write_data(out_mv[:needed])
        finally:
            self._rendering_text = False

    def pixel(self, x, y, color):
        self.set_window(x, y, x, y)
        self.write_data(bytearray([color >> 8, color & 0xFF]))

    def draw_char(self, x, y, char, color):
        if char not in FONT:
            return
        bitmap = FONT[char]
        for col in range(5):
            line = bitmap[col]
            for row in range(7):
                if line & (1 << row):
                    self.pixel(x + col, y + row, color)

    def draw_rgb565(self, path, x, y, width, height):
        with open(path, "rb") as arquivo:
            self.set_window(x, y, x + width - 1, y + height - 1)
            tamanho_bloco = 512
            while True:
                dados = arquivo.read(tamanho_bloco)
                if not dados:
                    break
                self.write_data(dados)

    def draw_icon(self, mask_path, x, y, width, height,
                  color_objeto, color_fundo=None):
        if color_fundo is None:
            color_fundo = self._fill_color

        cache_key = (mask_path, width, height, color_objeto, color_fundo)
        cached_buf = self._icon_cache.get(cache_key)

        if cached_buf is None:
            fg_r = (color_objeto >> 11) & 0x1F
            fg_g = (color_objeto >> 5) & 0x3F
            fg_b = color_objeto & 0x1F

            bg_r = (color_fundo >> 11) & 0x1F
            bg_g = (color_fundo >> 5) & 0x3F
            bg_b = color_fundo & 0x1F

            total = width * height
            with open(mask_path, "rb") as arquivo:
                mascara = arquivo.read(total)
                if len(mascara) != total:
                    raise ValueError("Arquivo de máscara incompleto")

            cached_buf = bytearray(total * 2)
            _viper_blend_mask(
                cached_buf, mascara, total,
                fg_r, fg_g, fg_b,
                bg_r, bg_g, bg_b
            )
            self._icon_cache[cache_key] = cached_buf

        self.set_window(x, y, x + width - 1, y + height - 1)
        self.write_data(cached_buf)


class _TextFrame:
    def __init__(self, display):
        self.display = display

    def __enter__(self):
        self.display._begin_text_frame()
        return self.display

    def __exit__(self, exc_type, exc_value, traceback):
        self.display._end_text_frame()
        return False