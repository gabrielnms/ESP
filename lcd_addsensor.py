from machine import Pin, I2C
from time import sleep
from pcf8574_lcd import LCD

# I2C
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)

# LCD
lcd = LCD(i2c, 0x27, 16, 2)

# Sensor
SENSOR_ADDR = 0x66

lcd.clear()
lcd.putstr("Inicializando")
sleep(1)

while True:
    try:
        # leitura simples (ajuste bytes depois)
        data = i2c.readfrom(SENSOR_ADDR, 2)

        # conversão exemplo
        valor = data[0] << 8 | data[1]

        lcd.clear()
        lcd.move_to(0, 0)
        lcd.putstr("Sensor:")

        lcd.move_to(0, 1)
        lcd.putstr(str(valor))

    except Exception as e:
        lcd.clear()
        lcd.putstr("Erro sensor")

    sleep(1)
