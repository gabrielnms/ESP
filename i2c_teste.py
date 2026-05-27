from machine import I2C, Pin
from time import sleep

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)
ADDR = 0x66
print(i2c.scan())
while True:
    try:
        data = i2c.readfrom(ADDR, 8)
        print("RAW:", data, " | HEX:", data.hex())
    except Exception as e:
        print("Erro:", e)

    sleep(1)