from machine import Pin, SPI, I2C
import st7789
import time
import dht
from ds3231 import DS3231

# ----------------------------------------------------------------------
# TFT DE TESTE - BASEADO NO PROGRAMA ORIGINAL ENVIADO PELO USUARIO
# Mantem pinos, sensores, RTC, dimensoes, icones, posicoes, frases,
# fontes, cores, duas fases e pausas de 0,5 s.
# Acrescenta somente medicao de tempo por etapa e por ciclo.
# ----------------------------------------------------------------------

# I2C: RTC DS3231
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
rtc = DS3231(i2c)

# Sensor DHT11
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

# Inicializacao e tempos fixos, medidos fora do ciclo.
t0 = time.ticks_us()
tft.init()
init_us = time.ticks_diff(time.ticks_us(), t0)

t0 = time.ticks_us()
tft.fill(st7789.ORANGE)
fill_us = time.ticks_diff(time.ticks_us(), t0)

# Icone fixo: desenhado uma vez.
# None usa automaticamente o fundo estabelecido por fill().
t0 = time.ticks_us()
tft.draw_icon(
    "chat 2thermometer.mask",
    150, 100,
    48, 48,
    st7789.BLUE,
    None
)
icone_fixo_us = time.ticks_diff(time.ticks_us(), t0)

print("TFT ORIGINAL - MEDICAO POR ETAPA")
print("INIT={} ms | FILL={} ms | ICONE_FIXO={} ms".format(
    init_us // 1000, fill_us // 1000, icone_fixo_us // 1000
))
print("O fundo e preenchido uma unica vez; nao pisca por comando do programa.")

ciclo = 0

while True:
    ciclo += 1
    ciclo_inicio = time.ticks_us()

    # Atualiza o DHT11 a cada 2 segundos.
    dht_us = 0
    if time.ticks_diff(time.ticks_ms(), ultimo_dht) >= 2000:
        t0 = time.ticks_us()
        sensor.measure()
        temperatura = "{:.1f}".format(sensor.temperature())
        umidade = "{:.1f}".format(sensor.humidity())
        ultimo_dht = time.ticks_ms()
        dht_us = time.ticks_diff(time.ticks_us(), t0)

    # Primeira fase do icone.
    t0 = time.ticks_us()
    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.GREEN,
        None
    )
    icone1_us = time.ticks_diff(time.ticks_us(), t0)

    # RTC e formatacao de hora/data.
    t0 = time.ticks_us()
    a, m, d, dow, h, mi, s = rtc.datetime()
    hora = "{:02d}:{:02d}:{:02d}".format(h, mi, s)
    data = "{:02d}/{:02d}/{}".format(d, m, a)
    rtc_us = time.ticks_diff(time.ticks_us(), t0)

    # PRIMEIRA FASE: todas as frases originais, com as cores originais.
    t0 = time.ticks_us()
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
    texto1_us = time.ticks_diff(time.ticks_us(), t0)

    # Mantem a pausa original entre as duas fases.
    time.sleep(0.5)

    # Segunda fase: o mesmo icone muda de verde para preto.
    t0 = time.ticks_us()
    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.BLACK,
        None
    )
    icone2_us = time.ticks_diff(time.ticks_us(), t0)

    # TEMP e UMID nao sao chamados nesta fase; permanecem no display.
    t0 = time.ticks_us()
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
    texto2_us = time.ticks_diff(time.ticks_us(), t0)

    # Mantem a pausa original antes de iniciar o proximo ciclo.
    time.sleep(0.5)

    ciclo_us = time.ticks_diff(time.ticks_us(), ciclo_inicio)
    processamento_us = dht_us + rtc_us + icone1_us + texto1_us + icone2_us + texto2_us
    esperas_us = 1000000
    outros_us = ciclo_us - processamento_us - esperas_us

    print(
        "CICLO={} | DHT={} | RTC={} | ICON1={} | TEXTO1={} | "
        "ICON2={} | TEXTO2={} | PROCESSAMENTO={} | TOTAL={} ms".format(
            ciclo,
            dht_us // 1000,
            rtc_us // 1000,
            icone1_us // 1000,
            texto1_us // 1000,
            icone2_us // 1000,
            texto2_us // 1000,
            processamento_us // 1000,
            ciclo_us // 1000
        )
    )
