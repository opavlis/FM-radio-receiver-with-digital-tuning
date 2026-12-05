"""Ovladani OLED displeje SH1106 128x64."""

from machine import Pin, I2C
from time import ticks_ms
import framebuf
import sh1106
import config


class Display:
    def __init__(self):
        i2c = I2C(0,
                  sda=Pin(config.PIN_OLED_SDA),
                  scl=Pin(config.PIN_OLED_SCL),
                  freq=400_000)
        # knihovna: SH1106_I2C(i2c, width, height, addr)
        self.oled = sh1106.SH1106_I2C(i2c, 128, 64, config.OLED_ADDR)
        self.oled.sleep(False)
        self.oled.contrast(207)          # stejny jas jako vychozi init knihovny
        self.oled.fill(0)
        self.oled.show()

    def _big_text(self, text, x, y, scale):
        """Text zvetseny scale-krat."""
        w = 8 * len(text)
        fb = framebuf.FrameBuffer(bytearray(w), w, 8, framebuf.MONO_VLSB)
        fb.text(text, 0, 0, 1)
        for px in range(w):
            for py in range(8):
                if fb.pixel(px, py):
                    self.oled.fill_rect(x + px * scale, y + py * scale,
                                        scale, scale, 1)

    def clear(self):
        """Smaze displej."""
        self.oled.fill(0)
        self.oled.show()

    def logo(self):
        """Zobrazi logo z knihovny."""
        self.oled.fill(0)
        self.oled.show_logo()

    def show(self, freq, rssi, stereo, volume, preset_label, message=None,
             ps="", rt=""):
        """Vykresli cely display."""
        o = self.oled
        o.fill(0)
        o.text(preset_label, 0, 0)
        o.text(ps[:8], 36, 0)                      # nazev stanice (RDS PS)
        o.text("MHz", 104, 0)

        s = "%.1f" % freq
        self._big_text(s, (128 - 16 * len(s)) // 2, 11, 2)   # frekvence

        if rt:                                     # RadioText (interpret - skladba)
            if len(rt) <= 16:
                o.text(rt, (128 - 8 * len(rt)) // 2, 31)
            else:
                text = rt + "   "
                idx = (ticks_ms() // 300) % len(text)
                o.text((text + text)[idx:idx + 16], 0, 31)

        o.text("Sig", 0, 44)
        o.rect(26, 44, 60, 8, 1)
        sig = max(0, min(58, rssi * 58 // 50))
        if sig:
            o.fill_rect(27, 45, sig, 6, 1)

        if message:
            o.text(message, max(0, (128 - 8 * len(message)) // 2), 55)
        else:
            o.text("Vol", 0, 55)
            if volume == 0:
                o.text("MUTE", 30, 55)
            else:
                o.rect(26, 55, 60, 8, 1)
                o.fill_rect(27, 56, min(58, volume * 58 // 15), 6, 1)
        o.show()