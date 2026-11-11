class DS3231:
    ADDR = 0x68

    def __init__(self, i2c):
        self.i2c = i2c

    @staticmethod
    def _bcd2dec(b):
        return (b >> 4) * 10 + (b & 0x0F)

    @staticmethod
    def _dec2bcd(d):
        return ((d // 10) << 4) | (d % 10)

    def datetime(self, dt=None):
        """Sem argumento: lê. Com tupla (ano, mes, dia, dow, hora, min, seg): ajusta."""
        if dt is None:
            d = self.i2c.readfrom_mem(self.ADDR, 0x00, 7)
            seg = self._bcd2dec(d[0] & 0x7F)
            mnt = self._bcd2dec(d[1])
            hor = self._bcd2dec(d[2] & 0x3F)
            dow = d[3]                       # 1-7
            dia = self._bcd2dec(d[4])
            mes = self._bcd2dec(d[5] & 0x1F)
            ano = 2000 + self._bcd2dec(d[6])
            return (ano, mes, dia, dow, hor, mnt, seg)
        ano, mes, dia, dow, hor, mnt, seg = dt
        buf = bytes([
            self._dec2bcd(seg), self._dec2bcd(mnt), self._dec2bcd(hor),
            self._dec2bcd(dow), self._dec2bcd(dia), self._dec2bcd(mes),
            self._dec2bcd(ano - 2000),
        ])
        self.i2c.writeto_mem(self.ADDR, 0x00, buf)

    def temperature(self):
        d = self.i2c.readfrom_mem(self.ADDR, 0x11, 2)
        t = d[0] + (d[1] >> 6) * 0.25
        return t - 256 if d[0] & 0x80 else t

'''
Dimensions: 38mm (L) * 22mm (W) * 14mm (H)

Weight: 8g

Operating Voltage: 3.3–5.5V

Clock Chip: High-precision clock chip DS3231

Clock Accuracy: 2ppm within the range of 0-40°C,annual error approximately 1 minute

Two calendar alarms

Programmable square-wave output

Real-time clock generates seconds,minutes,hours,day of the week,date,month,and year timekeeping,with leap year compensation valid until 2100

Built-in temperature sensor with an accuracy of ±3°C

Storage Chip: AT24C32 (32K storage capacity)

IIC bus interface,maximum transmission speed 400KHz (when operating voltage is 5V)

Can be cascaded with other IIC devices,24C32 address can be modified by shorting A0/A1/A2,default address is 0x57

Uses CR2032 battery to ensure the clock continues to run normally after a power outage
'''