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
    "O": [0x3E, 0x51, 0x49, 0x45, 0x3E],
    "K": [0x7F, 0x08, 0x14, 0x22, 0x41],
    "A": [0x7E, 0x11, 0x11, 0x11, 0x7E],
    "B": [0x7F, 0x49, 0x49, 0x49, 0x36],
    "C": [0x3E, 0x41, 0x41, 0x41, 0x22],
    "0": [0x3E, 0x45, 0x49, 0x51, 0x3E],
    "1": [0x00, 0x21, 0x7F, 0x01, 0x00],
    "2": [0x23, 0x45, 0x49, 0x51, 0x21],
    "3": [0x42, 0x41, 0x51, 0x69, 0x46],
    " ": [0x00, 0x00, 0x00, 0x00, 0x00]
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
            self.draw_char(x + i*6, y, char, color)
    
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

