from machine import I2C, Pin
from ds3231 import DS3231

i2c = I2C(0, scl=Pin(22), sda=Pin(21))
rtc = DS3231(i2c)

# (ano, mes, dia, dia_da_semana 1-7, hora, minuto, segundo)
rtc.datetime((2026, 11, 10, 2, 23, 34, 40))