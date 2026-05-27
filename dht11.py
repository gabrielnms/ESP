import dht
from machine import Pin
import time

# O pino deve ser definido dentro de dht.DHT11
sensor = dht.DHT11(Pin(4)) 

while True:
    try:
        time.sleep(2)      # O DHT11 é lento, precisa de pausa
        sensor.measure()   # ESSA é a função que lê os dados
        
        t = sensor.temperature()
        h = sensor.humidity()
        
        print(f"Temp: {t}ºC | Umidade: {h}%")
    except OSError as e:
        print("Erro: Sensor não responde. Verifique se o pino S está no GPIO 4.")
