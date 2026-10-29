from machine import I2C, Pin
from time import sleep

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)

devices = i2c.scan()
print("Dispositivos encontrados:", [hex(d) for d in devices])

CMD_88 = b'\x88'


for device in devices:
    try:
        #i2c.writeto(device, CMD_88)      # pede dados
        #sleep(0.05)

        data = i2c.readfrom(device, 9)   # lê resposta

        print("ADDR", hex(device), "->", data.hex())
        print(
            hex(data[0]), hex(data[1]), hex(data[2]), hex(data[3]),
           hex( data[4]), hex(data[5]), hex(data[6]), hex(data[7]), hex(data[8])
        )
        print("-" * 40)

    except Exception as e:
        print("Erro no device", hex(device), ":", e)

    sleep(1)
##----------===========Criar classe i2call----------===========

