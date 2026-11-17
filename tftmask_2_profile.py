from machine import Pin, SPI, I2C
import st7789
import time
import dht
from ds3231 import DS3231

# I2C: RTC DS3231
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
rtc = DS3231(i2c)

# Sensor DHT11
sensor = dht.DHT11(Pin(15))  # GPIO 15 = pino S do modulo
temperatura = "--.-"
umidade = "--.-"
ultimo_dht = time.ticks_ms() - 2000

# SPI: display ST7789 240x280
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

# Icone fixo: desenhado uma vez.
tft.draw_icon(
    "chat 2thermometer.mask",
    150, 100,
    48, 48,
    st7789.BLUE,
    st7789.ORANGE
)

while True:
    # Instrumentacao: mede cada etapa sem alterar os intervalos originais.
    loop_start = time.ticks_ms()
    dht_time_ms = 0
    rtc_time_ms = 0

    # Atualiza o DHT11 a cada 2 segundos.
    if time.ticks_diff(time.ticks_ms(), ultimo_dht) >= 2000:
        dht_start = time.ticks_ms()
        sensor.measure()
        temperatura = "{:.1f}".format(sensor.temperature())
        umidade = "{:.1f}".format(sensor.humidity())
        ultimo_dht = time.ticks_ms()
        dht_time_ms = time.ticks_diff(ultimo_dht, dht_start)

    # Primeira fase do icone.
    icon1_start = time.ticks_ms()
    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.GREEN,
        st7789.ORANGE
    )
    icon1_ms = time.ticks_diff(time.ticks_ms(), icon1_start)

    rtc_start = time.ticks_ms()
    a, m, d, dow, h, mi, s = rtc.datetime()
    hora = "{:02d}:{:02d}:{:02d}".format(h, mi, s)
    data = "{:02d}/{:02d}/{}".format(d, m, a)
    rtc_time_ms = time.ticks_diff(time.ticks_ms(), rtc_start)

    # As chamadas text() sao agrupadas. Os pixels so sao enviados ao display
    # quando o bloco with termina.
    tft.get_text_profile(reset=True)
    frame1_start = time.ticks_ms()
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
    frame1_ms = time.ticks_diff(time.ticks_ms(), frame1_start)
    profile1 = tft.get_text_profile(reset=True)

    time.sleep(0.5)

    # Segunda fase: o mesmo icone muda de verde para preto.
    icon2_start = time.ticks_ms()
    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.BLACK,
        st7789.ORANGE
    )
    icon2_ms = time.ticks_diff(time.ticks_ms(), icon2_start)

    # TEMP e UMID nao sao chamados nesta fase; seus ultimos estados permanecem.
    frame2_start = time.ticks_ms()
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
    frame2_ms = time.ticks_diff(time.ticks_ms(), frame2_start)
    profile2 = tft.get_text_profile(reset=True)

    time.sleep(0.5)
    loop_ms = time.ticks_diff(time.ticks_ms(), loop_start)
    processamento_ms = (
        dht_time_ms + rtc_time_ms + icon1_ms + frame1_ms +
        icon2_ms + frame2_ms
    )
    print("DHT={} RTC={} ICON1={} TEXTO1={} ICON2={} TEXTO2={} PROCESSAMENTO={} CICLO={}".format(
        dht_time_ms, rtc_time_ms, icon1_ms, frame1_ms,
        icon2_ms, frame2_ms, processamento_ms, loop_ms
    ))
    print("P1 REG={:.1f} QUEUE={:.1f} GROUP={:.1f} PREP={:.1f} BG={:.1f} GLYPH={:.1f} SPI={:.1f} COLOR={:.1f} RUNS={:.1f} GROUPS={} WRITES={} BYTES={} ROWS={}".format(
        profile1['register_us']/1000, profile1['queue_us']/1000,
        profile1['groups_us']/1000, profile1['prepare_us']/1000,
        profile1['background_us']/1000, profile1['glyph_us']/1000,
        profile1['spi_us']/1000, profile1['color_line_us']/1000,
        profile1['mask_runs_us']/1000, profile1['groups'], profile1['writes'],
        profile1['bytes'], profile1['rows']
    ))
    print("P2 REG={:.1f} QUEUE={:.1f} GROUP={:.1f} PREP={:.1f} BG={:.1f} GLYPH={:.1f} SPI={:.1f} COLOR={:.1f} RUNS={:.1f} GROUPS={} WRITES={} BYTES={} ROWS={}".format(
        profile2['register_us']/1000, profile2['queue_us']/1000,
        profile2['groups_us']/1000, profile2['prepare_us']/1000,
        profile2['background_us']/1000, profile2['glyph_us']/1000,
        profile2['spi_us']/1000, profile2['color_line_us']/1000,
        profile2['mask_runs_us']/1000, profile2['groups'], profile2['writes'],
        profile2['bytes'], profile2['rows']
    ))
