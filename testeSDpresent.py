from machine import Pin, SPI
import time

spi = SPI(2,
          baudrate=100000,
          polarity=0,
          phase=0,
          sck=Pin(18),
          mosi=Pin(23),
          miso=Pin(19))

cs = Pin(13, Pin.OUT)
cs.value(1)

# Clock inicial
for _ in range(10):
    spi.write(b'\xff')

cs.value(0)

# Envia CMD0 manual
spi.write(b'\x40\x00\x00\x00\x00\x95')

for i in range(10):
    resp = spi.read(1, 0xFF)
    print(resp)
    time.sleep(0.1)

cs.value(1)