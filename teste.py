from machine import UART, Pin
import time

# Configuração UART está correta (Pinos 16/17 no ESP32)
uart = UART(2, baudrate=9600, tx=17, rx=16, timeout=1000)

# Limpa qualquer lixo do buffer antes de começar
if uart.any():
    uart.read()

print("Aguardando ...")
time.sleep(2)

uart.write(bytes([0xFF, 0x01, 0x86, 0x00, 0x00, 0x00, 0x00, 0x00, 0x79]))
print("Cmd cab")

while True:
    # O ZE03 no modo ativo envia dados a cada 1 segundo automaticamente
    if uart.any() >= 9:
        data = uart.read(9) # LER DENTRO DO LOOP
        
        # Verificação do Start Byte (0xFF) e Checksum
        if data and data[0] == 0xFF:
            # Fórmula Winsen UART: Concentração = (High * 256 + Low)
            # Para o O2 especificamente, o manual indica:
            concentracao = (data[4] * 256) + data[5] 
            
            # Se for O2, a unidade é %vol. Verifique o Byte 8 (Checksum)
            checksum_calc = ((~sum(data[1:8])) & 0xFF) + 1
            
            print("Frame:", list(data))
            print("gas",concentracao)
            
            if checksum_calc == data[8]:
                print("Checksum OK!")
            else:
                print(f"Checksum Erro! Calculado: {checksum_calc}, Recebido: {data[8]}")
        else:
            print("Frame desalinhado:", list(data) if data else "None")
    else:
        print("Aguardando frame...")
        
    time.sleep(1.1) # Ciclo de 1s do sensor
