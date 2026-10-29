from machine import I2C, Pin
from time import sleep

# =========================
# ENDEREÇOS OFICIAIS DFROBOT
# =========================
DFROBOT_GAS_ADDRS = [
    0x60, 0x61, 0x62, 0x63,
    0x64, 0x65, 0x66, 0x67,
    0x68, 0x69, 0x6A, 0x6B,
    0x6C, 0x6D, 0x6E, 0x6F,
    0x70, 0x71, 0x72, 0x73,
    0x74, 0x75, 0x76, 0x77,
    0x78, 0x79, 0x7A, 0x7B,
    0x7C, 0x7D, 0x7E
]

# =========================
# COMANDOS (dados retirados do DFRobotWiki)
# =========================
class CMD:
    cmd_78wa = bytes([0xFF, 0x01, 0x78, 0x03, 0, 0, 0, 0, 0x84])  # ativo
    cmd_78wp = bytes([0xFF, 0x01, 0x78, 0x04, 0, 0, 0, 0, 0x83])  # passivo
    cmd_86w  = bytes([0xFF, 0x01, 0x86, 0, 0, 0, 0, 0, 0x79])
    cmd_87w  = bytes([0xFF, 0x01, 0x87, 0, 0, 0, 0, 0, 0x78])
    cmd_88w  = bytes([0xFF, 0x01, 0x88, 0, 0, 0, 0, 0, 0x77])  # leitura gás + temp

# =========================
# CLASSE SENSOR
# =========================
class DFRobotGasI2C:
    def __init__(self, i2c):
        self.i2c = i2c
        self.devices = []

    def write(self,addr, cmd):
        self.i2c.writeto(addr, cmd)

    def read(self,addr, n):
        return self.i2c.readfrom(addr, n)

    def read_cmd_88(self,addr):
        self.write(addr,CMD.cmd_86w)
        sleep(1)
        return self.read(addr,9)
    def scan_devices(self):
        found = self.i2c.scan()
        self.devices = [addr for addr in found if addr in DFROBOT_GAS_ADDRS]
        return self.devices
    
    def set_active_mode(self):
        for addr in self.devices:
            self.write(addr, CMD.cmd_78wa)
            sleep(1)

    def set_passive_mode(self):
        for addr in self.devices:
            self.write(addr, CMD.cmd_78wp)
            sleep(1.5)
       

# =========================
# FUNÇÃO PRINCIPAL
# =========================
    def read_all_dfrobot_gas(self):
        sensores = []

        for addr in self.devices:
            try:
                frame = self.read_cmd_88(addr)

                sensores.append({
                    "addr": addr,
                    "addr_hex": hex(addr),
                    "frame": frame,
                    "bytes": list(frame),
                    "hex": [f"0x{b:02X}" for b in frame]
                })

            except Exception as e:
                sensores.append({
                    "addr": addr,
                    "addr_hex": hex(addr),
                    "error": str(e)
                })

        return sensores

    def read_all_dfrobot_gas_act(self):
        sensores = []

        for addr in self.devices:
            try:
                frame = self.read(addr)

                sensores.append({
                    "addr": addr,
                    "addr_hex": hex(addr),
                    "frame": frame,
                    "bytes": list(frame),
                    "hex": [f"0x{b:02X}" for b in frame]
                })

            except Exception as e:
                sensores.append({
                    "addr": addr,
                    "addr_hex": hex(addr),
                    "error": str(e)
                })

        return sensores


