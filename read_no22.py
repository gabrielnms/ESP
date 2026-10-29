from machine import I2C, Pin
import time

# ==============================
# CONFIGURAÇÃO DO I2C (ESP32)
# ==============================
# Esses pinos são padrão em muitos ESP32:
# SDA = GPIO 21
# SCL = GPIO 22
# Frequência de 100 kHz é segura para sensores I2C
i2c = I2C(
    0,
    scl=Pin(22),
    sda=Pin(21),
    freq=100000
)

# ==============================
# ENDEREÇO DO SENSOR
# ==============================
# Com o SW1 em ON, o endereço mudou para 0x76
ADDR = 0x66

print("Scan I2C:", i2c.scan())
print("Iniciando leitura do sensor NO2...")

# ==============================
# LOOP PRINCIPAL
# ==============================
while True:
    try:
        # --------------------------------------------------
        # IMPORTANTE:
        # Esse sensor (SEN0471 / Gravity) NÃO usa comando
        # de leitura via I2C.
        #
        # Ele fica atualizando os dados internamente
        # e basta LER os bytes diretamente.
        #
        # Por isso:
        # ❌ NÃO usamos i2c.writeto()
        # ✔️ Apenas i2c.readfrom()
        # --------------------------------------------------

        data = i2c.readfrom(ADDR, 9)

        # Estrutura típica retornada pelo sensor:
        # byte 0 -> status
        # byte 1 -> dado alto
        # byte 2 -> dado baixo
        # byte 3 -> reservado / checksum (dependendo da versão)
        status = data[0]
        raw_value = (data[1] << 8) | data[2]

        # --------------------------------------------------
        # INTERPRETAÇÃO DO STATUS
        # --------------------------------------------------
        # 0  -> sensor aquecendo / inicializando
        # >0 -> sensor operacional
        if status == 0:
            print("Sensor aquecendo... aguarde")
        else:
            print("Sensor PRONTO")
            print("Valor bruto NO2:", raw_value)

    except Exception as e:
        print("Erro de comunicação:", e)

    time.sleep(2)