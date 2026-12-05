"""Ovladac FM tuneru Si4703 (I2C)."""

from machine import Pin, I2C
from time import sleep_ms, ticks_ms, ticks_diff
import config


class Si4703:
    def __init__(self):
        self.regs = [0] * 16
        self.volume = 0
        self.muted = False
        self._reset()
        self.i2c = I2C(1, sda=Pin(config.PIN_FM_SDIO),
                       scl=Pin(config.PIN_FM_SCLK), freq=100_000)
        self._init_chip()

    # ---------------- nizka uroven ----------------
    def _reset(self):
        """Reset s volbou I2C rezimu (SDIO musi byt pri resetu v LOW)."""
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
        self.regs[0x07] = 0x8100                 # zapnout oscilator
        self._write_regs()
        sleep_ms(500)

        self._read_regs()
        self.regs[0x02] = 0x4001                 # DMUTE + ENABLE
        self.regs[0x04] |= (1 << 11)             # de-emfaze 50 us
        self.regs[0x05] = 0x1900 | 0x0010        # SEEKTH, 87.5-108 MHz, krok 100 kHz
        self._write_regs()
        sleep_ms(110)

    # ---------------- verejne API ----------------
    def tune(self, freq):
        """Naladi frekvenci v MHz."""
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
        """Hleda dalsi stanici, vraci nalezenou frekvenci."""
        self._read_regs()
        self.regs[0x02] &= ~0x0400               # wrap na okraji pasma
        if up:
            self.regs[0x02] |= 0x0200
        else:
            self.regs[0x02] &= ~0x0200
        self.regs[0x02] |= 0x0100                # SEEK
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

    def status(self):
        """Vrati (rssi, stereo)."""
        self._read_regs()
        return self.regs[0x0A] & 0x00FF, bool(self.regs[0x0A] & 0x0100)
