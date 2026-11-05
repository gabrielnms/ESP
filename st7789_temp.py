from micropython import const
import time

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
    "0": [0x3E, 0x45, 0x49, 0x51, 0x3E],
    "1": [0x00, 0x21, 0x7F, 0x01, 0x00],
    "2": [0x23, 0x45, 0x49, 0x51, 0x21],
    "3": [0x42, 0x41, 0x51, 0x69, 0x46],
    "4": [0x0C, 0x14, 0x24, 0x7F, 0x04],
    "5": [0x72, 0x51, 0x51, 0x51, 0x4E],
    "6": [0x1E, 0x29, 0x49, 0x49, 0x06],
    "7": [0x40, 0x47, 0x48, 0x50, 0x60],
    "8": [0x36, 0x49, 0x49, 0x49, 0x36],
    "9": [0x30, 0x49, 0x49, 0x4A, 0x3C],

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

    def write_cmd(self, cmd):
        self.cs(0)
        self.dc(0)
        self.spi.write(bytearray([cmd]))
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
    
    def fill(self, color):
        self.set_window(0, 0, self.width - 1, self.height - 1)

        hi = color >> 8
        lo = color & 0xFF

        total_pixels = self.width * self.height
        chunk = 256

        buf = bytearray(chunk * 2)
        for i in range(0, len(buf), 2):
            buf[i] = hi
            buf[i+1] = lo

        for _ in range(total_pixels // chunk):
            self.write_data(buf)

        # resto (ESSENCIAL)
        rem = total_pixels % chunk
        if rem:
            self.write_data(buf[:rem * 2])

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

    def text(self, txt, x, y, color):
        for i, char in enumerate(txt):
            self.draw_text_buffer(txt, x, y, color)
    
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
    
    def draw_text_buffer(self, txt, x, y, color):

        width = len(txt) * 6
        height = 7

        if width == 0:
            return

        # Separa os canais da cor RGB565
        fg_hi = color >> 8
        fg_lo = color & 0xFF

        # Buffer com os pixels das letras
        buf = bytearray(width * height * 2)

        # Máscara: indica onde existem pixels das letras
        mascara = bytearray(width * height)

        # Monta a frase inteira no buffer
        for i, char in enumerate(txt):

            if char not in FONT:
                continue

            bitmap = FONT[char]
            char_x = i * 6

            for col in range(5):
                for row in range(7):

                    if bitmap[col] & (1 << row):

                        indice = row * width + char_x + col

                        mascara[indice] = 1

                        pixel_index = indice * 2

                        buf[pixel_index] = fg_hi
                        buf[pixel_index + 1] = fg_lo

        # Percorre cada linha da frase
        for row in range(height):

            col = 0

            while col < width:

                indice = row * width + col

                # Ignora os pixels transparentes
                if mascara[indice] == 0:
                    col += 1
                    continue

                # Identifica o início de um trecho com letras
                inicio = col

                while col < width:

                    indice = row * width + col

                    if mascara[indice] == 0:
                        break

                    col += 1

                fim = col

                # Calcula os limites do trecho
                inicio_buf = (row * width + inicio) * 2
                fim_buf = (row * width + fim) * 2

                # Define a janela somente para os pixels das letras
                self.set_window(
                    x + inicio,
                    y + row,
                    x + fim - 1,
                    y + row
                )

                # Envia os pixels do trecho
                self.write_data(buf[inicio_buf:fim_buf])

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

        # Define a região onde o ícone será desenhado
        self.set_window(
            x, y,
            x + width - 1,
            y + height - 1
        )

        # Abre o arquivo da máscara
        with open(mask_path, "rb") as arquivo:

            pixels_restantes = width * height
            tamanho_bloco = x*y #tamanho da imagem ai fica 2304

            while pixels_restantes > 0:

                quantidade = min(
                    tamanho_bloco,
                    pixels_restantes
                )

                mascara = arquivo.read(quantidade)

                if len(mascara) != quantidade:
                    raise ValueError("Arquivo de máscara incompleto")

                # Buffer RGB565 para os pixels deste bloco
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