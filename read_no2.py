from machine import I2C, Pin
import time

# I2C do ESP32
i2c = I2C(
    0,
    scl=Pin(22),
    sda=Pin(21),
    freq=100000
)

ADDR = 0x74
CMD_READ = bytes([0x01]) # muda o bit para leitura

print("Scan I2C:", i2c.scan()) #quando se coloca o .scan ele dará o valor em decimal ja o add é hexa decimal(0x74)

while True:
    try:
        # Envia comando de leitura
        i2c.writeto(ADDR, CMD_READ) #pega o endereço do i2c e muda o bit para leitura
        time.sleep(0.1)

        # Lê 4 bytes de resposta
        data = i2c.readfrom(ADDR, 4) #le novamente a resposta so que com o bit modificado

        print("Resposta crua:", data)

        status = data[0]
        raw_value = (data[1] << 8) | data[2]

        print("Status:", status)
        print("Valor bruto:", raw_value)

    except Exception as e:
        print("Erro:", e)

    time.sleep(2)
