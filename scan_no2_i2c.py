from machine import I2C, Pin
import time

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)

while True:
    devices = i2c.scan()
    if devices:
        print("Dispositivos I2C encontrados:")
        for d in devices:
            print(hex(d))
    else:
        print("Nenhum dispositivo encontrado")

    time.sleep(2)

    #plataforma fica repetindo os valores