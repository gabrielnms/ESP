from machine import UART, Pin
import time

uart = UART(
    2,
    baudrate=9600,
    tx=Pin(17),
    rx=Pin(16),
    timeout=1000
)
cmd_active = bytes([0xFF, 0x01, 0x78, 0x03, 0x00, 0x00, 0x00, 0x00, 0x84])
uart.write(cmd_active)
time.sleep(0.2)
data = uart.read(9)
print("UART iniciado...",data)

while True:
    if uart.any() >= 9:

        print("Frame:", data)
        # Validação mínima correta
        if data and data[0] == 0xFF and len(data) == 9:
            faixa = data[3]          # escala máxima (%)
            casas = data[5]          # casas decimais
            valor_bruto = data[7]    # leitura
            o2 = valor_bruto / (10 ** casas)

            print("Frame OK:", data)
            print("Faixa:", faixa, "%")
            print("O2:", o2, "%")
            print("-" * 30)

        else:
            print("Frame inválido:", data)

    else:
        print("Sem dados...")

    time.sleep(1)
