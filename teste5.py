from machine import I2C, Pin
from time import sleep
from DFRobotGasI2C import DFRobotGasI2C

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=300000)
gas=DFRobotGasI2C(i2c)
devices = gas.scan_devices()
print("sensores encontrador:",devices)

gas.set_passive_mode()

sleep(5)
# Comando para calibrar o sensor de O2 (0x74) para 20.9%
# Protocolo: [Header, ID, CMD, DataH, DataL, ..., Checksum]

#cmd_calib = bytearray([0xFF, 0x01, 0x86, 0x00, 0x00, 0x00, 0x00, 0x00, 0x79])
#i2c.writeto(0x74, cmd_calib)

#print("Aguardando 10s")
#sleep(15) 

#leitura = i2c.readfrom(0x74, 9)
#print(list(leitura))

# Comando para calibrar o sensor de O2 (0x74) para 20.9%
# Protocolo: [Header, ID, CMD, DataH, DataL, ..., Checksum]



while True:
    # Solicita leitura (CMD 0x88)
    dados = gas.read_all_dfrobot_gas()
    print("--"*40)

    for sensor in dados:
        print(sensor["addr_hex"]," || ", sensor["bytes"]," || ",sensor["hex"])
    sleep(1)

