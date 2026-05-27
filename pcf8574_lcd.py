from time import sleep

class LCD:
    def __init__(self, i2c, addr, cols=16, rows=2):
        self.i2c = i2c
        self.addr = addr
        self.cols = cols
        self.rows = rows
        self.backlight = 0x08

        self._init_lcd()

    def _write(self, data):
        self.i2c.writeto(self.addr, bytes([data | self.backlight]))

    def _pulse(self, data):
        self._write(data | 0x04)
        sleep(0.0005)
        self._write(data & ~0x04)
        sleep(0.0001)

    def _send(self, value, mode):
        high = value & 0xF0
        low = (value << 4) & 0xF0
        self._pulse(high | mode)
        self._pulse(low | mode)

    def _command(self, cmd):
        self._send(cmd, 0)

    def _data(self, data):
        self._send(data, 1)

    def _init_lcd(self):
        sleep(0.05)
        self._command(0x33)
        self._command(0x32)
        self._command(0x28)  # 4 bits, 2 linhas
        self._command(0x0C)
        self._command(0x06)
        self._command(0x01)
        sleep(0.01)

    def clear(self):
        self._command(0x01)
        sleep(0.01)

    def move_to(self, col, row):
        addr = col + (0x40 if row else 0x00)
        self._command(0x80 | addr)

    def putstr(self, string):
        for char in string:
            self._data(ord(char))
