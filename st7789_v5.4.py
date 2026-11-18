from micropython import const
import time
from font_bitmap import FONT_1, FONT_3

# Driver ST7789 V6 - compositor retido por camadas (inspirado nos principios do displayio)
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
    """ST7789 com compositor retido por camadas e buffer de poucas linhas.

    A tela nao e lida de volta. O estado visual e mantido em:
      - cor-base de fill();
      - camadas graficas desenhadas pelo driver;
      - regioes de texto com suas mascaras de spans.

    Ao alterar texto ou desenho, somente a regiao afetada e recomposta.
    """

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
        self._rendering_scene = False
        self._fill_color = BLACK

        # Estado retido: imagens/formas graficas e frases, em ordem de desenho.
        self._graphic_layers = []
        self._scene_bytes = 0
        self._scene_memory_limit = 36 * 1024
        self._scene_order = 0
        self._text_regions = []

        # Cache de rasterizacao de caracteres. Nao guarda imagens de fundo.
        self._glyph_span_cache = {}
        self._mask_fill_cache = {}
        self._text_color_cache = {}

        # Buffer temporario fixo: 4 linhas RGB565 da largura maxima do display.
        # 240 * 2 * 4 = 1920 bytes para a tela utilizada.
        self._render_buffer = bytearray(max(512, width * 2 * 4))

        self._text_frame_depth = 0
        self._frame_dirty_rects = []
        self._text_merge_gap = 8

    # ------------------------------------------------------------------
    # Comunicacao ST7789
    # ------------------------------------------------------------------
    def write_cmd(self, cmd):
        self._window_active = False
        self.cs(0)
        self.dc(0)
        self.spi.write(bytearray([cmd]))
        self.cs(1)
        if cmd == _RAMWR:
            self._window_active = True

    def write_data(self, data):
        self.cs(0)
        self.dc(1)
        self.spi.write(data)
        self.cs(1)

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
        """Define janela usando coordenadas logicas do painel."""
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

    # ------------------------------------------------------------------
    # Fundo e primitivas graficas
    # ------------------------------------------------------------------
    def fill(self, color):
        """Define a nova base e limpa as camadas graficas/textuais visiveis."""
        self._fill_color = color
        self._graphic_layers = []
        self._scene_bytes = 0
        self._scene_order = 0
        self._frame_dirty_rects = []
        for region in self._text_regions:
            region['visible'] = False
            # A nova tela inicia uma nova pilha: textos reapresentados depois
            # do fill() recebem ordem coerente com os novos desenhos.
            region['order'] = 0

        self.set_window(0, 0, self.width - 1, self.height - 1)
        hi = color >> 8
        lo = color & 0xFF
        chunk_pixels = 256
        buf = bytearray(chunk_pixels * 2)
        for pos in range(0, len(buf), 2):
            buf[pos] = hi
            buf[pos + 1] = lo
        total_pixels = self.width * self.height
        full_chunks = total_pixels // chunk_pixels
        for _ in range(full_chunks):
            self.write_data(buf)
        remainder = total_pixels % chunk_pixels
        if remainder:
            self.write_data(memoryview(buf)[:remainder * 2])

    def _clip_rect(self, x, y, width, height):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + width)
        y1 = min(self.height, y + height)
        if x0 >= x1 or y0 >= y1:
            return None
        return (x0, y0, x1, y1)

    def _next_order(self):
        self._scene_order += 1
        return self._scene_order

    def _find_graphic_layer(self, key):
        for layer in self._graphic_layers:
            if layer['key'] == key:
                return layer
        return None

    def _remove_graphic_layer(self, layer):
        for index in range(len(self._graphic_layers)):
            if self._graphic_layers[index] is layer:
                self._graphic_layers.pop(index)
                pixels = layer.get('pixels')
                if pixels is not None:
                    self._scene_bytes -= len(pixels)
                return

    def _put_graphic_layer(self, layer):
        """Insere um desenho ou atualiza a mesma camada sem mudar seu Z-order."""
        key = layer['key']
        old = self._find_graphic_layer(key)
        old_size = len(old['pixels']) if old is not None and old.get('pixels') is not None else 0
        new_pixels = layer.get('pixels')
        new_size = len(new_pixels) if new_pixels is not None else 0
        old_rect = None

        if self._scene_bytes - old_size + new_size > self._scene_memory_limit:
            raise MemoryError(
                "Camadas graficas excederam o limite de memoria do ST7789 V6"
            )

        if old is not None:
            old_rect = (old['x'], old['y'], old['width'], old['height'])
            # Atualizar um sprite existente nao pode faze-lo saltar para a
            # frente de um texto que ja estava desenhado acima dele.
            layer_order = old['order']
            self._remove_graphic_layer(old)
        else:
            layer_order = self._next_order()

        x, y, w, h = layer['x'], layer['y'], layer['width'], layer['height']
        x1, y1 = x + w, y + h

        # Uma camada opaca so descarta camadas graficas que estejam ABAIXO
        # dela e integralmente cobertas. Camadas superiores sao preservadas.
        for previous in self._graphic_layers[:]:
            px, py = previous['x'], previous['y']
            covered = (x <= px and y <= py and
                       x1 >= px + previous['width'] and
                       y1 >= py + previous['height'])
            if covered and previous.get('order', 0) < layer_order:
                self._remove_graphic_layer(previous)

        layer['order'] = layer_order
        self._graphic_layers.append(layer)
        if new_pixels is not None:
            self._scene_bytes += new_size

        # Se a geometria mudar, limpa tambem a area antiga para nao deixar
        # pixels residuais do tamanho anterior.
        if old_rect is not None:
            self._queue_scene_rect(*old_rect)
        self._queue_scene_rect(x, y, w, h)

    def fill_rect(self, x, y, w, h, color):
        if w <= 0 or h <= 0:
            return
        self._put_graphic_layer({
            'scene_kind': 'solid',
            'key': ('rect', x, y, w, h),
            'x': x, 'y': y, 'width': w, 'height': h,
            'color': color,
        })

    def pixel(self, x, y, color):
        self.fill_rect(x, y, 1, 1, color)

    def draw_char(self, x, y, char, color):
        if char not in FONT:
            return
        self.text(char, x, y, color, font=2)

    def draw_rgb565(self, path, x, y, width, height):
        """Registra imagem RGB565 no sistema de camadas sem carrega-la toda na RAM."""
        if width <= 0 or height <= 0:
            return
        expected = width * height * 2
        with open(path, 'rb') as arquivo:
            arquivo.seek(0, 2)
            actual = arquivo.tell()
        if actual < expected:
            raise ValueError("Arquivo RGB565 menor que a imagem solicitada")
        self._put_graphic_layer({
            'scene_kind': 'file',
            'key': ('rgb565', x, y, width, height),
            'x': x, 'y': y, 'width': width, 'height': height,
            'path': path,
        })

    def draw_icon(self, mask_path, x, y, width, height,
                  color_objeto, color_fundo=None):
        """Atualiza uma camada de icone RGB565 em coordenadas fixas.

        color_fundo=None usa a cor-base atual de fill(). Se o mesmo icone
        (mesma posicao e dimensao) for atualizado, seu Z-order e preservado.
        Um color_fundo explicito continua sendo respeitado.
        """
        if width <= 0 or height <= 0:
            return

        if color_fundo is None:
            color_fundo = self._fill_color

        total = width * height
        expected_bytes = total * 2
        key = ('icon', x, y, width, height)
        old = self._find_graphic_layer(key)
        old_pixels = old.get('pixels') if old is not None else None

        # Confere o arquivo antes de alocar ou reutilizar o buffer do icone.
        with open(mask_path, 'rb') as arquivo:
            arquivo.seek(0, 2)
            mask_size = arquivo.tell()
            if mask_size < total:
                raise ValueError("Arquivo de mascara incompleto")
            arquivo.seek(0)

            if old_pixels is not None and len(old_pixels) == expected_bytes:
                pixels = old_pixels
            else:
                old_size = len(old_pixels) if old_pixels is not None else 0
                if self._scene_bytes - old_size + expected_bytes > self._scene_memory_limit:
                    raise MemoryError(
                        "Memoria insuficiente para manter esta camada de icone"
                    )
                try:
                    pixels = bytearray(expected_bytes)
                except MemoryError:
                    raise MemoryError(
                        "Memoria insuficiente para criar o buffer RGB565 do icone"
                    )

            fg_r = (color_objeto >> 11) & 0x1F
            fg_g = (color_objeto >> 5) & 0x3F
            fg_b = color_objeto & 0x1F
            bg_r = (color_fundo >> 11) & 0x1F
            bg_g = (color_fundo >> 5) & 0x3F
            bg_b = color_fundo & 0x1F

            for row in range(height):
                mascara = arquivo.read(width)
                if len(mascara) != width:
                    raise ValueError("Falha de leitura no arquivo de mascara")
                base = row * width * 2
                for col, alpha in enumerate(mascara):
                    r = (fg_r * alpha + bg_r * (255 - alpha) + 127) // 255
                    g = (fg_g * alpha + bg_g * (255 - alpha) + 127) // 255
                    b = (fg_b * alpha + bg_b * (255 - alpha) + 127) // 255
                    pixel_value = (r << 11) | (g << 5) | b
                    pos = base + col * 2
                    pixels[pos] = pixel_value >> 8
                    pixels[pos + 1] = pixel_value & 0xFF

        layer = {
            'scene_kind': 'rgb565',
            'key': key,
            'x': x, 'y': y, 'width': width, 'height': height,
            'pixels': pixels,
        }
        self._put_graphic_layer(layer)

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
            # Uma string vazia, composta apenas por espacos ou por caracteres
            # inexistentes deve limpar a frase anterior na mesma posicao.
            if region is None:
                return None
            region['text'] = txt
            region['runs'] = bytearray()
            region['row_offsets'] = bytearray((region['height'] + 1) * 2)
            region['mask_version'] = region.get('mask_version', 0) + 1
            return region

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
            if region is None:
                return None
            region['text'] = txt
            region['runs'] = bytearray()
            region['row_offsets'] = bytearray((region['height'] + 1) * 2)
            region['mask_version'] = region.get('mask_version', 0) + 1
            return region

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

    # ------------------------------------------------------------------
    # Texto e agrupamento de quadros
    # ------------------------------------------------------------------
    def text(self, txt, x, y, color, scale=1, font=1):
        region = self.register_text_region(txt, x, y, scale, font)
        if region is not None:
            region['scene_kind'] = 'text'
            self.draw_text_buffer(txt, x, y, color, scale, font)

    def text_frame(self):
        return _TextFrame(self)

    def _begin_text_frame(self):
        if self._text_frame_depth == 0:
            self._frame_dirty_rects = []
        self._text_frame_depth += 1

    def _end_text_frame(self):
        if self._text_frame_depth <= 0:
            raise RuntimeError("text_frame() nao foi iniciado")
        self._text_frame_depth -= 1
        if self._text_frame_depth == 0:
            dirty = self._frame_dirty_rects
            self._frame_dirty_rects = []
            self._render_scene_rects(dirty)

    def _queue_scene_rect(self, x, y, width, height):
        rect = (x, y, width, height)
        if self._text_frame_depth:
            self._frame_dirty_rects.append(rect)
        else:
            self._render_scene_rects([rect])

    def _queue_text_region(self, region):
        self._queue_scene_rect(
            region['x'], region['y'], region['width'], region['height']
        )

    def text_off(self, txt, x, y, scale=1, font=1):
        region = self._find_text_region(txt, x, y, scale, font)
        if region is None or region['width'] == 0 or region['height'] == 0:
            return
        region['visible'] = False
        self._queue_text_region(region)

    def draw_text_buffer(self, txt, x, y, color, scale=1, font=1):
        region = self._find_text_region(txt, x, y, scale, font)
        if region is None or region['width'] == 0 or region['height'] == 0:
            return
        region['scene_kind'] = 'text'
        region['color'] = color
        region['visible'] = True
        # A camada de texto recebe ordem apenas na primeira exibicao. Piscar,
        # trocar cor ou atualizar o conteudo nao altera sua posicao na pilha.
        if not region.get('order', 0):
            region['order'] = self._next_order()
        self._queue_text_region(region)

    def _get_text_color_line(self, color):
        line = self._text_color_cache.get(color)
        if line is None:
            if len(self._text_color_cache) >= 12:
                self._text_color_cache = {}
            line = bytearray(self.width * 2)
            hi = color >> 8
            lo = color & 0xFF
            for pos in range(0, len(line), 2):
                line[pos] = hi
                line[pos + 1] = lo
            self._text_color_cache[color] = line
        return line

    def _merge_dirty_rects(self, rects):
        """Une retangulos que se sobrepoem ou frases vizinhas na mesma linha."""
        pending = []
        for x, y, w, h in rects:
            clipped = self._clip_rect(x, y, w, h)
            if clipped is not None:
                pending.append([clipped[0], clipped[1], clipped[2], clipped[3]])

        groups = []
        while pending:
            current = pending.pop(0)
            changed = True
            while changed:
                changed = False
                i = 0
                while i < len(pending):
                    other = pending[i]
                    overlap = (current[0] < other[2] and current[2] > other[0] and
                               current[1] < other[3] and current[3] > other[1])
                    same_line = (current[1] == other[1] and
                                 max(0, max(current[0], other[0]) -
                                     min(current[2], other[2])) <= self._text_merge_gap)
                    if overlap or same_line:
                        current[0] = min(current[0], other[0])
                        current[1] = min(current[1], other[1])
                        current[2] = max(current[2], other[2])
                        current[3] = max(current[3], other[3])
                        pending.pop(i)
                        changed = True
                    else:
                        i += 1
            groups.append(current)
        return groups

    def _render_scene_rects(self, rects):
        if not rects:
            return
        for rect in self._merge_dirty_rects(rects):
            self._render_scene_rect(rect[0], rect[1], rect[2], rect[3])

    def _render_scene_rect(self, x0, y0, x1, y1):
        """Compõe camadas por linha, sem snapshot do fundo nem framebuffer."""
        clipped = self._clip_rect(x0, y0, x1 - x0, y1 - y0)
        if clipped is None:
            return
        x0, y0, x1, y1 = clipped
        width = x1 - x0
        height = y1 - y0
        row_bytes = width * 2
        if row_bytes > len(self._render_buffer):
            raise ValueError("Regiao excede a largura do buffer de composicao")

        layers = []
        for layer in self._graphic_layers:
            if (layer['x'] < x1 and layer['x'] + layer['width'] > x0 and
                    layer['y'] < y1 and layer['y'] + layer['height'] > y0):
                layers.append(layer)
        for region in self._text_regions:
            if not region.get('visible', False):
                continue
            if (region['x'] < x1 and region['x'] + region['width'] > x0 and
                    region['y'] < y1 and region['y'] + region['height'] > y0):
                layers.append(region)
        layers.sort(key=lambda item: item.get('order', 0))

        # Abre imagens RGB565 armazenadas em arquivo apenas durante esta
        # composicao. Isso evita carregar imagens grandes na RAM do ESP32.
        file_handles = []
        try:
            for layer in layers:
                if layer.get('scene_kind') == 'file':
                    file_handles.append((layer, open(layer['path'], 'rb')))

            file_by_id = {}
            pixel_views = {}
            text_views = {}
            for layer, handle in file_handles:
                file_by_id[id(layer)] = handle
            for layer in layers:
                kind = layer.get('scene_kind')
                if kind == 'rgb565':
                    pixel_views[id(layer)] = memoryview(layer['pixels'])
                elif kind == 'text':
                    text_views[id(layer)] = memoryview(
                        self._get_text_color_line(layer['color'])
                    )

            output = memoryview(self._render_buffer)
            base_hi = self._fill_color >> 8
            base_lo = self._fill_color & 0xFF
            rows_per_chunk = max(1, len(self._render_buffer) // row_bytes)

            self._rendering_scene = True
            self.set_window(x0, y0, x1 - 1, y1 - 1)

            for first_row in range(0, height, rows_per_chunk):
                row_count = min(rows_per_chunk, height - first_row)
                byte_count = row_count * row_bytes

                for local_row in range(row_count):
                    screen_y = y0 + first_row + local_row
                    target_row = local_row * row_bytes

                    # Camada-base: cor atual de fill().
                    pos = target_row
                    end = target_row + row_bytes
                    while pos < end:
                        output[pos] = base_hi
                        output[pos + 1] = base_lo
                        pos += 2

                    # Desenha graficos e textos por ordem de chamada.
                    for layer in layers:
                        lx = layer['x']
                        ly = layer['y']
                        lw = layer['width']
                        lh = layer['height']
                        if screen_y < ly or screen_y >= ly + lh:
                            continue
                        left = max(x0, lx)
                        right = min(x1, lx + lw)
                        if left >= right:
                            continue
                        target = target_row + (left - x0) * 2
                        size = (right - left) * 2
                        kind = layer.get('scene_kind')

                        if kind == 'solid':
                            color = layer['color']
                            hi = color >> 8
                            lo = color & 0xFF
                            stop = target + size
                            while target < stop:
                                output[target] = hi
                                output[target + 1] = lo
                                target += 2

                        elif kind == 'rgb565':
                            source = ((screen_y - ly) * lw + left - lx) * 2
                            pixels_view = pixel_views[id(layer)]
                            output[target:target + size] = pixels_view[source:source + size]

                        elif kind == 'file':
                            source = ((screen_y - ly) * lw + left - lx) * 2
                            handle = file_by_id[id(layer)]
                            handle.seek(source)
                            data = handle.read(size)
                            if len(data) != size:
                                raise ValueError("Arquivo RGB565 incompleto durante a composicao")
                            output[target:target + size] = data

                        elif kind == 'text':
                            region_row = screen_y - ly
                            offsets = layer['row_offsets']
                            offset = region_row * 2
                            first_run = offsets[offset] | (offsets[offset + 1] << 8)
                            next_run = offsets[offset + 2] | (offsets[offset + 3] << 8)
                            runs = layer['runs']
                            color_view = text_views[id(layer)]
                            for run_index in range(first_run, next_run):
                                run_pos = run_index * 4
                                run_x = lx + runs[run_pos + 2]
                                run_end = run_x + runs[run_pos + 3]
                                run_left = max(x0, run_x)
                                run_right = min(x1, run_end)
                                if run_left >= run_right:
                                    continue
                                dest = target_row + (run_left - x0) * 2
                                source = (run_left - x0) * 2
                                count = (run_right - run_left) * 2
                                output[dest:dest + count] = color_view[source:source + count]

                self.write_data(output[:byte_count])
        finally:
            self._rendering_scene = False
            for layer, handle in file_handles:
                try:
                    handle.close()
                except Exception:
                    pass

    # Nome mantido para facilitar depuracao e compatibilidade com ferramentas
    # que inspecionam a rotina de renderizacao antiga.
    def _render_text_regions(self, dirty_regions):
        self._render_scene_rects(dirty_regions)


class _TextFrame:
    def __init__(self, display):
        self.display = display

    def __enter__(self):
        self.display._begin_text_frame()
        return self.display

    def __exit__(self, exc_type, exc_value, traceback):
        self.display._end_text_frame()
        return False
