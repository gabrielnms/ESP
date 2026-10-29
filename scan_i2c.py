from machine import Pin, I2C

i2c = I2C(0, scl=Pin(22), sda=Pin(21))

while True:
    devices = i2c.scan()

    print("Dispositivos I2C encontrados:", devices)