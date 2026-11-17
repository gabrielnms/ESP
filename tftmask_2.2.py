from machine import Pin, SPI, I2C
import st7789
import time
import dht
from ds3231 import DS3231

# RTC DS3231 - I2C0
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
rtc = DS3231(i2c)

# DHT11 - GPIO 15
sensor = dht.DHT11(Pin(15))
temperatura = "--.-"
umidade = "--.-"
ultimo_dht = time.ticks_ms() - 2000

# SPI2 - ST7789 240 x 280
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
tft.fill(st7789.ORANGE)

# Icone fixo: desenhado somente uma vez.
tft.draw_icon(
    "chat 2thermometer.mask",
    150, 100,
    48, 48,
    st7789.BLUE,
    st7789.ORANGE
)

while True:
    ciclo_inicio = time.ticks_ms()

    # Mantem a logica original de leitura do DHT11.
    if time.ticks_diff(time.ticks_ms(), ultimo_dht) >= 2000:
        sensor.measure()
        temperatura = "{:.1f}".format(sensor.temperature())
        umidade = "{:.1f}".format(sensor.humidity())
        ultimo_dht = time.ticks_ms()

    # Primeira fase: icone verde.
    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.GREEN,
        st7789.ORANGE
    )

    a, m, d, dow, h, mi, s = rtc.datetime()
    hora = "{:02d}:{:02d}:{:02d}".format(h, mi, s)
    data = "{:02d}/{:02d}/{}".format(d, m, a)

    with tft.text_frame():
        tft.text(hora, 50, 5, st7789.GREEN, 2)
        tft.text(data, 170, 5, st7789.RED, 2)

        tft.text("TEMP: " + temperatura, 5, 30, st7789.YELLOW)
        tft.text("UMID: " + umidade, 5, 45, st7789.YELLOW)

        tft.text("DISPLAY", 100, 30, st7789.ORANGE)
        tft.text("MICRO", 185, 30, st7789.BLUE)

        tft.text("SENSOR", 150, 60, st7789.RED)
        tft.text("TESTE 2", 5, 80, st7789.ORANGE)
        tft.text("12345", 170, 80, st7789.YELLOW)

        tft.text("TEMPERATURA", 80, 120, st7789.BLUE, font=2)
        tft.text("PRESSAO", 90, 120, st7789.GREEN)

        tft.text("HYDROGEN", 5, 140, st7789.RED)
        tft.text("ENERGIA", 90, 140, st7789.ORANGE)

        tft.text("TESTE 3", 5, 160, st7789.YELLOW)
        tft.text("ABC 123", 155, 160, st7789.BLUE)

        tft.text("GOOD DAY", 5, 190, st7789.GREEN)
        tft.text("MOTOR", 165, 190, st7789.RED)

        tft.text("Arial Rounded", 5, 210, st7789.ORANGE, font=3)
        tft.text("ESP32 OK", 145, 210, st7789.YELLOW)

        tft.text("Fonte 5x7", 5, 235, st7789.BLUE, font=2)
        tft.text("123456", 165, 235, st7789.GREEN)

        tft.text("Arial Regular!", 5, 260, st7789.RED, font=1)
        tft.text("WORLD!", 170, 260, st7789.ORANGE)

    time.sleep(0.5)

    # Segunda fase: o mesmo icone muda para preto.
    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.BLACK,
        st7789.ORANGE
    )

    # TEMP e UMID nao sao chamados nesta fase; permanecem no display.
    with tft.text_frame():
        tft.text(hora, 50, 5, st7789.BLACK, 2)
        tft.text(data, 170, 5, st7789.GREEN, 2)

        tft.text("DISPLAY", 100, 30, st7789.BLUE)
        tft.text("MICRO", 185, 30, st7789.YELLOW)

        tft.text("SENSOR", 150, 60, st7789.GREEN)
        tft.text("TESTE 2", 5, 80, st7789.BLUE)
        tft.text("12345", 170, 80, st7789.RED)

        tft.text("TEMPERATURA", 80, 120, st7789.GREEN, font=2)
        tft.text("PRESSAO", 90, 120, st7789.WHITE)

        tft.text("HYDROGEN", 5, 140, st7789.ORANGE)
        tft.text("ENERGIA", 90, 140, st7789.BLUE)

        tft.text("TESTE 3", 5, 160, st7789.RED)
        tft.text("ABC 123", 155, 160, st7789.GREEN)

        tft.text("GOOD DAY", 5, 190, st7789.YELLOW)
        tft.text("MOTOR", 165, 190, st7789.BLUE)

        tft.text("Arial Rounded", 5, 210, st7789.YELLOW, font=3)
        tft.text("ESP32 OK", 145, 210, st7789.ORANGE)

        tft.text("Fonte 5x7", 5, 235, st7789.BLACK, font=2)
        tft.text("123456", 165, 235, st7789.YELLOW)

        tft.text("Arial Regular!", 5, 260, st7789.BLUE, font=1)
        tft.text("WORLD!", 170, 260, st7789.RED)

    time.sleep(0.5)

    # Mede o ciclo completo, incluindo os dois intervalos de 0,5 s.
    ciclo_ms = time.ticks_diff(time.ticks_ms(), ciclo_inicio)
    print("CICLO={} ms".format(ciclo_ms))
