from machine import Pin, SPI
import st7789
import time
#teste para usar o display colorido
spi = SPI(2, baudrate=40000000, polarity=1, phase=1,
          sck=Pin(18), mosi=Pin(23))

tft = st7789.ST7789(
    spi,
    240,
    280,
    reset=Pin(4, Pin.OUT),
    dc=Pin(2, Pin.OUT),
    cs=Pin(5, Pin.OUT)
)

tft.init()

tft.fill(st7789.WHITE)

tft.fill_rect(10, 50, 100, 50, st7789.YELLOW)
tft.fill_rect(140, 50, 100, 50, st7789.ORANGE)


tft.fill_rect(118,0,4,280,st7789.BLUE)
tft.fill_rect(0,138,240,4,st7789.BLUE)
tft.text("OK", 100, 140, st7789.BLACK)
tft.text("CCC", 80, 180, st7789.RED)