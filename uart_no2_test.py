
from machine import UART
import time

uart = UART(
    2,                  # UART2
    baudrate=9600,      # padrão DFROBOT
    tx=17,
    rx=16,
    timeout=1000
)

print("UART2 iniciado. Aguardando dados do sensor...")

while True:
    if uart.any():
        data = uart.read()
        print("Recebido:", data)
        print("data 7:", data[7])
        print("data1:", hex(data[1]))
    else:
        print("Sem dados ainda...")

    time.sleep(1)
