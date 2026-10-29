from machine import Pin, I2C
from time import sleep
import lcd_api
import i2c_lcd

# Configuração do barramento I2C
i2c = I2C(
    0,
    scl=Pin(22),   # GPIO22 -> SCL
    sda=Pin(21),   # GPIO21 -> SDA
    freq=400000
)

# Endereço I2C mais comum do LCD 1602
I2C_ADDR = 0x27

# Cria o objeto do LCD (16 colunas, 2 linhas)
lcd = i2c_lcd.I2cLcd(i2c, I2C_ADDR, 2, 16)

# Limpa o display
lcd.clear()

# Escreve no display
lcd.putstr("Hello, World!")
lcd.move_to(0, 1)
lcd.putstr("ESP32 + LCD")

while True:
    sleep(1)
