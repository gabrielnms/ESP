from micropython import const
import time
from font_bitmap import FONT_1, FONT_3

# Driver ST7789 - V5 (historico reutilizavel e text buffer)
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
        self._window_pixel_pos = 0
        self._text_regions = []
        # Buffer temporario pequeno e reutilizavel para renderizar texto em blocos.
        self._text_line_buffer = bytearray(1024)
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
            self._capture_text_background(data)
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

    def _apply_draw_history(self, region):
        rx = region['x']
        ry = region['y']
        rw = region['width']
        rh = region['height']
        rx1 = rx + rw
        ry1 = ry + rh

        for x, y, w, h in self._history_unavailable:
            if x < rx1 and x + w > rx and y < ry1 and y + h > ry:
                raise MemoryError(
                    "Historico de desenho insuficiente na regiao do texto; "
                    "execute fill() antes de redesenhar a tela."
                )

        target = region['background']
        for rect, pixels in self._draw_history:
            x, y, w, h = rect
            left = max(rx, x)
            right = min(rx1, x + w)
            top = max(ry, y)
            bottom = min(ry1, y + h)
            if left >= right or top >= bottom:
                continue
            for sy in range(top, bottom):
                source_start = ((sy - y) * w + left - x) * 2
                target_start = ((sy - ry) * rw + left - rx) * 2
                size = (right - left) * 2
                target[target_start:target_start + size] = \
                    pixels[source_start:source_start + size]

    def _capture_text_background(self, data):
        window_width = self._window_width
        if window_width <= 0:
            return

        pixel_count = len(data) // 2
        if pixel_count == 0:
            return

        source_pixel = 0
        window_pos = self._window_pixel_pos

        # Trata também blocos que atravessam o fim de uma linha.
        while source_pixel < pixel_count:
            row = window_pos // window_width
            col = window_pos % window_width
            run = min(pixel_count - source_pixel, window_width - col)

            screen_y = self._window_y0 + row
            screen_x0 = self._window_x0 + col
            screen_x1 = screen_x0 + run

            for region in self._text_regions:
                rx = region['x']
                ry = region['y']
                rw = region['width']
                rh = region['height']

                if ry <= screen_y < ry + rh:
                    left = max(screen_x0, rx)
                    right = min(screen_x1, rx + rw)

                    if left < right:
                        source_offset = (source_pixel + left - screen_x0) * 2
                        target_offset = ((screen_y - ry) * rw + left - rx) * 2
                        byte_count = (right - left) * 2

                        region['background'][target_offset:target_offset + byte_count] = \
                            data[source_offset:source_offset + byte_count]

            source_pixel += run
            window_pos += run

        self._window_pixel_pos = window_pos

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
        self._window_pixel_pos = 0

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
        self._draw_history = []
        self._history_unavailable = []
        self._history_bytes = 0
        # Se fill() for chamado depois de textos, o fundo salvo por cada
        # regiao tambem precisa acompanhar a nova cor de base.
        bg_hi = color >> 8
        bg_lo = color & 0xFF
        for region in self._text_regions:
            background = region['background']
            for pos in range(0, len(background), 2):
                background[pos] = bg_hi
                background[pos + 1] = bg_lo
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

    def register_text_region(self, txt, x, y, scale=1, font=1):
        """Cria ou atualiza uma regiao de texto sem acumular registros."""

        if not isinstance(scale, int) or scale < 1:
            raise ValueError("A escala deve ser um inteiro maior que zero")

        # Se o texto e sua configuracao nao mudaram, a mascara existente
        # continua valida. Evita recalcular metricas e rasterizar os glifos
        # novamente a cada chamada de text().
        region = None
        for item in self._text_regions:
            if (item['origin_x'] == x and item['origin_y'] == y and
                    item['scale'] == scale and item['font'] == font):
                region = item
                break

        if region is not None and region['text'] == txt:
            return

        font_data = get_font_data(font)
        cursor_x = 0
        min_x = 0
        max_x = 0
        min_y = 0
        max_y = font_data.get("line_height", font_data["height"])
        glyphs = []

        for char in txt:
            glyph = get_glyph_data(font, char)
            if glyph is None:
                advance = font_data.get("width", 0) + font_data.get("spacing", 0)
                cursor_x += advance
                max_x = max(max_x, cursor_x)
                continue

            gx = cursor_x + glyph["x_offset"]
            gy = glyph["y_offset"]
            gw = glyph["width"]
            gh = glyph["height"]

            glyphs.append((glyph, gx, gy))
            min_x = min(min_x, gx)
            max_x = max(max_x, gx + gw, cursor_x + glyph["advance"])
            min_y = min(min_y, gy)
            max_y = max(max_y, gy + gh)
            cursor_x += glyph["advance"]

        full_width = max(0, (max_x - min_x) * scale)
        full_height = max(0, (max_y - min_y) * scale)
        if full_width == 0 or full_height == 0:
            return

        # A regiao foi localizada no inicio; se nao existia, sera criada.
        text_x = x + min_x * scale
        text_y = y + min_y * scale
        clip_x0 = max(0, text_x)
        clip_y0 = max(0, text_y)
        clip_x1 = min(self.width, text_x + full_width)
        clip_y1 = min(self.height, text_y + full_height)

        new_width = max(0, clip_x1 - clip_x0)
        new_height = max(0, clip_y1 - clip_y0)
        if new_width == 0 or new_height == 0:
            return

        if region is None:
            region_x = clip_x0
            region_y = clip_y0
            region_width = new_width
            region_height = new_height
            background = bytearray(region_width * region_height * 2)
            bg_hi = self._fill_color >> 8
            bg_lo = self._fill_color & 0xFF
            for i in range(0, len(background), 2):
                background[i] = bg_hi
                background[i + 1] = bg_lo
            glyph_mask = bytearray(region_width * region_height)
            region = {
                'origin_x': x,
                'origin_y': y,
                'x': region_x,
                'y': region_y,
                'width': region_width,
                'height': region_height,
                'scale': scale,
                'font': font,
                'background': background,
                'mask': glyph_mask,
                'text': txt
            }
            self._text_regions.append(region)
        else:
            # Mantem a uniao da area antiga e da nova. Assim, textos de
            # comprimentos diferentes reutilizam a mesma regiao e os buffers.
            region_x = min(region['x'], clip_x0)
            region_y = min(region['y'], clip_y0)
            region_x1 = max(region['x'] + region['width'], clip_x1)
            region_y1 = max(region['y'] + region['height'], clip_y1)
            region_width = region_x1 - region_x
            region_height = region_y1 - region_y

            if (region_x != region['x'] or region_y != region['y'] or
                    region_width != region['width'] or
                    region_height != region['height']):
                bg_hi = self._fill_color >> 8
                bg_lo = self._fill_color & 0xFF
                new_background = bytearray(region_width * region_height * 2)
                for i in range(0, len(new_background), 2):
                    new_background[i] = bg_hi
                    new_background[i + 1] = bg_lo

                # Copia o fundo ja conhecido para a area de sobreposicao.
                old_bg = region['background']
                old_x = region['x']
                old_y = region['y']
                old_w = region['width']
                copy_x0 = max(region_x, old_x)
                copy_y0 = max(region_y, old_y)
                copy_x1 = min(region_x1, old_x + old_w)
                copy_y1 = min(region_y1, old_y + region['height'])
                for sy in range(copy_y0, copy_y1):
                    old_start = ((sy - old_y) * old_w + copy_x0 - old_x) * 2
                    new_start = ((sy - region_y) * region_width + copy_x0 - region_x) * 2
                    count = (copy_x1 - copy_x0) * 2
                    new_background[new_start:new_start + count] = old_bg[old_start:old_start + count]

                region['background'] = new_background
                region['mask'] = bytearray(region_width * region_height)
                region['x'] = region_x
                region['y'] = region_y
                region['width'] = region_width
                region['height'] = region_height
            else:
                # Reaproveita os buffers quando a geometria nao muda.
                mask = region['mask']
                for i in range(len(mask)):
                    mask[i] = 0

            region['text'] = txt

        # Reconstrui o fundo com os desenhos anteriores, inclusive os feitos
        # antes de text() registrar esta regiao. A ordem do historico e mantida.
        self._apply_draw_history(region)

        # Desenha a mascara nova no buffer da regiao reutilizada.
        glyph_mask = region['mask']
        region_x = region['x']
        region_y = region['y']
        region_width = region['width']
        region_height = region['height']

        for glyph, gx, gy in glyphs:
            bitmap = glyph["bitmap"]
            glyph_width = glyph["width"]
            glyph_height = glyph["height"]
            layout = glyph["layout"]

            for col in range(glyph_width):
                for row in range(glyph_height):
                    if layout == "columns":
                        on = bitmap[col] & (1 << row)
                    elif layout == "rows":
                        on = bitmap[row] & (1 << col)
                    else:
                        raise ValueError("Layout de bitmap nao suportado: {}".format(layout))

                    if not on:
                        continue

                    for sx in range(scale):
                        for sy in range(scale):
                            screen_x = text_x + (gx + col) * scale + sx
                            screen_y = text_y + (gy + row) * scale + sy
                            if (region_x <= screen_x < region_x + region_width and
                                    region_y <= screen_y < region_y + region_height):
                                local_x = screen_x - region_x
                                local_y = screen_y - region_y
                                glyph_mask[local_y * region_width + local_x] = 1

    def _find_text_region(self, txt, x, y, scale=1, font=1):
        for region in self._text_regions:
            if (region['origin_x'] == x and region['origin_y'] == y and
                    region['scale'] == scale and region['font'] == font):
                return region
        raise ValueError("Regiao de texto nao encontrada")

    def text(self, txt, x, y, color, scale=1, font=1):
        self.register_text_region(txt, x, y, scale, font)
        self.draw_text_buffer(txt, x, y, color, scale, font)

    def text_off(self, txt, x, y, scale=1, font=1):
        """Restaura somente a parte visivel do fundo do texto."""
        region = self._find_text_region(txt, x, y, scale, font)

        if region['width'] == 0 or region['height'] == 0:
            return

        self._rendering_text = True
        try:
            self.set_window(
                region['x'], region['y'],
                region['x'] + region['width'] - 1,
                region['y'] + region['height'] - 1
            )
            self.write_data(region['background'])
        finally:
            self._rendering_text = False

    def draw_text_buffer(self, txt, x, y, color, scale=1, font=1):
        region = self._find_text_region(txt, x, y, scale, font)
        width = region['width']
        height = region['height']

        if width == 0 or height == 0:
            return

        # Reutiliza o buffer temporario e configura a janela apenas uma vez.
        # Os blocos seguintes continuam a escrita na mesma janela GRAM do ST7789.
        row_bytes = width * 2
        if row_bytes > len(self._text_line_buffer):
            raise MemoryError("Largura da regiao excede o buffer temporario")
        rows_per_chunk = max(1, len(self._text_line_buffer) // row_bytes)

        background_view = memoryview(region['background'])
        mask = region['mask']
        output_view = memoryview(self._text_line_buffer)
        fg_hi = color >> 8
        fg_lo = color & 0xFF

        self._rendering_text = True
        try:
            self.set_window(
                region['x'], region['y'],
                region['x'] + width - 1,
                region['y'] + height - 1
            )

            for first_row in range(0, height, rows_per_chunk):
                row_count = min(rows_per_chunk, height - first_row)
                byte_count = row_count * row_bytes
                source_start = first_row * row_bytes

                # Copia apenas o bloco atual do fundo para o buffer reutilizavel.
                output_view[:byte_count] = background_view[source_start:source_start + byte_count]

                first_pixel = first_row * width
                last_pixel = first_pixel + row_count * width
                for indice in range(first_pixel, last_pixel):
                    if mask[indice]:
                        local = (indice - first_pixel) * 2
                        output_view[local] = fg_hi
                        output_view[local + 1] = fg_lo

                # Envia o bloco sem reconfigurar a janela do display.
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
                  color_objeto, color_fundo):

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