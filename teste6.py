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

tft.fill(st7789.BLACK)

# Corpo da casa
tft.fill_rect(70, 120, 100, 80, st7789.BLUE)

# Porta
tft.fill_rect(108, 155, 25, 45, st7789.ORANGE)

# Janelas
tft.fill_rect(80, 135, 18, 18, st7789.YELLOW)
tft.fill_rect(142, 135, 18, 18, st7789.YELLOW)


tft.fill_rect(118,0,4,280,st7789.BLUE)
tft.fill_rect(0,138,240,4,st7789.BLUE)
tft.text("A", 40 ,40, st7789.ORANGE)
tft.text("Hello World!", 80, 180, st7789.RED)

tft.draw_rgb565(
    "chat 2thermometer.rgb",
    90, 100,
    48, 48
)

#aqui faz o nome piscar
# while True:
#     #tft.fill_rect(30, 30, 10, 10, st7789.RED)
#     tft.text("Hello World!", 80, 180, st7789.RED)
#     time.sleep(1)
#     #tft.fill_rect(30, 30, 10, 10, st7789.WHITE)
#     #tft.text("Hello World!", 80, 180, st7789.WHITE)
#     tft.fill_rect(80, 180, 80, 10, st7789.WHITE)
#     time.sleep(1)
