from machine import Pin, PWM
import time

# ========= PINOS =========
BOTAO = 15
BUZZER_ATIVO = 19
BUZZER_PASSIVO = 18

# 👉 AJUSTE A ORDEM AQUI SE NECESSÁRIO
PIN_R = 25
PIN_G = 26
PIN_B = 27

TEMPO_PARAR = 5000  # ms

# ========= HARDWARE =========
botao = Pin(BOTAO, Pin.IN, Pin.PULL_UP)
buzzer_ativo = Pin(BUZZER_ATIVO, Pin.OUT)

led_r = Pin(PIN_R, Pin.OUT)
led_g = Pin(PIN_G, Pin.OUT)
led_b = Pin(PIN_B, Pin.OUT)

# ========= ESTADO =========
parar = False

# ========= NOTAS =========
C = 262; D = 294; E = 330; F = 349
G = 392; A = 440; B = 494; C2 = 523

parabens = [
    (C,300),(C,300),(D,600),(C,600),(F,600),(E,1000),
    (C,300),(C,300),(D,600),(C,600),(G,600),(F,1000),
    (C,300),(C,300),(C2,600),(A,600),(F,600),(E,600),(D,1000),
    (B,300),(B,300),(A,600),(F,600),(G,600),(F,1200)
]

cores = [
    (1,0,0),
    (0,1,0),
    (0,0,1),
    (1,1,0),
    (0,1,1),
    (1,0,1)
]

# ========= FUNÇÕES =========
def rgb(r,g,b):
    led_r.value(r)
    led_g.value(g)
    led_b.value(b)

def apagar():
    buzzer_ativo.off()
    rgb(0,0,0)

def verificar_parada():
    global parar
    if not botao.value():
        inicio = time.ticks_ms()
        while not botao.value():
            if time.ticks_diff(time.ticks_ms(), inicio) >= TEMPO_PARAR:
                parar = True
                apagar()
                return
            time.sleep_ms(50)

def alerta():
    rgb(1,0,0)
    buzzer_ativo.on()
    time.sleep(2)
    buzzer_ativo.off()
    rgb(0,0,0)

def tocar_parabens():
    global parar
    for i, (freq, tempo) in enumerate(parabens):
        if parar:
            return

        # 🔒 NÃO verifica botão durante a nota
        pwm = PWM(Pin(BUZZER_PASSIVO))
        pwm.freq(freq)
        pwm.duty(350)

        rgb(*cores[i % len(cores)])
        time.sleep_ms(tempo)

        pwm.duty(0)
        pwm.deinit()
        rgb(0,0,0)

        # ✅ Só verifica ENTRE notas
        verificar_parada()
        time.sleep_ms(60)

def arco_iris():
    for _ in range(3):
        for cor in cores:
            rgb(*cor)
            time.sleep_ms(120)
    rgb(0,0,0)

# ========= LOOP =========
while True:
    if not botao.value():
        time.sleep_ms(300)  # debounce

        parar = False
        alerta()

        while not parar:              # 🔁 LOOP DA MÚSICA
            tocar_parabens()

        # saiu do loop só se segurar 5s
        arco_iris() 
