from micropython import const
import time
from font_bitmap import FONT_1, FONT_3

# Driver ST7789 - V6 (composicao com framebuf: frases e icones atualizados em uma unica janela SPI)

# =============================================================================
# DRIVER ST7789 - GUIA DE USO         display 240 x 280, ESP32, MicroPython
# =============================================================================
#
# REQUISITOS
#   - MicroPython 1.21 ou mais recente no ESP32 (o driver usa o modulo
#     framebuf, que ja vem no firmware). Para ver a sua versao, no REPL:
#         import sys; print(sys.version)
#   - Gravar no ESP32, na mesma pasta do seu programa (main.py):
#         st7789.py          este driver
#         font_bitmap.py     fontes de texto (Arial e Arial Rounded)
#                            -> gerado por: [converter_fonte.py]
#         *.mask             seus icones (um arquivo por icone)
#                            -> gerados por: [converter2.1.py]
#
# COMO COMECAR
#   from machine import Pin, SPI
#   import st7789
#
#   spi = SPI(2, baudrate=40000000, polarity=1, phase=1, sck=Pin(18), mosi=Pin(23))
#   tft = st7789.ST7789(spi, 240, 280, reset=Pin(4), dc=Pin(2), cs=Pin(5))
#   tft.init()                      # liga o display (chamar uma vez)
#   tft.fill(st7789.ORANGE)         # pinta a tela de laranja
#
#   Os pinos acima (SCK 18, MOSI 23, RESET 4, DC 2, CS 5) sao do exemplo:
#   ajuste para a ligacao do seu display.
#
# COORDENADAS
#   x = coluna (0 a 239), da esquerda para a direita.
#   y = linha  (0 a 279), de cima para baixo.
#   (0, 0) e o canto superior esquerdo. A posicao informada em cada funcao e
#   sempre o canto superior esquerdo do que sera desenhado.
#
# CORES
#   Prontas: st7789.BLACK  st7789.WHITE  st7789.RED     st7789.GREEN
#            st7789.BLUE   st7789.ORANGE st7789.YELLOW
#   Cor propria (RGB565), com r, g, b de 0 a 255:
#       cor = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
#
# FONTES (parametro font= do text)
#   font=1  Arial (padrao)      font=2  5x7 (pixelada)      font=3  Arial Rounded
#
# TEXTO FICA SEMPRE POR CIMA
#   Frases ficam por cima de icones, imagens e retangulos, sem precisar de
#   fundo proprio, e continuam visiveis quando o que esta atras e redesenhado.
#
# -----------------------------------------------------------------------------
# tft.init()
#   Liga e configura o display. Chamar uma unica vez, logo depois de criar o tft.
#
# -----------------------------------------------------------------------------
# tft.fill(cor)
#   Pinta a tela inteira com 'cor' e APAGA tudo que existia (textos, icones,
#   retangulos). Depois dele, desenhe o que quiser de novo.
#   Exemplo: tft.fill(st7789.BLACK)
#
# -----------------------------------------------------------------------------
# tft.fill_rect(x, y, largura, altura, cor)
#   Desenha um retangulo preenchido.
#     x, y      posicao do canto superior esquerdo
#     largura   tamanho na horizontal, em pixels
#     altura    tamanho na vertical, em pixels
#     cor       cor do retangulo
#   Exemplo: tft.fill_rect(10, 230, 60, 20, st7789.WHITE)
#
# -----------------------------------------------------------------------------
# tft.text(frase, x, y, cor, scale=1, font=1)
#   Escreve uma frase. Aparecem so as letras, sem fundo.
#     frase   texto a escrever (pode ser variavel: "TEMP: " + temperatura)
#     x, y    posicao do canto superior esquerdo da frase
#     cor     cor das letras
#     scale   (opcional) tamanho: 1 normal, 2 dobro, 3 triplo...
#     font    (opcional) 1, 2 ou 3 (veja FONTES)
#   Exemplos:
#     tft.text("DISPLAY", 100, 30, st7789.ORANGE)
#     tft.text("00:00:07", 50, 5, st7789.GREEN, 2)             # tamanho dobrado
#     tft.text("Arial Rounded", 5, 210, st7789.ORANGE, font=3)
#
#   REGRAS
#   - Chamar text() de novo na mesma posicao (mesmos x, y, scale e font)
#     SUBSTITUI a frase. O que sobrar da frase antiga e apagado sozinho
#     (ex.: "TEMP 100" -> "TEMP 9").
#   - PISCAR: chame text() de novo na mesma posicao com outra cor. A frase
#     troca de cor inteira, de uma vez:
#         tft.text("TEMP ALTA!", 80, 160, st7789.YELLOW)
#         time.sleep_ms(400)
#         tft.text("TEMP ALTA!", 80, 160, st7789.RED)
#   - Se frase e cor forem iguais aos da chamada anterior, nada e enviado ao
#     display. Pode chamar a cada ciclo do programa sem gastar tempo.
#   - Se duas frases se sobrepoem, a ultima escrita fica por cima.
#   - O que passar da borda da tela e cortado (nao da erro).
#
# -----------------------------------------------------------------------------
# tft.text_off(frase, x, y, scale=1, font=1)
#   Apaga a frase e mostra de volta o que havia atras dela.
#   Use os MESMOS x, y, scale e font do text().
#   Exemplo: tft.text_off("TEMP ALTA!", 80, 160)
#   Da erro (ValueError) se nunca houve texto naquela posicao.
#
# -----------------------------------------------------------------------------
# with tft.text_frame():  ...varias chamadas tft.text(...)...
#   Agrupa varios text() e so envia tudo ao display quando o bloco termina.
#   Bom para atualizar muitas frases de uma vez (hora, data, leituras...).
#   Exemplo:
#     with tft.text_frame():
#         tft.text(hora, 50, 5, st7789.GREEN, 2)
#         tft.text("TEMP: " + temperatura, 5, 30, st7789.YELLOW)
#         tft.text("UMID: " + umidade, 5, 45, st7789.YELLOW)
#
# -----------------------------------------------------------------------------
# tft.draw_icon(arquivo_mask, x, y, largura, altura, cor_icone, cor_fundo)
#   Desenha um icone a partir de um arquivo .mask.
#     arquivo_mask  nome do arquivo .mask gravado no ESP32, entre aspas
#     x, y          posicao do canto superior esquerdo do icone
#     largura       largura do icone, em pixels
#     altura        altura do icone, em pixels
#     cor_icone     cor do desenho do icone
#     cor_fundo     (opcional) cor atras do icone. Normalmente nao precisa:
#                   o driver usa a cor que ja esta atras (do fill ou do
#                   retangulo). So informe se atras do icone houver mais de
#                   uma cor (outro icone ou imagem); senao da ValueError.
#   Exemplo: tft.draw_icon("termometro.mask", 90, 100, 48, 48, st7789.GREEN)
#
#   FORMATO DO ARQUIVO .mask: 1 byte por pixel, sem cabecalho, linha por
#   linha, de cima para baixo. 0 = so fundo, 255 = cor cheia do icone, valores
#   intermediarios = borda suave. Tamanho do arquivo = largura x altura bytes
#   (um icone 48x48 tem 2304 bytes). Gerado por: converter2.1.py
#   largura e altura devem ser as da imagem convertida. Se forem maiores, da
#   erro "Arquivo de mascara incompleto"; se forem menores, o icone sai
#   distorcido.
#
#   MUDAR A COR / PISCAR: chame de novo com os mesmos x, y, largura e altura
#   e outra cor. O icone troca de cor de uma vez, e textos que estavam por
#   cima dele continuam la:
#         tft.draw_icon("termometro.mask", 90, 100, 48, 48, st7789.GREEN)
#         tft.draw_icon("termometro.mask", 90, 100, 48, 48, st7789.BLACK)
#
#   LIMITE: ate 4096 pixels (ex.: 64x64) o texto pode ficar por cima do icone.
#   Icones maiores sao desenhados em partes e NAO aceitam texto por cima
#   (da MemoryError) ate o proximo fill().
#
# -----------------------------------------------------------------------------
# tft.draw_rgb565(arquivo, x, y, largura, altura)
#   Desenha uma imagem colorida pronta (arquivo RGB565).
#     arquivo   nome do arquivo gravado no ESP32, entre aspas
#     x, y      posicao do canto superior esquerdo
#     largura, altura   tamanho da imagem em pixels (iguais aos do arquivo)
#   FORMATO DO ARQUIVO: 2 bytes por pixel, sem cabecalho, linha por linha,
#   de cima para baixo, com o byte mais significativo primeiro (a ordem em
#   que o display recebe). Gerado por: [digite aqui o nome do programa
#   conversor de imagem para RGB565]
#   Mesmo limite do icone: ate 4096 pixels aceita texto por cima.
#   Exemplo: tft.draw_rgb565("logo.rgb565", 170, 220, 30, 20)
#
# -----------------------------------------------------------------------------
# FUNCOES DE TESTE (desenham direto na tela; o que desenham nao e preservado
# atras de textos nem apagado por outras funcoes)
#   tft.pixel(x, y, cor)          acende um unico pixel
#   tft.draw_char(x, y, "A", cor) desenha uma letra 5x7 pixel a pixel (lento)
#
# OBSERVACAO SOBRE O DISPLAY
#   O driver usa y_offset = 20, valor deste modelo de 240x280. Se for usar
#   outro display e a imagem sair deslocada, ajuste: tft.y_offset = valor
#
# As demais funcoes do arquivo sao de uso interno do driver.
# =============================================================================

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



# ---------------------------------------------------------------------------
# V6 - composicao com framebuf (operacoes em C)
#
# Modelo de camadas (de baixo para cima):
#   1. cor de fill()
#   2. fundos: fill_rect(), draw_icon(), draw_rgb565()  (na ordem em que foram desenhados)
#   3. frases de text()                                (na ordem em que foram desenhadas)
#
# Cada atualizacao de frase monta o retangulo inteiro na RAM (fundo + letras na
# cor nova) e envia ao display em UMA janela SPI. Por isso a frase troca de cor
# de uma vez, sem efeito cortina, e sem precisar de fundo colorido.
# ---------------------------------------------------------------------------
import framebuf

_RGB565 = framebuf.RGB565
_MONO = framebuf.MONO_HLSB
_GS8 = framebuf.GS8
_FB = framebuf.FrameBuffer

_SOLID = const(0)
_BUF = const(1)


def _sw(c):
    # O framebuf guarda RGB565 em little-endian; o ST7789 recebe big-endian.
    # Trocando os bytes das cores, os bytes gravados ja saem na ordem do display.
    return ((c & 0xFF) << 8) | (c >> 8)


def _detect_key_after_palette():
    """Em blit(..., key, palette), algumas versoes comparam a chave com a cor
    ja convertida pela palette e outras com o indice original. Descobre qual."""
    pal = _FB(bytearray([0x34, 0x12, 0x78, 0x56]), 2, 1, _RGB565)
    src = _FB(bytearray([0x40]), 8, 1, _MONO)   # pixel0 = 0, pixel1 = 1
    dst = _FB(bytearray(4), 2, 1, _RGB565)
    dst.fill(0xAAAA)
    dst.blit(src, 0, 0, 0x1234, pal)
    return dst.pixel(0, 0) == 0xAAAA


_KEY_AFTER_PALETTE = _detect_key_after_palette()


class ST7789:
    def __init__(self, spi, width, height, reset, dc, cs,
                 band_bytes=8192, icon_max_pixels=4096, mask_cache_bytes=12288):
        self.spi = spi
        self.width = width
        self.height = height
        self.reset = reset
        self.dc = dc
        self.cs = cs

        self.cs(1)
        self.dc(1)
        self.x_offset = 0
        self.y_offset = 20   # <- valor tipico pra esse modelo

        # Buffers reutilizados (evitam alocar a cada comando/quadro)
        self._cmd = bytearray(1)
        self._caset = bytearray(4)
        self._raset = bytearray(4)

        # Area de montagem dos retangulos. Um retangulo que cabe aqui sai em
        # uma unica transmissao SPI. 8192 bytes = 4096 pixels (ex.: 64x64).
        band_bytes = max(band_bytes, width * 2)
        self._band = bytearray(band_bytes)
        self._band_mv = memoryview(self._band)

        self._fill_color = BLACK
        self._bg = []          # fundos: (x, y, w, h, tipo, dados, framebuf)
        self._unknown = []     # areas desenhadas sem fundo guardado (imagens grandes)
        self._regions = []     # frases, na ordem de desenho (a ultima fica por cima)
        self._by_key = {}      # (x, y, scale, font) -> frase

        self._glyphs = {}      # (font, scale) -> {char: glifo}
        self._masks = {}       # cache das mascaras de icone (GS8)
        self._masks_bytes = 0
        self._pals = {}        # cache das paletas de 256 cores dos icones

        self.icon_max_pixels = icon_max_pixels
        self.mask_cache_bytes = mask_cache_bytes

        # Paleta de 2 cores usada para colorir as letras: [fundo/chave, cor]
        self._tpal = bytearray(4)
        self._tpal_fb = _FB(self._tpal, 2, 1, _RGB565)

        self._frame_depth = 0
        self._frame_dirty = []

    # ------------------------------------------------------------------ SPI
    def write_cmd(self, cmd):
        self._cmd[0] = cmd
        self.cs(0)
        self.dc(0)
        self.spi.write(self._cmd)
        self.cs(1)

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
        self.write_data(bytearray([0x55]))  # 16 bits

        self.write_cmd(_MADCTL)
        self.write_data(bytearray([0x00]))

        self.write_cmd(0x21)

        self.write_cmd(_DISPON)
        time.sleep_ms(100)

    def set_window(self, x0, y0, x1, y1):
        x0 += self.x_offset
        x1 += self.x_offset
        y0 += self.y_offset
        y1 += self.y_offset

        c = self._caset
        c[0] = x0 >> 8
        c[1] = x0 & 0xFF
        c[2] = x1 >> 8
        c[3] = x1 & 0xFF
        self.write_cmd(_CASET)
        self.write_data(c)

        r = self._raset
        r[0] = y0 >> 8
        r[1] = y0 & 0xFF
        r[2] = y1 >> 8
        r[3] = y1 & 0xFF
        self.write_cmd(_RASET)
        self.write_data(r)

        self.write_cmd(_RAMWR)

    # --------------------------------------------------------------- fundos
    def _bg_add(self, x, y, w, h, kind, data):
        """Registra um fundo. Fundos totalmente cobertos pelo novo sao descartados."""
        x1 = x + w
        y1 = y + h
        keep = []
        for e in self._bg:
            if (x <= e[0] and y <= e[1] and
                    x1 >= e[0] + e[2] and y1 >= e[1] + e[3]):
                continue
            keep.append(e)
        fb = _FB(data, w, h, _RGB565) if kind == _BUF else None
        entry = (x, y, w, h, kind, data, fb)
        keep.append(entry)
        self._bg = keep

        # A nova area cobre por inteiro as areas "desconhecidas" dentro dela
        if self._unknown:
            self._unknown = [u for u in self._unknown
                             if not (x <= u[0] and y <= u[1] and
                                     x1 >= u[0] + u[2] and y1 >= u[1] + u[3])]
        return entry

    def _bg_find_buf(self, x, y, w, h):
        for e in self._bg:
            if e[4] == _BUF and e[0] == x and e[1] == y and e[2] == w and e[3] == h:
                return e
        return None

    def _bg_raise(self, entry):
        """Leva um fundo ja existente para o topo da pilha de fundos."""
        if self._bg[-1] is not entry:
            self._bg.remove(entry)
            self._bg.append(entry)

    # ------------------------------------------------------------- desenho
    def _fill_screen(self, color):
        n = len(self._band) // 2
        fb = _FB(self._band, n, 1, _RGB565)
        fb.fill(_sw(color))
        total = self.width * self.height
        self.set_window(0, 0, self.width - 1, self.height - 1)
        for _ in range(total // n):
            self.write_data(self._band)
        rem = total % n
        if rem:
            self.write_data(self._band_mv[:rem * 2])

    def fill(self, color):
        # Nova base para a tela inteira: fundos e frases anteriores deixam de existir.
        self._fill_color = color
        self._bg = []
        self._unknown = []
        for r in self._regions:
            r['visible'] = False
        self._fill_screen(color)

    def fill_rect(self, x, y, w, h, color):
        if w <= 0 or h <= 0:
            return
        self._bg_add(x, y, w, h, _SOLID, color)
        self._render((x, y, w, h))

    def pixel(self, x, y, color):
        # Escrita direta, sem registrar fundo (nao e usada por text()).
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
        total = width * height
        with open(path, "rb") as arquivo:
            if total <= self.icon_max_pixels:
                # Imagem pequena: guarda como fundo (texto pode ficar por cima)
                e = self._bg_find_buf(x, y, width, height)
                if e is None:
                    e = self._bg_add(x, y, width, height, _BUF, bytearray(total * 2))
                else:
                    self._bg_raise(e)
                if arquivo.readinto(e[5]) != total * 2:
                    raise ValueError("Arquivo de imagem incompleto")
                self._render((x, y, width, height))
                return

            # Imagem grande: envia em blocos, sem guardar o fundo
            self.set_window(x, y, x + width - 1, y + height - 1)
            while True:
                dados = arquivo.read(512)
                if not dados:
                    break
                self.write_data(dados)
        self._mark_unknown(x, y, width, height)

    def _mark_unknown(self, x, y, w, h):
        self._unknown.append((x, y, w, h))

    # --------------------------------------------------------------- icones
    def _get_mask(self, path, w, h):
        key = (path, w, h)
        fb = self._masks.get(key)
        if fb is not None:
            return fb
        total = w * h
        buf = bytearray(total)
        with open(path, "rb") as arquivo:
            if arquivo.readinto(buf) != total:
                raise ValueError("Arquivo de máscara incompleto")
        fb = _FB(buf, w, h, _GS8)
        if self._masks_bytes + total <= self.mask_cache_bytes:
            self._masks[key] = fb
            self._masks_bytes += total
        return fb

    def _get_palette(self, color_objeto, color_fundo):
        """Tabela de 256 entradas: valor da mascara -> pixel RGB565 misturado."""
        key = (color_objeto, color_fundo)
        fb = self._pals.get(key)
        if fb is not None:
            return fb
        if len(self._pals) >= 8:
            self._pals.clear()

        fg_r = (color_objeto >> 11) & 0x1F
        fg_g = (color_objeto >> 5) & 0x3F
        fg_b = color_objeto & 0x1F
        bg_r = (color_fundo >> 11) & 0x1F
        bg_g = (color_fundo >> 5) & 0x3F
        bg_b = color_fundo & 0x1F

        buf = bytearray(512)
        for a in range(256):
            na = 255 - a
            r = (fg_r * a + bg_r * na + 127) // 255
            g = (fg_g * a + bg_g * na + 127) // 255
            b = (fg_b * a + bg_b * na + 127) // 255
            p = (r << 11) | (g << 5) | b
            buf[a * 2] = p >> 8
            buf[a * 2 + 1] = p & 0xFF
        fb = _FB(buf, 256, 1, _RGB565)
        self._pals[key] = fb
        return fb

    def _under_color(self, x, y, w, h, own):
        """Cor uniforme que existe atras de um retangulo (ou None se nao for uniforme).

        Parte da cor de fill() e considera os fundos desenhados depois: um
        retangulo solido que cobre tudo vira a nova base; qualquer outro fundo
        que toque a area (icone, imagem) torna o fundo nao uniforme."""
        for u in self._unknown:
            if u[0] < x + w and u[0] + u[2] > x and u[1] < y + h and u[1] + u[3] > y:
                return None
        color = self._fill_color
        mixed = False
        x1 = x + w
        y1 = y + h
        for e in self._bg:
            if e is own:
                continue
            if e[0] < x1 and e[0] + e[2] > x and e[1] < y1 and e[1] + e[3] > y:
                if (e[4] == _SOLID and e[0] <= x and e[1] <= y and
                        e[0] + e[2] >= x1 and e[1] + e[3] >= y1):
                    color = e[5]
                    mixed = False
                else:
                    mixed = True
        return None if mixed else color

    def draw_icon(self, mask_path, x, y, width, height,
                  color_objeto, color_fundo=None):
        """Desenha o icone. Sem color_fundo, usa a cor que ja esta atras dele."""
        total = width * height
        if total <= 0:
            return

        e = self._bg_find_buf(x, y, width, height)
        if color_fundo is None:
            color_fundo = self._under_color(x, y, width, height, e)
            if color_fundo is None:
                raise ValueError(
                    "Fundo atras do icone nao e uma cor unica: informe color_fundo")

        if total > self.icon_max_pixels:
            self._draw_icon_chunks(mask_path, x, y, width, height,
                                   color_objeto, color_fundo)
            return

        mask = self._get_mask(mask_path, width, height)
        pal = self._get_palette(color_objeto, color_fundo)

        # O buffer RGB565 do icone e reaproveitado a cada redesenho.
        if e is None:
            e = self._bg_add(x, y, width, height, _BUF, bytearray(total * 2))
        else:
            self._bg_raise(e)

        # Mistura as cores em C (mascara -> paleta) e envia tudo de uma vez.
        e[6].blit(mask, 0, 0, -1, pal)
        self._render((x, y, width, height))

    def _draw_icon_chunks(self, mask_path, x, y, width, height,
                          color_objeto, color_fundo):
        """Icone maior que icon_max_pixels: enviado em blocos e sem fundo guardado."""
        pal = self._get_palette(color_objeto, color_fundo)
        rows = max(1, (len(self._band) // 2) // width)
        rows = min(rows, height)
        mask_buf = bytearray(rows * width)
        out = self._band
        self.set_window(x, y, x + width - 1, y + height - 1)
        with open(mask_path, "rb") as arquivo:
            restantes = height
            while restantes > 0:
                n = min(rows, restantes)
                q = n * width
                mv = memoryview(mask_buf)[:q]
                if arquivo.readinto(mv) != q:
                    raise ValueError("Arquivo de máscara incompleto")
                src = _FB(mask_buf, width, n, _GS8)
                dst = _FB(self._band_mv[:q * 2], width, n, _RGB565)
                dst.blit(src, 0, 0, -1, pal)
                self.write_data(self._band_mv[:q * 2])
                restantes -= n
        self._mark_unknown(x, y, width, height)

    # ---------------------------------------------------------------- texto
    def _make_glyph(self, font, ch, scale):
        """Cria (uma vez) a mascara de 1 bit de um caractere ja na escala pedida."""
        g = get_glyph_data(font, ch)
        if g is None:
            return False

        gw = g["width"]
        gh = g["height"]
        sw = gw * scale
        sh = gh * scale
        fb = None
        if sw > 0 and sh > 0:
            pw = (sw + 7) & ~7
            fb = _FB(bytearray((pw >> 3) * sh), pw, sh, _MONO)
            bitmap = g["bitmap"]
            layout = g["layout"]
            for col in range(gw):
                for row in range(gh):
                    if layout == "columns":
                        on = bitmap[col] & (1 << row)
                    elif layout == "rows":
                        on = bitmap[row] & (1 << col)
                    else:
                        raise ValueError("Layout de bitmap nao suportado: {}".format(layout))
                    if on:
                        if scale == 1:
                            fb.pixel(col, row, 1)
                        else:
                            fb.fill_rect(col * scale, row * scale, scale, scale, 1)

        return (fb, sw, sh, g["x_offset"] * scale, g["y_offset"] * scale,
                g["advance"] * scale)

    def _layout(self, txt, x, y, scale, font):
        """Cria ou atualiza a frase (mascara de 1 bit do texto inteiro).

        Retorna (frase, retangulo_antigo). O retangulo antigo so existe quando o
        texto mudou e a frase estava visivel; ele precisa ser apagado.
        """
        key = (x, y, scale, font)
        region = self._by_key.get(key)
        if region is not None and region['text'] == txt:
            return region, None

        font_data = get_font_data(font)
        gkey = (font, scale)
        cache = self._glyphs.get(gkey)
        if cache is None:
            cache = {}
            self._glyphs[gkey] = cache

        missing_adv = (font_data.get("width", 0) + font_data.get("spacing", 0)) * scale
        items = []
        cx = 0
        min_x = max_x = min_y = max_y = None

        for ch in txt:
            g = cache.get(ch)
            if g is None:
                g = self._make_glyph(font, ch, scale)
                cache[ch] = g
            if g is False:
                cx += missing_adv
                continue

            fb, gw, gh, xo, yo, adv = g
            gx = cx + xo
            if fb is not None:
                items.append((fb, gx, yo))
                # Limites visuais = celulas dos glifos (mesmo criterio do driver anterior)
                if min_x is None:
                    min_x = gx
                    max_x = gx + gw
                    min_y = yo
                    max_y = yo + gh
                else:
                    if gx < min_x:
                        min_x = gx
                    if gx + gw > max_x:
                        max_x = gx + gw
                    if yo < min_y:
                        min_y = yo
                    if yo + gh > max_y:
                        max_y = yo + gh
            cx += adv

        old = None
        if region is None:
            region = {'x': x, 'y': y, 'w': 0, 'h': 0, 'text': txt,
                      'color': 0, 'visible': False, 'mask': None, 'buf': None}
            self._regions.append(region)
            self._by_key[key] = region
        elif region['visible'] and region['w'] > 0:
            old = (region['x'], region['y'], region['w'], region['h'])

        region['text'] = txt
        if min_x is None:
            region['w'] = 0
            region['h'] = 0
            region['mask'] = None
            return region, old

        w = max_x - min_x
        h = max_y - min_y
        region['x'] = x + min_x
        region['y'] = y + min_y
        region['w'] = w
        region['h'] = h

        mw = (w + 7) & ~7
        need = (mw >> 3) * h
        buf = region['buf']
        if buf is None or len(buf) < need:
            buf = bytearray(need)
            region['buf'] = buf
        mask = _FB(buf, mw, h, _MONO)
        mask.fill(0)
        for fb, gx, gy in items:
            mask.blit(fb, gx - min_x, gy - min_y, 0)
        region['mask'] = mask
        return region, old

    def register_text_region(self, txt, x, y, scale=1, font=1):
        """Opcional: prepara a frase (mascara) sem desenhar nada na tela."""
        if not isinstance(scale, int) or scale < 1:
            raise ValueError("A escala deve ser um inteiro maior que zero")
        region, _ = self._layout(txt, x, y, scale, font)
        if region['w'] == 0:
            return None
        return region

    def text(self, txt, x, y, color, scale=1, font=1):
        if not isinstance(scale, int) or scale < 1:
            raise ValueError("A escala deve ser um inteiro maior que zero")

        region, old = self._layout(txt, x, y, scale, font)

        if region['w'] == 0:
            # Texto sem area visivel: apenas apaga o que havia antes
            if old is not None:
                region['visible'] = False
                self._queue(old)
            return

        # Nada mudou (mesmo texto, mesma cor, ja visivel): nao envia nada ao display
        if old is None and region['visible'] and region['color'] == color:
            return

        # A frase desenhada por ultimo fica por cima das outras
        if self._regions[-1] is not region:
            self._regions.remove(region)
            self._regions.append(region)
        region['color'] = color
        region['visible'] = True

        rx = region['x']
        ry = region['y']
        rx1 = rx + region['w']
        ry1 = ry + region['h']
        if old is not None:
            # Texto mudou: repinta a area antiga e a nova juntas
            rx = min(rx, old[0])
            ry = min(ry, old[1])
            rx1 = max(rx1, old[0] + old[2])
            ry1 = max(ry1, old[1] + old[3])
        self._queue((rx, ry, rx1 - rx, ry1 - ry))

    def text_off(self, txt, x, y, scale=1, font=1):
        """Apaga a frase, mostrando de volta o fundo (icone, cor de fill...)."""
        region = self._by_key.get((x, y, scale, font))
        if region is None:
            raise ValueError("Regiao de texto nao encontrada")
        if region['w'] == 0 or not region['visible']:
            return
        region['visible'] = False
        self._queue((region['x'], region['y'], region['w'], region['h']))

    def text_frame(self):
        """Agrupa varias chamadas text(): os pixels so saem ao fechar o bloco.

            with tft.text_frame():
                tft.text(...)
                tft.text(...)
        """
        return _TextFrame(self)

    def _begin_text_frame(self):
        if self._frame_depth == 0:
            self._frame_dirty = []
        self._frame_depth += 1

    def _end_text_frame(self):
        if self._frame_depth <= 0:
            raise RuntimeError("text_frame() nao foi iniciado")
        self._frame_depth -= 1
        if self._frame_depth == 0:
            dirty = self._frame_dirty
            self._frame_dirty = []
            for rect in dirty:
                self._render(rect)

    def _queue(self, rect):
        if self._frame_depth:
            if rect not in self._frame_dirty:
                self._frame_dirty.append(rect)
        else:
            self._render(rect)

    # ---------------------------------------------------------- composicao
    def _render(self, rect):
        """Monta o retangulo (fundo + frases) na RAM e envia ao display."""
        rx, ry, rw, rh = rect
        x0 = rx if rx > 0 else 0
        y0 = ry if ry > 0 else 0
        x1 = rx + rw
        if x1 > self.width:
            x1 = self.width
        y1 = ry + rh
        if y1 > self.height:
            y1 = self.height
        if x1 <= x0 or y1 <= y0:
            return

        for ux, uy, uw, uh in self._unknown:
            if ux < x1 and ux + uw > x0 and uy < y1 and uy + uh > y0:
                raise MemoryError(
                    "Fundo desta area nao foi guardado (imagem grande); "
                    "execute fill() ou redesenhe com imagem menor.")

        w = x1 - x0
        rows = len(self._band) // (w * 2)
        if rows < 1:
            raise MemoryError("Retangulo largo demais para o buffer")

        self.set_window(x0, y0, x1 - 1, y1 - 1)

        fill_sw = _sw(self._fill_color)
        tpal = self._tpal
        tpal_fb = self._tpal_fb
        regions = self._regions
        bg = self._bg

        by = y0
        while by < y1:
            bh = y1 - by
            if bh > rows:
                bh = rows
            by1 = by + bh
            size = w * bh * 2
            view = self._band_mv[:size]
            fb = _FB(view, w, bh, _RGB565)

            # 1) cor de fill()
            fb.fill(fill_sw)

            # 2) fundos (icones, imagens, retangulos)
            for e in bg:
                ex = e[0]
                ey = e[1]
                if ex < x1 and ex + e[2] > x0 and ey < by1 and ey + e[3] > by:
                    if e[4] == _SOLID:
                        fb.fill_rect(ex - x0, ey - by, e[2], e[3], _sw(e[5]))
                    else:
                        fb.blit(e[6], ex - x0, ey - by)

            # 3) frases visiveis, na ordem de desenho
            for r in regions:
                if not r['visible']:
                    continue
                tx = r['x']
                ty = r['y']
                if tx < x1 and tx + r['w'] > x0 and ty < by1 and ty + r['h'] > by:
                    c = r['color']
                    tpal[2] = c >> 8
                    tpal[3] = c & 0xFF
                    if _KEY_AFTER_PALETTE:
                        key = 0xFFFF if c == 0 else 0
                        tpal[0] = key & 0xFF
                        tpal[1] = key >> 8
                    else:
                        key = 0
                        tpal[0] = 0
                        tpal[1] = 0
                    fb.blit(r['mask'], tx - x0, ty - by, key, tpal_fb)

            # Um unico envio para o retangulo (ou um por faixa, se for grande)
            self.write_data(view)
            by = by1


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
