from lcd_api import LcdApi
from machine import I2C
import time

class I2cLcd(LcdApi):
    def __init__(self, i2c, i2c_addr, num_lines, num_columns):
        self.i2c = i2c
        self.i2c_addr = i2c_addr
        self.backlight = 0x08
        self.EN = 0x04
        self.RS = 0x01

        super().__init__(num_lines, num_columns)

        self.hal_write_command(self.LCD_FUNCTION_RESET)
        time.sleep_ms(5)
        self.hal_write_command(self.LCD_FUNCTION_RESET)
        time.sleep_ms(5)
        self.hal_write_command(self.LCD_FUNCTION_RESET)
        time.sleep_ms(5)

        self.hal_write_command(self.LCD_FUNCTION | self.LCD_FUNCTION_2LINES)
        self.hal_write_command(self.LCD_ON_CTRL | self.LCD_ON_DISPLAY)
        self.clear()

    def hal_write_command(self, cmd):
        self._write_byte(cmd, 0)

    def hal_write_data(self, data):
        self._write_byte(data, self.RS)

    def _write_byte(self, data, mode):
        high = data & 0xF0
        low = (data << 4) & 0xF0
        self._write(high | mode)
        self._write(low | mode)

    def _write(self, data):
        self.i2c.writeto(self.i2c_addr, bytes([data | self.backlight]))
        self._pulse_enable(data)

    def _pulse_enable(self, data):
        self.i2c.writeto(self.i2c_addr, bytes([data | self.backlight | self.EN]))
        time.sleep_us(1)
        self.i2c.writeto(self.i2c_addr, bytes([data | self.backlight]))
        time.sleep_us(50)
