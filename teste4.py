from machine import I2C, Pin
from time import sleep

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=5000)
ADDR = 0x74 #0x68

cmd_read = bytes([
    0xFF, 0x01, 0x88,
    0x00, 0x00, 0x00, 0x00, 0x00,
    0x77
])

print("Scan:", [hex(x) for x in i2c.scan()])

while True:
    try:
        # envia frame completo
        i2c.writeto(ADDR, cmd_read)
        sleep(0.1)

        # lê resposta bruta
        data = i2c.readfrom(ADDR, 9)

        print(
            data[0], "||",
            data[1], "||",
            data[2], "||",
            data[3], "||",
            data[4], "||",
            data[5], "||",
            data[6], "||",
            data[7], "||",
            hex(data[8])
        )
        print("HEX:", data.hex())
        print("-" * 40)

    except Exception as e:
        print("Erro:", e)

    sleep(1.5)
