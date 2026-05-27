from machine import Pin, SPI
import os
import sdcard

spi = SPI(2,
          baudrate=1000000,
          polarity=0,
          phase=0,
          sck=Pin(18),
          mosi=Pin(23),
          miso=Pin(19))

cs = Pin(13, Pin.OUT)  # ALTERADO AQUI

try:
    sd = sdcard.SDCard(spi, cs)
    os.mount(sd, "/sd")
    
    print("Cartao montado!")
    print(os.listdir("/sd"))

except Exception as e:
    print("Erro:", e)