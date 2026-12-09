"""Library for FM tuner ."""

from machine import Pin, I2C
from time import sleep_ms, ticks_ms, ticks_diff
import config


class Si4703:
    def __init__(self):
        self.regs = [0] * 16
        self.volume = 0
        self.muted = False
        self.ps = ""                     
        self.rt = ""                     
        self._reset_rds_buffers()
        self._reset()
        self.i2c = I2C(1, sda=Pin(config.PIN_FM_SDIO),
                       scl=Pin(config.PIN_FM_SCLK), freq=100_000)
        self._init_chip()

    
    def _reset(self):
        """Reset with choose of I2C."""
        Pin(config.PIN_FM_SDIO, Pin.OUT, value=0)
        rst = Pin(config.PIN_FM_RST, Pin.OUT, value=0)
        Pin(config.PIN_FM_GPIO2, Pin.IN)
        sleep_ms(10)
        rst.value(1)
        sleep_ms(10)

    def _read_regs(self):
        data = self.i2c.readfrom(config.FM_ADDR, 32)
        for i in range(16):
            self.regs[(0x0A + i) % 16] = (data[2 * i] << 8) | data[2 * i + 1]

    def _write_regs(self):
        buf = bytearray()
        for r in range(0x02, 0x08):
            buf.append(self.regs[r] >> 8)
            buf.append(self.regs[r] & 0xFF)
        self.i2c.writeto(config.FM_ADDR, buf)

    def _wait_stc(self, state=True, timeout_ms=5000):
        start = ticks_ms()
        while ticks_diff(ticks_ms(), start) < timeout_ms:
            self._read_regs()
            if bool(self.regs[0x0A] & 0x4000) == state:
                return True
            sleep_ms(10)
        return False

    def _init_chip(self):
        self._read_regs()
        self.regs[0x07] = 0x8100                 
        self._write_regs()
        sleep_ms(500)

        self._read_regs()
        self.regs[0x02] = 0x4001                
        self.regs[0x04] |= (1 << 11) | (1 << 12) 
        self.regs[0x05] = 0x1900 | 0x0010        
        self._write_regs()
        sleep_ms(110)

    # ---------------- shared API ----------------
    def tune(self, freq):
        """Tune frequency in MHz."""
        self.clear_rds()
        chan = int(round((freq - config.FREQ_MIN) / config.FREQ_STEP))
        self._read_regs()
        self.regs[0x03] = 0x8000 | (chan & 0x03FF)
        self._write_regs()
        self._wait_stc(True)
        self._read_regs()
        self.regs[0x03] &= ~0x8000
        self._write_regs()
        self._wait_stc(False)

    def seek(self, up=True):
        """looking for new station, give back ."""
        self.clear_rds()
        self._read_regs()
        self.regs[0x02] &= ~0x0400               
        if up:
            self.regs[0x02] |= 0x0200
        else:
            self.regs[0x02] &= ~0x0200
        self.regs[0x02] |= 0x0100                
        self._write_regs()
        self._wait_stc(True)
        self._read_regs()
        self.regs[0x02] &= ~0x0100
        self._write_regs()
        self._wait_stc(False)
        return self.get_freq()

    def get_freq(self):
        self._read_regs()
        chan = self.regs[0x0B] & 0x03FF
        return round(config.FREQ_MIN + chan * config.FREQ_STEP, 1)

    def set_volume(self, volume):
        self.volume = max(0, min(15, volume))
        self._apply_audio()

    def set_mute(self, muted):
        self.muted = muted
        self._apply_audio()

    def toggle_mute(self):
        self.set_mute(not self.muted)

    def _apply_audio(self):
        self._read_regs()
        self.regs[0x05] = (self.regs[0x05] & 0xFFF0) | self.volume
        if self.muted or self.volume == 0:
            self.regs[0x02] &= ~0x4000
        else:
            self.regs[0x02] |= 0x4000
        self._write_regs()

    # ---------------- RDS ----------------
    def _reset_rds_buffers(self):
        self._ps_buf = [" "] * 8
        self._ps_mask = 0
        self._rt_buf = [" "] * 64
        self._rt_ab = None

    def clear_rds(self):
        """when new station is found, previous informations are deleted."""
        self.ps = ""
        self.rt = ""
        self._reset_rds_buffers()

    @staticmethod
    def _chr(c):
        return chr(c) if 32 <= c < 127 else " "

    def poll_rds(self):
        """working with new RDS info."""
        self._read_regs()
        st = self.regs[0x0A]
        if not (st & 0x8000):                       
            return False
        rb = self.regs[0x0B]
        
        if (((st >> 9) & 3) >= 2 or ((rb >> 14) & 3) >= 2
                or ((rb >> 12) & 3) >= 2 or ((rb >> 10) & 3) >= 2):
            return False

        b = self.regs[0x0D]
        c = self.regs[0x0E]
        d = self.regs[0x0F]
        group = b >> 12
        changed = False

        if group == 0:                              
            seg = b & 3
            self._ps_buf[seg * 2] = self._chr(d >> 8)
            self._ps_buf[seg * 2 + 1] = self._chr(d & 0xFF)
            self._ps_mask |= 1 << seg
            if self._ps_mask == 0x0F:
                new = "".join(self._ps_buf).strip()
                if new != self.ps:
                    self.ps = new
                    changed = True

        elif group == 2:                            
            ab = b & 0x10
            if ab != self._rt_ab:                   
                self._rt_buf = [" "] * 64
                self._rt_ab = ab
            seg = b & 0x0F
            if b & 0x0800:                          
                pos = seg * 2
                chars = (d >> 8, d & 0xFF)
            else:                                   
                pos = seg * 4
                chars = (c >> 8, c & 0xFF, d >> 8, d & 0xFF)
            for i, ch in enumerate(chars):
                p = pos + i
                if p >= 64:
                    break
                if ch == 0x0D:                      
                    for j in range(p, 64):
                        self._rt_buf[j] = " "
                    break
                self._rt_buf[p] = self._chr(ch)
            new = " ".join("".join(self._rt_buf).split())   
            if new != self.rt:
                self.rt = new
                changed = True

        return changed

    def status(self):
        """Return (rssi, stereo)."""
        self._read_regs()
        return self.regs[0x0A] & 0x00FF, bool(self.regs[0x0A] & 0x0100)
