from machine import I2C, Pin
import time

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)

ADDR = 0x66  # o que você encontrou no scan

def checksum(buf):
    s = sum(buf[1:8])
    return ((~s) & 0xFF) + 1

cmd = [0xFF, 0x01, 0x78, 0x03, 0, 0, 0, 0, 0x84]
i2c.writeto_mem(ADDR, 0x00, bytes(cmd))
cmd[8] = checksum(cmd)
print(cmd)
while True:
    # envia comando
    #i2c.writeto_mem(ADDR, 0x00, bytes(cmd))
    #time.sleep(0.1)

    # lê resposta
    resp = i2c.readfrom_mem(ADDR, 0xFF, 8)
    print(resp)

    cono2= (resp[3])#*256+resp[3])*10**(-resp[5])
    print("Frame OK:", cono2)

    time.sleep(1)