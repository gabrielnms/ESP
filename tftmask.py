from machine import Pin, SPI
import st7789
import time
#teste para leitura do sensor feita com minha propria logica
# import dht

# sensor = dht.DHT11(Pin(15))  # GPIO 4 = pino S do módulo
# sensor.measure()
# temperatura = sensor.temperature()  # °C
# umidade = sensor.humidity()         # %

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
# Registra a região antes de desenhar o fundo
tft.register_text_region("TESTE", 155, 120)
####
tft.fill(st7789.ORANGE)

#aqui eu vou tentar a leitura
# temperatura=str(temperatura)
# umidade=str(umidade)

# tft.draw_text_buffer(temperatura,30, 30,st7789.YELLOW)
# tft.draw_text_buffer(umidade,30, 70,st7789.YELLOW)
#aqui termino o que implementei


tft.draw_icon("chat 2thermometer.mask",150,100,48,48,st7789.BLUE,st7789.ORANGE)
#tft.draw_text_buffer("TESTE",155, 120,st7789.YELLOW)
while True:

    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.GREEN,
        st7789.ORANGE
    )
 # Região superior
    tft.text("HELLO", 5, 5, st7789.BLUE)
    tft.text("WORLD!", 85, 5, st7789.GREEN)
    tft.text("ESP32", 170, 5, st7789.RED)

    tft.text("TESTE 1", 5, 30, st7789.YELLOW)
    tft.text("DISPLAY", 100, 30, st7789.ORANGE)
    tft.text("MICRO", 185, 30, st7789.BLUE)

    # Região superior/intermediária
    tft.text("HELLO WORLD", 5, 60, st7789.GREEN)
    tft.text("SENSOR", 150, 60, st7789.RED)

    tft.text("TESTE 2", 5, 80, st7789.ORANGE)
    tft.text("12345", 170, 80, st7789.YELLOW)

    # Região central
    tft.text("TEMPERATURA", 80, 120, st7789.BLUE)
    tft.text("PRESSAO", 90, 120, st7789.GREEN)

    tft.text("HYDROGEN", 5, 140, st7789.RED)
    tft.text("ENERGIA", 90, 140, st7789.ORANGE)

    tft.text("TESTE 3", 5, 160, st7789.YELLOW)
    tft.text("ABC 123", 155, 160, st7789.BLUE)

    # Região inferior
    tft.text("GOOD DAY", 5, 190, st7789.GREEN)
    tft.text("MOTOR", 165, 190, st7789.RED)

    tft.text("DISPLAY OK", 5, 210, st7789.ORANGE)
    tft.text("ESP32 OK", 145, 210, st7789.YELLOW)

    tft.text("FINAL TEST", 5, 235, st7789.BLUE)
    tft.text("123456", 165, 235, st7789.GREEN)

    tft.text("HELLO!", 5, 260, st7789.RED)
    tft.text("WORLD!", 170, 260, st7789.ORANGE)
    time.sleep(0.5)


    tft.draw_icon(
        "727790MASK.mask",
        90, 100,
        48, 48,
        st7789.BLACK,
        st7789.ORANGE
    )
 # Região superior
    tft.text("HELLO", 5, 5, st7789.YELLOW)
    tft.text("WORLD!", 85, 5, st7789.ORANGE)
    tft.text("ESP32", 170, 5, st7789.GREEN)

    tft.text("TESTE 1", 5, 30, st7789.RED)
    tft.text("DISPLAY", 100, 30, st7789.BLUE)
    tft.text("MICRO", 185, 30, st7789.YELLOW)

    # Região superior/intermediária
    tft.text("HELLO WORLD", 5, 60, st7789.ORANGE)
    tft.text("SENSOR", 150, 60, st7789.GREEN)

    tft.text("TESTE 2", 5, 80, st7789.BLUE)
    tft.text("12345", 170, 80, st7789.RED)

    # Região central
    tft.text("TEMPERATURA", 80, 120, st7789.GREEN)
    tft.text("PRESSAO", 90, 120, st7789.WHITE)

    tft.text("HYDROGEN", 5, 140, st7789.ORANGE)
    tft.text("ENERGIA", 90, 140, st7789.BLUE)

    tft.text("TESTE 3", 5, 160, st7789.RED)
    tft.text("ABC 123", 155, 160, st7789.GREEN)

    # Região inferior
    tft.text("GOOD DAY", 5, 190, st7789.YELLOW)
    tft.text("MOTOR", 165, 190, st7789.BLUE)

    tft.text("DISPLAY OK", 5, 210, st7789.RED)
    tft.text("ESP32 OK", 145, 210, st7789.ORANGE)

    tft.text("FINAL TEST", 5, 235, st7789.GREEN)
    tft.text("123456", 165, 235, st7789.YELLOW)

    tft.text("HELLO!", 5, 260, st7789.BLUE)
    tft.text("WORLD!", 170, 260, st7789.RED)
    time.sleep(0.5)