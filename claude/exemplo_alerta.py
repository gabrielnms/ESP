# Exemplo: frase de alerta piscando entre amarelo e vermelho, sobre um icone.
# Funciona sem fundo colorido e sem registrar nada antes (a ordem nao importa).
from machine import Pin, SPI
import time
import st7789

spi = SPI(2, baudrate=40000000, polarity=1, phase=1, sck=Pin(18), mosi=Pin(23))
tft = st7789.ST7789(spi, 240, 280, reset=Pin(4), dc=Pin(2), cs=Pin(5))
tft.init()
tft.fill(st7789.ORANGE)

# Icone e frase de alerta por cima dele
tft.draw_icon("727790MASK.mask", 90, 100, 48, 48, st7789.GREEN)   # sem fundo: usa a cor do fill

alerta = True
cores = (st7789.YELLOW, st7789.RED)
i = 0
while alerta:
    # Cada chamada troca a frase INTEIRA de cor, em uma unica janela SPI.
    tft.text("TEMP ALTA!", 80, 160, cores[i], 2, 2)
    i ^= 1
    time.sleep_ms(400)

tft.text_off("TEMP ALTA!", 80, 160, 2, 2)   # apaga a frase e mostra o fundo de volta
