from machine import Pin, SPI
import st7789
import time

spi = SPI(
    2,
    baudrate=40000000,
    polarity=1,
    phase=1,
    sck=Pin(18),
    mosi=Pin(23)
)

tft = st7789.ST7789(
    spi,
    240,
    280,
    reset=Pin(4),
    dc=Pin(2),
    cs=Pin(5)
)

tft.init()
tft.fill(st7789.BLACK)




tft.draw_icon("727790MASK.mask",150,100,48,48,st7789.YELLOW,st7789.BLACK)
tft.draw_text_buffer("TESTE",155, 120,st7789.YELLOW)
while True:

    tft.draw_icon(
        "chat 2thermometer.mask",
        90, 100,
        48, 48,
        st7789.YELLOW,
        st7789.BLACK
    )

    time.sleep(0.5)

    tft.draw_icon(
        "chat 2thermometer.mask",
        90, 100,
        48, 48,
        st7789.RED,
        st7789.BLACK
    )

    time.sleep(0.5)