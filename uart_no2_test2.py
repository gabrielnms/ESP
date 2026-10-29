from machine import UART
import time

uart = UART(2, baudrate=9600, tx=17, rx=16)
print("UART escutando...")

while True:
    if uart.any():
        print("Recebido:", uart.read())
    else:
        print("Silêncio...")
    time.sleep(2)
