"""SH1106 128x64 OLED display control."""

from machine import Pin, I2C
import framebuf
import sh1106
import config


class Display:
    def __init__(self):
        i2c = I2C(0,
                  sda=Pin(config.PIN_OLED_SDA),
                  scl=Pin(config.PIN_OLED_SCL),
                  freq=400_000)
        # library: SH1106_I2C(i2c, width, height, addr)
        self.oled = sh1106.SH1106_I2C(i2c, 128, 64, config.OLED_ADDR)
        self.oled.sleep(False)
        self.oled.contrast(207)          # same brightness as default library init
        self.oled.fill(0)
        self.oled.show()

    def _big_text(self, text, x, y, scale):
        """Text enlarged by scale factor."""
        w = 8 * len(text)
        fb = framebuf.FrameBuffer(bytearray(w), w, 8, framebuf.MONO_VLSB)
        fb.text(text, 0, 0, 1)
        for px in range(w):
            for py in range(8):
                if fb.pixel(px, py):
                    self.oled.fill_rect(x + px * scale, y + py * scale,
                                        scale, scale, 1)

    def clear(self):
        """Clears the display."""
        self.oled.fill(0)
        self.oled.show()

    def logo(self):
        """Displays logo from the library."""
        self.oled.fill(0)
        self.oled.show_logo()

    def show(self, freq, rssi, stereo, volume, preset_label, message=None):
        """Renders the entire display."""
        o = self.oled
        o.fill(0)
        o.text(preset_label, 0, 0)
        o.text("MHz", 104, 0)                     # top right, nothing overflows

        s = "%.1f" % freq
        self._big_text(s, (128 - 24 * len(s)) // 2, 14, 3)   # centered frequency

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
        