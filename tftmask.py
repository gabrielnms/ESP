from machine import Pin, SPI
import st7789
import time
#teste para leitura do sensor feita com minha propria logica
import dht

sensor = dht.DHT11(Pin(4))  # GPIO 4 = pino S do módulo
sensor.measure()
temperatura = sensor.temperature()  # °C
umidade = sensor.humidity()         # %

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

#aqui eu vou tentar a leitura
temperatura=str(temperatura)
umidade=str(umidade)

tft.draw_text_buffer(temperatura,30, 30,st7789.YELLOW)
tft.draw_text_buffer(umidade,30, 70,st7789.YELLOW)
#aqui termino o que implementei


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