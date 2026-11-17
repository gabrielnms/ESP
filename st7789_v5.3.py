from micropython import const
import time
from font_bitmap import FONT_1, FONT_3

# Driver ST7789 - V5.3 candidato (cache incremental do fundo das regioes de texto)
# Comandos básicos
_SWRESET = const(0x01)
_SLPOUT  = const(0x11)
_COLMOD  = const(0x3A)
_MADCTL  = const(0x36)
_CASET   = const(0x2A)
_RASET   = const(0x2B)
_RAMWR   = const(0x2C)
_DISPON  = const(0x29)

# Cores (RGB565)
BLACK = 0x0000
WHITE = 0xffff
RED   = 0xe800
GREEN = 0x07e0
BLUE  = 0x001f
ORANGE = 0xfd20
YELLOW = 0xffe0

FONT = {

    # Letras maiúsculas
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

    # Letras minúsculas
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

    # Números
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

    # Espaço e símbolos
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

# Estrutura de fontes: cada fonte informa seus próprios dados e dimensões.
# A fonte 2 é a fonte 5x7 que já existia no driver.
FONT_2 = {
    "glyphs": FONT,
    "width": 5,
    "height": 7,
    "line_height": 7,
    "spacing": 1,
    "layout": "columns",
}

# Cadastro central das fontes disponíveis.
# A fonte 1 (Arial) será incluída depois da conversão dos seus caracteres.
FONTS = {
    1: FONT_1,
    2: FONT_2,
    3: FONT_3,
}

def get_font_data(font_id):
    """Retorna os dados e as métricas da fonte solicitada."""
    if font_id not in FONTS:
        raise ValueError("Fonte nao cadastrada: {}".format(font_id))

    return FONTS[font_id]


def get_glyph_data(font_id, char):
    """Retorna os dados normalizados de um caractere.

    Formato antigo (fonte 5x7):
        "A": [coluna0, coluna1, ...]

    Formato para fontes futuras, inclusive proporcionais:
        "A": {
            "bitmap": [...],
            "width": largura_em_pixels,
            "height": altura_em_pixels,
            "x_offset": deslocamento_horizontal_opcional,
            "y_offset": deslocamento_vertical_opcional,
            "advance": avanço_do_cursor_opcional,
        }

    A função não desenha nada. Apenas organiza os dados para que
    o renderizador possa trabalhar com fontes de métricas diferentes.
    """
    font_data = get_font_data(font_id)
    glyph = font_data["glyphs"].get(char)

    if glyph is None:
        return None

    # Compatibilidade com a representação antiga: lista de colunas.
    if isinstance(glyph, (list, tuple, bytearray)):
        glyph_width = font_data["width"]
        glyph_height = font_data["height"]
        bitmap = glyph
        x_offset = 0
        y_offset = 0
        advance = glyph_width + font_data.get("spacing", 0)

    # Representação extensível: cada caractere informa suas métricas.
    elif isinstance(glyph, dict):
        bitmap = glyph["bitmap"]
        glyph_width = glyph["width"]
        glyph_height = glyph["height"]
        x_offset = glyph.get("x_offset", 0)
        y_offset = glyph.get("y_offset", 0)
        advance = glyph.get(
            "advance",
            glyph_width + font_data.get("spacing", 0)
        )

    else:
        raise ValueError("Formato de caractere invalido: {}".format(char))

    if glyph_width < 0 or glyph_height < 0 or advance < 0:
        raise ValueError("Metricas invalidas para o caractere: {}".format(char))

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
        self.y_offset = 20   # <- valor típico pra esse modelo

        # Controle da janela de escrita e das regiões de texto
        self._window_active = False
        self._window_x0 = 0
        self._window_y0 = 0
        self._window_width = 0
        self._window_height = 0
        self._text_regions = []
        # Buffer temporario pequeno e reutilizavel para renderizar texto em blocos.
        self._text_line_buffer = bytearray(2048)
        self._text_base_line = bytearray(width * 2)
        self._rendering_text = False
        self._fill_color = BLACK

        # Historico limitado das escritas graficas feitas pelo proprio driver.
        # Permite recuperar pixels desenhados ANTES do cadastro de uma frase.
        # Nao e um framebuffer: guarda somente retangulos efetivamente escritos.
        self._history_limit = 48 * 1024
        self._history_bytes = 0
        self._draw_history = []
        self._history_unavailable = []
        self._history_pending = None
        self._history_suspended = False

        # Controle de quadros de texto. As chamadas text() feitas dentro de
        # text_frame() atualizam o estado das frases, mas so enviam pixels no
        # fechamento do quadro.
        self._text_frame_depth = 0
        self._text_frame_dirty = []
        self._text_frame_dirty_ids = set()
        self._text_order_counter = 0
        # Cache de spans rasterizados por caractere/escala e de planos de pintura.
        self._glyph_span_cache = {}
        self._mask_fill_cache = {}
        self._text_paint_cache = {}
        self._text_color_cache = {}

        # Cache do fundo grafico de cada grupo de texto. O conteudo e montado
        # a partir de fill() + desenhos registrados e so e invalidado quando
        # um novo desenho atinge aquele grupo.
        self._text_background_cache = {}
        self._text_background_cache_order = []
        self._text_background_cache_bytes = 0
        self._text_background_cache_limit = 32 * 1024

        # Agrupa frases sobrepostas e frases muito proximas (ate 8 px),
        # sem preencher grandes espacos vazios com transferencias SPI extras.
        self._text_merge_gap = 8

    def write_cmd(self, cmd):
        self._window_active = False
        self.cs(0)
        self.dc(0)
        self.spi.write(bytearray([cmd]))
        self.cs(1)
        if cmd == _RAMWR:
            self._window_active = True

    def write_data(self, data):
        # Somente dados enviados depois de RAMWR representam pixels.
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
        """Reaproveita o buffer RGB565 de um desenho na mesma regiao."""
        rect = (x, y, width, height)
        for old_rect, pixels in reversed(self._draw_history):
            if old_rect == rect and isinstance(pixels, bytearray):
                if len(pixels) == width * height * 2:
                    return pixels
        return None

    def _clear_text_background_cache(self):
        self._text_background_cache = {}
        self._text_background_cache_order = []
        self._text_background_cache_bytes = 0

    def _invalidate_text_background_cache(self, rect):
        """Invalida apenas os fundos em cache atingidos por um novo desenho."""
        x, y, width, height = rect
        x1 = x + width
        y1 = y + height
        for key in tuple(self._text_background_cache):
            bx0, by0, bx1, by1 = key
            if x < bx1 and x1 > bx0 and y < by1 and y1 > by0:
                pixels = self._text_background_cache.pop(key)
                self._text_background_cache_bytes -= len(pixels)
                try:
                    self._text_background_cache_order.remove(key)
                except ValueError:
                    pass

    def _get_text_background(self, x0, y0, x1, y1):
        """Retorna o fundo grafico do grupo, reconstruindo-o apenas quando necessario."""
        key = (x0, y0, x1, y1)
        cached = self._text_background_cache.get(key)
        if cached is not None:
            return cached

        width = x1 - x0
        height = y1 - y0
        row_bytes = width * 2

        # Sem desenhos graficos sob o texto, o fundo e somente a cor do
        # ultimo fill(); nao ha motivo para alocar um buffer para isso.
        has_graphics = False
        for rect, pixels in self._draw_history:
            hx, hy, hw, hh = rect
            if hx < x1 and hx + hw > x0 and hy < y1 and hy + hh > y0:
                has_graphics = True
                break
        if not has_graphics:
            return False

        total_bytes = row_bytes * height
        if total_bytes > self._text_background_cache_limit:
            # Grupos grandes usam a reconstrucao em blocos do renderizador,
            # evitando uma alocacao temporaria maior que o limite de cache.
            return None
        background = bytearray(total_bytes)

        # Base dinamica definida pelo ultimo fill().
        base_hi = self._fill_color >> 8
        base_lo = self._fill_color & 0xFF
        for pos in range(0, row_bytes, 2):
            self._text_base_line[pos] = base_hi
            self._text_base_line[pos + 1] = base_lo
        base_view = memoryview(self._text_base_line)
        for row in range(height):
            target = row * row_bytes
            background[target:target + row_bytes] = base_view[:row_bytes]

        # Reaplica os desenhos graficos na ordem em que foram realizados.
        for rect, pixels in self._draw_history:
            hx, hy, hw, hh = rect
            left = max(x0, hx)
            right = min(x1, hx + hw)
            top = max(y0, hy)
            bottom = min(y1, hy + hh)
            if left >= right or top >= bottom:
                continue
            size = (right - left) * 2
            for sy in range(top, bottom):
                source = ((sy - hy) * hw + left - hx) * 2
                target = ((sy - y0) * width + left - x0) * 2
                background[target:target + size] = pixels[source:source + size]

        # Limite conservador para nao consumir toda a RAM do ESP32.
        # Se nao couber, o fundo e usado nesta renderizacao sem ser guardado.
        size = len(background)
        if size <= self._text_background_cache_limit:
            while (self._text_background_cache_bytes + size >
                   self._text_background_cache_limit and
                   self._text_background_cache_order):
                oldest = self._text_background_cache_order.pop(0)
                old_pixels = self._text_background_cache.pop(oldest, None)
                if old_pixels is not None:
                    self._text_background_cache_bytes -= len(old_pixels)

            self._text_background_cache[key] = background
            self._text_background_cache_order.append(key)
            self._text_background_cache_bytes += size

        return background

    def _begin_draw_history(self):
        # Nao aloca buffer aqui. O proprio bloco enviado pode ser armazenado
        # diretamente, evitando duplicar os 4608 bytes de um icone 48x48.
        self._close_pending_history()
        x = self._window_x0
        y = self._window_y0
        w = self._window_width
        h = self._window_height
        expected = w * h * 2
        if expected <= 0:
            return

        rect = (x, y, w, h)
        # O conteudo grafico dessa regiao pode mudar; caches de texto que a
        # interceptam precisam ser reconstruidos antes da proxima renderizacao.
        self._invalidate_text_background_cache(rect)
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
            'data': reusable,
            'reuse': reusable is not None,
            'skip': skip,
        }

    def _store_draw_history(self, rect, pixels):
        """Mantem somente historico necessario, substituindo regioes cobertas."""
        x, y, w, h = rect
        x1 = x + w
        y1 = y + h
        kept = []
        kept_bytes = 0

        # Um desenho novo elimina registros antigos totalmente cobertos por
        # ele. Registros parcialmente sobrepostos permanecem, pois ainda
        # contem pixels necessarios fora da nova regiao.
        for old_rect, old_pixels in self._draw_history:
            ox, oy, ow, oh = old_rect
            if (x <= ox and y <= oy and x1 >= ox + ow and y1 >= oy + oh):
                continue
            kept.append((old_rect, old_pixels))
            kept_bytes += len(old_pixels)

        self._draw_history = kept
        self._history_bytes = kept_bytes

        # O buffer pode ser o mesmo objeto que ja estava no historico.
        # A contabilidade e refeita depois da remocao dos registros cobertos.
        if len(pixels) > self._history_limit - self._history_bytes:
            if rect not in self._history_unavailable:
                self._history_unavailable.append(rect)
            return

        self._draw_history.append((rect, pixels))
        self._history_bytes += len(pixels)

        # A nova escrita torna recuperavel qualquer area desconhecida que ela
        # cubra por inteiro.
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

            if pending['reuse']:
                # Escreve no buffer historico ja existente, sem nova alocacao.
                if data is not stored:
                    stored[received_before:received_before + count] = data
            elif stored is None:
                if received_before == 0 and count == expected:
                    # Escrita de um unico bloco: guarda a referencia original.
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
        self.write_data(bytearray([0x55]))  # 16 bits

        self.write_cmd(_MADCTL)
        self.write_data(bytearray([0x00]))

        self.write_cmd(0x21)

        self.write_cmd(_DISPON)
        time.sleep_ms(100)

    def set_window(self, x0, y0, x1, y1):
        if not self._history_suspended and not self._rendering_text:
            self._close_pending_history()

        # Guarda coordenadas logicas (sem offsets) para a memoria de referencia.
        self._window_x0 = x0
        self._window_y0 = y0
        self._window_width = x1 - x0 + 1
        self._window_height = y1 - y0 + 1

        x0 += self.x_offset
        x1 += self.x_offset
        y0 += self.y_offset
        y1 += self.y_offset

        self.write_cmd(_CASET)
        self.write_data(bytearray([
            x0 >> 8, x0 & 0xFF,
            x1 >> 8, x1 & 0xFF
        ]))

        self.write_cmd(_RASET)
        self.write_data(bytearray([
            y0 >> 8, y0 & 0xFF,
            y1 >> 8, y1 & 0xFF
        ]))

        self.write_cmd(_RAMWR)
        if not self._history_suspended and not self._rendering_text:
            self._begin_draw_history()

    def fill(self, color):
        # fill() estabelece uma nova base para toda a tela; o historico anterior
        # deixa de ser necessario e nao armazenamos centenas de KB de cor solida.
        self._fill_color = color
        self._close_pending_history()
        self._clear_text_background_cache()
        self._draw_history = []
        self._history_unavailable = []
        self._history_bytes = 0
        self._history_suspended = True
        try:
            self.set_window(0, 0, self.width - 1, self.height - 1)

            hi = color >> 8
            lo = color & 0xFF
            total_pixels = self.width * self.height
            chunk = 256
            buf = bytearray(chunk * 2)
            for i in range(0, len(buf), 2):
                buf[i] = hi
                buf[i + 1] = lo
            for _ in range(total_pixels // chunk):
                self.write_data(buf)
            rem = total_pixels % chunk
            if rem:
                self.write_data(buf[:rem * 2])
        finally:
            self._history_suspended = False

    def fill_rect(self, x, y, w, h, color):
        self.set_window(x, y, x + w - 1, y + h - 1)

        hi = color >> 8
        lo = color & 0xFF

        total_pixels = w * h
        chunk = 128

        buf = bytearray(chunk * 2)
        for i in range(0, len(buf), 2):
            buf[i] = hi
            buf[i+1] = lo

        for _ in range(total_pixels // chunk):
            self.write_data(buf)

        rem = total_pixels % chunk
        if rem:
            self.write_data(buf[:rem * 2])

    def _get_glyph_spans(self, font, char, glyph, scale):
        """Retorna trechos horizontais escalados, reutilizando glifos repetidos."""
        key = (font, char, scale)
        cached = self._glyph_span_cache.get(key)
        if cached is not None:
            return cached

        bitmap = glyph["bitmap"]
        glyph_width = glyph["width"]
        glyph_height = glyph["height"]
        layout = glyph["layout"]
        spans = []

        for row in range(glyph_height):
            col = 0
            while col < glyph_width:
                while col < glyph_width:
                    if layout == "columns":
                        on = bitmap[col] & (1 << row)
                    elif layout == "rows":
                        on = bitmap[row] & (1 << col)
                    else:
                        raise ValueError("Layout de bitmap nao suportado: {}".format(layout))
                    if on:
                        break
                    col += 1

                if col >= glyph_width:
                    break

                run_start = col
                col += 1
                while col < glyph_width:
                    if layout == "columns":
                        on = bitmap[col] & (1 << row)
                    else:
                        on = bitmap[row] & (1 << col)
                    if not on:
                        break
                    col += 1

                x_start = run_start * scale
                run_width = (col - run_start) * scale
                scaled_row = row * scale
                for sy in range(scale):
                    spans.append((scaled_row + sy, x_start, run_width))

        cached = tuple(spans)
        self._glyph_span_cache[key] = cached
        return cached

    def _mask_fill(self, length):
        """Bytes de mascara reutilizaveis para preencher spans com pixels ativos."""
        cached = self._mask_fill_cache.get(length)
        if cached is None:
            cached = bytes((1,)) * length
            self._mask_fill_cache[length] = cached
        return cached

    def register_text_region(self, txt, x, y, scale=1, font=1):
        """Cria/atualiza a regiao usando spans de glifos previamente rasterizados."""

        if not isinstance(scale, int) or scale < 1:
            raise ValueError("A escala deve ser um inteiro maior que zero")

        region = None
        for item in self._text_regions:
            if (item['origin_x'] == x and item['origin_y'] == y and
                    item['scale'] == scale and item['font'] == font):
                region = item
                break

        if region is not None and region['text'] == txt:
            return region

        old_rect = None
        if region is not None:
            old_rect = (region['x'], region['y'], region['width'], region['height'])

        font_data = get_font_data(font)
        cursor_x = 0
        min_x = None
        max_x = None
        min_y = None
        max_y = None
        glyphs = []

        for char in txt:
            glyph = get_glyph_data(font, char)
            if glyph is None:
                advance = font_data.get("width", 0) + font_data.get("spacing", 0)
                cursor_x += advance
                continue

            gx = cursor_x + glyph["x_offset"]
            gy = glyph["y_offset"]
            gw = glyph["width"]
            gh = glyph["height"]
            spans = self._get_glyph_spans(font, char, glyph, scale)
            glyphs.append((gx, gy, spans))

            if gw > 0 and gh > 0:
                min_x = gx if min_x is None else min(min_x, gx)
                max_x = gx + gw if max_x is None else max(max_x, gx + gw)
                min_y = gy if min_y is None else min(min_y, gy)
                max_y = gy + gh if max_y is None else max(max_y, gy + gh)

            cursor_x += glyph["advance"]

        if min_x is None or min_y is None or max_x is None or max_y is None:
            return None

        full_width = max(0, (max_x - min_x) * scale)
        full_height = max(0, (max_y - min_y) * scale)
        if full_width == 0 or full_height == 0:
            return None

        text_x = x + min_x * scale
        text_y = y + min_y * scale
        clip_x0 = max(0, text_x)
        clip_y0 = max(0, text_y)
        clip_x1 = min(self.width, text_x + full_width)
        clip_y1 = min(self.height, text_y + full_height)
        new_width = max(0, clip_x1 - clip_x0)
        new_height = max(0, clip_y1 - clip_y0)
        if new_width == 0 or new_height == 0:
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
                'runs': bytearray(),
                'row_offsets': bytearray(),
                'text': txt,
                'color': None,
                'visible': False,
                'order': 0,
                'mask_version': 0,
            }
            self._text_regions.append(region)
        else:
            # Mantem a uniao antiga/nova para apagar caracteres que sumiram.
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

        # Mascara temporaria. Cada glifo ja chega convertido em spans escalados;
        # nao repetimos os loops por pixel/coluna/linha a cada mudanca de texto.
        glyph_mask = bytearray(region_width * region_height)
        ones_cache = self._mask_fill
        for gx, gy, spans in glyphs:
            base_x = x + gx * scale - region_x
            base_y = y + gy * scale - region_y
            for span_y, span_x, span_width in spans:
                local_y = base_y + span_y
                local_x = base_x + span_x
                if (0 <= local_y < region_height and local_x >= 0 and
                        local_x + span_width <= region_width):
                    start = local_y * region_width + local_x
                    glyph_mask[start:start + span_width] = ones_cache(span_width)
                else:
                    # Recorte defensivo para texto parcialmente fora do display.
                    left = max(0, local_x)
                    right = min(region_width, local_x + span_width)
                    if 0 <= local_y < region_height and left < right:
                        start = local_y * region_width + left
                        glyph_mask[start:start + (right - left)] = ones_cache(right - left)

        region['runs'], region['row_offsets'] = self._build_mask_runs(
            glyph_mask, region_width, region_height
        )
        region['mask_version'] = region.get('mask_version', 0) + 1

        # Geometria mudou: os grupos espaciais anteriores deixam de ser validos.
        new_rect = (region['x'], region['y'], region['width'], region['height'])
        if old_rect is None or old_rect != new_rect:
            self._text_paint_cache = {}
        return region

    @staticmethod
    def _build_mask_runs(mask, width, height):
        """Converte a mascara em runs e indexa o primeiro run de cada linha."""
        runs = bytearray()
        # Indices de run em 16 bits; o pior caso na tela 240x280 e 33.600.
        row_offsets = bytearray((height + 1) * 2)
        run_count = 0

        for row in range(height):
            offset = row * 2
            row_offsets[offset] = run_count & 0xFF
            row_offsets[offset + 1] = (run_count >> 8) & 0xFF

            base = row * width
            col = 0
            while col < width:
                while col < width and not mask[base + col]:
                    col += 1
                if col >= width:
                    break
                start = col
                while col < width and mask[base + col]:
                    col += 1
                runs.append(row & 0xFF)
                runs.append(row >> 8)
                runs.append(start)
                runs.append(col - start)
                run_count += 1

        offset = height * 2
        row_offsets[offset] = run_count & 0xFF
        row_offsets[offset + 1] = (run_count >> 8) & 0xFF
        return runs, row_offsets

    def _find_text_region(self, txt, x, y, scale=1, font=1):
        for region in self._text_regions:
            if (region['origin_x'] == x and region['origin_y'] == y and
                    region['scale'] == scale and region['font'] == font):
                return region
        raise ValueError("Regiao de texto nao encontrada")

    def text(self, txt, x, y, color, scale=1, font=1):
        region = self.register_text_region(txt, x, y, scale, font)
        if region is not None:
            self.draw_text_buffer(txt, x, y, color, scale, font)

    def text_frame(self):
        """Retorna um contexto para agrupar varias chamadas text().

        Exemplo:
            with tft.text_frame():
                tft.text(...)
                tft.text(...)
        """
        return _TextFrame(self)

    def _begin_text_frame(self):
        if self._text_frame_depth == 0:
            self._text_frame_dirty = []
            self._text_frame_dirty_ids = set()
        self._text_frame_depth += 1

    def _end_text_frame(self):
        if self._text_frame_depth <= 0:
            raise RuntimeError("text_frame() nao foi iniciado")
        self._text_frame_depth -= 1
        if self._text_frame_depth == 0:
            dirty = self._text_frame_dirty
            self._text_frame_dirty = []
            self._text_frame_dirty_ids = set()
            self._render_text_regions(dirty)

    def _queue_text_region(self, region):
        if self._text_frame_depth:
            region_id = id(region)
            if region_id not in self._text_frame_dirty_ids:
                self._text_frame_dirty.append(region)
                self._text_frame_dirty_ids.add(region_id)
        else:
            self._render_text_regions([region])

    def text_off(self, txt, x, y, scale=1, font=1):
        """Oculta a frase e recompõe o fundo e os textos sobrepostos."""
        region = self._find_text_region(txt, x, y, scale, font)
        if region['width'] == 0 or region['height'] == 0:
            return
        region['visible'] = False
        self._queue_text_region(region)

    def draw_text_buffer(self, txt, x, y, color, scale=1, font=1):
        region = self._find_text_region(txt, x, y, scale, font)
        if region['width'] == 0 or region['height'] == 0:
            return

        self._text_order_counter += 1
        region['color'] = color
        region['visible'] = True
        region['order'] = self._text_order_counter
        self._queue_text_region(region)

    @staticmethod
    def _text_rects_merge(a, b, horizontal_gap):
        ax0, ay0 = a['x'], a['y']
        ax1, ay1 = ax0 + a['width'], ay0 + a['height']
        bx0, by0 = b['x'], b['y']
        bx1, by1 = bx0 + b['width'], by0 + b['height']

        overlap_x = ax0 < bx1 and bx0 < ax1
        overlap_y = ay0 < by1 and by0 < ay1
        if overlap_x and overlap_y:
            return True

        # Frases na mesma linha podem compartilhar uma unica janela SPI.
        if a['origin_y'] == b['origin_y']:
            gap = max(0, max(ax0, bx0) - min(ax1, bx1))
            if gap <= horizontal_gap:
                return True
        return False

    def _build_text_groups(self, dirty_regions):
        """Agrupa regioes sem comparar dicionarios/buffers por igualdade profunda."""
        groups = []
        pending = []
        pending_ids = set()
        for region in dirty_regions:
            region_id = id(region)
            if region_id not in pending_ids:
                pending.append(region)
                pending_ids.add(region_id)

        while pending:
            root = pending.pop(0)
            root_id = id(root)
            pending_ids.discard(root_id)
            members = [root]
            member_ids = {root_id}
            changed = True

            while changed:
                changed = False
                for candidate in self._text_regions:
                    candidate_id = id(candidate)
                    if candidate_id in member_ids:
                        continue
                    if not candidate.get('visible', False):
                        continue

                    connected = False
                    for member in members:
                        if self._text_rects_merge(member, candidate,
                                                  self._text_merge_gap):
                            connected = True
                            break

                    if connected:
                        members.append(candidate)
                        member_ids.add(candidate_id)
                        if candidate_id in pending_ids:
                            for pending_index in range(len(pending)):
                                if id(pending[pending_index]) == candidate_id:
                                    pending.pop(pending_index)
                                    break
                            pending_ids.discard(candidate_id)
                        changed = True

            x0 = min(r['x'] for r in members)
            y0 = min(r['y'] for r in members)
            x1 = max(r['x'] + r['width'] for r in members)
            y1 = max(r['y'] + r['height'] for r in members)
            groups.append((x0, y0, x1, y1, members))
        return groups

    def _get_text_color_line(self, color):
        """Retorna uma linha RGB565 repetida, compartilhada por todas as frases da cor."""
        line = self._text_color_cache.get(color)
        if line is None:
            if len(self._text_color_cache) >= 16:
                self._text_color_cache = {}
            line = bytearray(self.width * 2)
            hi = color >> 8
            lo = color & 0xFF
            for pos in range(0, len(line), 2):
                line[pos] = hi
                line[pos + 1] = lo
            self._text_color_cache[color] = line
        return line

    def _build_text_paint_rows(self, x0, y0, x1, y1, layers):
        """Precalcula, por linha, os spans finais e sua ordem de sobreposicao."""
        height = y1 - y0
        paint_rows = [bytearray() for _ in range(height)]

        for layer_index, region in enumerate(layers):
            region_top = max(y0, region['y'])
            region_bottom = min(y1, region['y'] + region['height'])
            if region_top >= region_bottom:
                continue

            runs = region['runs']
            row_offsets = region['row_offsets']
            for sy in range(region_top, region_bottom):
                region_row = sy - region['y']
                offset = region_row * 2
                first_run = row_offsets[offset] | (row_offsets[offset + 1] << 8)
                next_run = row_offsets[offset + 2] | (row_offsets[offset + 3] << 8)
                row_ops = paint_rows[sy - y0]

                for run_index in range(first_run, next_run):
                    run_pos = run_index * 4
                    run_x0 = region['x'] + runs[run_pos + 2]
                    run_x1 = run_x0 + runs[run_pos + 3]
                    left = max(x0, run_x0)
                    right = min(x1, run_x1)
                    if left >= right:
                        continue
                    # 1 byte por indice/cada coordenada: display de 240 px.
                    row_ops.append(layer_index)
                    row_ops.append(left - x0)
                    row_ops.append(left - region['x'])
                    row_ops.append(right - left)

        return paint_rows

    def _render_text_regions(self, dirty_regions):
        if not dirty_regions:
            return

        for x0, y0, x1, y1, members in self._build_text_groups(dirty_regions):
            width = x1 - x0
            height = y1 - y0
            if width <= 0 or height <= 0:
                continue

            for hx, hy, hw, hh in self._history_unavailable:
                if hx < x1 and hx + hw > x0 and hy < y1 and hy + hh > y0:
                    raise MemoryError(
                        "Historico insuficiente na area do texto; "
                        "execute fill() antes de redesenhar essa regiao."
                    )

            row_bytes = width * 2
            if row_bytes > len(self._text_line_buffer):
                raise MemoryError("Largura do quadro excede o buffer temporario")
            rows_per_chunk = max(1, len(self._text_line_buffer) // row_bytes)
            output_view = memoryview(self._text_line_buffer)

            # Camadas visiveis que intersectam o grupo, em ordem de chamada.
            layers = []
            for region in self._text_regions:
                if not region.get('visible', False):
                    continue
                if (region['x'] < x1 and region['x'] + region['width'] > x0 and
                        region['y'] < y1 and region['y'] + region['height'] > y0):
                    layers.append(region)
            layers.sort(key=lambda item: item.get('order', 0))

            # O plano de pintura depende da geometria, da mascara e da ordem,
            # mas nao da cor. Reutilizamos os spans quando so a cor alterna.
            plan_key = (x0, y0, x1, y1,
                        tuple(id(region) for region in layers))
            mask_versions = tuple(region.get('mask_version', 0)
                                  for region in layers)
            cached_plan = self._text_paint_cache.get(plan_key)
            if cached_plan is None or cached_plan[0] != mask_versions:
                paint_rows = self._build_text_paint_rows(x0, y0, x1, y1, layers)
                if cached_plan is None and len(self._text_paint_cache) >= 32:
                    self._text_paint_cache = {}
                self._text_paint_cache[plan_key] = (mask_versions, paint_rows)
            else:
                paint_rows = cached_plan[1]

            color_views = [memoryview(self._get_text_color_line(region['color']))
                           for region in layers]

            # Fundo grafico em cache: fill() e novos desenhos invalidam
            # somente os grupos que realmente tiveram seu fundo alterado.
            background = self._get_text_background(x0, y0, x1, y1)
            background_view = (memoryview(background)
                               if background is not None and background is not False
                               else None)
            base_view = memoryview(self._text_base_line)
            if background_view is None:
                base_hi = self._fill_color >> 8
                base_lo = self._fill_color & 0xFF
                for pos in range(0, row_bytes, 2):
                    base_view[pos] = base_hi
                    base_view[pos + 1] = base_lo

            self._rendering_text = True
            try:
                self.set_window(x0, y0, x1 - 1, y1 - 1)

                for first_row in range(0, height, rows_per_chunk):
                    row_count = min(rows_per_chunk, height - first_row)
                    byte_count = row_count * row_bytes

                    if background_view is not None:
                        # Copia o fundo ja composto, sem reaplicar historico grafico.
                        source_start = first_row * row_bytes
                        source_end = source_start + byte_count
                        output_view[:byte_count] = background_view[source_start:source_end]
                    else:
                        # Sem graficos: restaura somente a cor-base. Se o
                        # grupo for grande, recompõe tambem os desenhos em blocos.
                        for row in range(row_count):
                            target = row * row_bytes
                            output_view[target:target + row_bytes] = base_view[:row_bytes]

                        if background is None:
                            chunk_y0 = y0 + first_row
                            chunk_y1 = chunk_y0 + row_count
                            for rect, pixels in self._draw_history:
                                hx, hy, hw, hh = rect
                                left = max(x0, hx)
                                right = min(x1, hx + hw)
                                top = max(chunk_y0, hy)
                                bottom = min(chunk_y1, hy + hh)
                                if left >= right or top >= bottom:
                                    continue
                                size = (right - left) * 2
                                for sy in range(top, bottom):
                                    source = ((sy - hy) * hw + left - hx) * 2
                                    target = ((sy - chunk_y0) * width + left - x0) * 2
                                    output_view[target:target + size] = pixels[source:source + size]

                    # Spans precomputados: sem decodificar runs, clipping ou
                    # calcular offsets de cada letra em todos os quadros.
                    for chunk_row in range(row_count):
                        group_row = first_row + chunk_row
                        row_ops = paint_rows[group_row]
                        target_row = chunk_row * row_bytes
                        for op in range(0, len(row_ops), 4):
                            layer_index = row_ops[op]
                            target_x = row_ops[op + 1]
                            source_x = row_ops[op + 2]
                            pixel_count = row_ops[op + 3]
                            count = pixel_count * 2
                            target = target_row + target_x * 2
                            source = source_x * 2
                            color_view = color_views[layer_index]
                            output_view[target:target + count] = \
                                color_view[source:source + count]

                    self.write_data(output_view[:byte_count])
            finally:
                self._rendering_text = False


    def pixel(self, x, y, color):
            
        self.set_window(x, y, x, y)
        self.write_data(bytearray([
            color >> 8,
            color & 0xFF
        ]))
    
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
            self.set_window(
                x, y,
                x + width - 1,
                y + height - 1
            )

            tamanho_bloco = 512

            while True:
                dados = arquivo.read(tamanho_bloco)

                if not dados:
                    break

                self.write_data(dados)

    def draw_icon(self, mask_path, x, y, width, height,
                  color_objeto, color_fundo=None):

        # None utiliza automaticamente a cor definida no ultimo fill().
        # Uma cor explicita continua sendo aceita para manter compatibilidade.
        if color_fundo is None:
            color_fundo = self._fill_color

        # Separa os canais RGB565 da cor do objeto
        fg_r = (color_objeto >> 11) & 0x1F
        fg_g = (color_objeto >> 5) & 0x3F
        fg_b = color_objeto & 0x1F

        # Separa os canais RGB565 da cor do fundo
        bg_r = (color_fundo >> 11) & 0x1F
        bg_g = (color_fundo >> 5) & 0x3F
        bg_b = color_fundo & 0x1F

        # Reaproveita o buffer RGB565 se este mesmo icone ja foi desenhado
        # nesta posicao e com estas dimensoes. Isso evita uma nova alocacao
        # de 4608 bytes a cada ciclo do while.
        buf_reutilizado = self._find_history_buffer(x, y, width, height)

        # Define a regiao onde o icone sera desenhado
        self.set_window(
            x, y,
            x + width - 1,
            y + height - 1
        )

        # Abre o arquivo da mascara
        with open(mask_path, "rb") as arquivo:

            pixels_restantes = width * height
            # O icone e enviado em um unico bloco, como na versao validada.
            tamanho_bloco = width * height

            while pixels_restantes > 0:

                quantidade = min(
                    tamanho_bloco,
                    pixels_restantes
                )

                mascara = arquivo.read(quantidade)

                if len(mascara) != quantidade:
                    raise ValueError("Arquivo de máscara incompleto")

                # Buffer RGB565: reutiliza o historico para a mesma regiao.
                if (buf_reutilizado is not None and
                        quantidade * 2 == len(buf_reutilizado)):
                    buf = buf_reutilizado
                    buf_reutilizado = None
                else:
                    buf = bytearray(quantidade * 2)

                for i, alpha in enumerate(mascara):

                    # Mistura as cores conforme o valor da máscara
                    r = (
                        fg_r * alpha +
                        bg_r * (255 - alpha) + 127
                    ) // 255

                    g = (
                        fg_g * alpha +
                        bg_g * (255 - alpha) + 127
                    ) // 255

                    b = (
                        fg_b * alpha +
                        bg_b * (255 - alpha) + 127
                    ) // 255

                    # Monta o pixel RGB565
                    pixel = (r << 11) | (g << 5) | b

                    buf[i * 2] = pixel >> 8
                    buf[i * 2 + 1] = pixel & 0xFF

                # Envia o bloco para o display
                self.write_data(buf)
                # Atualiza a quantidade de pixels restantes
                pixels_restantes -= quantidade

class _TextFrame:
    """Contexto simples compativel com MicroPython, sem contextlib."""

    def __init__(self, display):
        self.display = display

    def __enter__(self):
        self.display._begin_text_frame()
        return self.display

    def __exit__(self, exc_type, exc_value, traceback):
        self.display._end_text_frame()
        return False
