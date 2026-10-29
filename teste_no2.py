from machine import I2C, Pin
import time

# Ajuste se necessário
i2c = I2C(
    0,
    scl=Pin(22),
    sda=Pin(21),
    freq=100000
)

ADDR = 0x67

print("Dispositivos I2C encontrados:", i2c.scan())

while True:
    try:
        # Leitura simples de 4 bytes (teste)
        data = i2c.readfrom(ADDR, 4)
        print("Dados crus:", data)
    except Exception as e:
        print("Erro:", e)

    time.sleep(2)