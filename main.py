from machine import Pin, I2C
from time import sleep
from pcf8574_lcd import LCD

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)

lcd = LCD(i2c, 0x27,16,2)

lcd.clear()
lcd.move_to(3, 0)
lcd.putstr("Linha 1 OK")

lcd.move_to(2, 1)
lcd.putstr("Linha 2 OK")


while True:
    sleep(1)