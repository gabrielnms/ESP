from machine import Pin, I2C
from time import sleep

i2c = I2C(0, scl=Pin(22), sda=Pin(21))

print("Escaneando I2C...")
devices = i2c.scan()

if devices:
    print("Dispositivos encontrados:")
    for d in devices:
        print(hex(d))
else:
    print("Nenhum dispositivo I2C encontrado")

while True:
    sleep(2)