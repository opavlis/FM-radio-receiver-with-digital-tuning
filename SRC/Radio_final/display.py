"""Control of the SH1106 128x64 OLED display."""

from machine import Pin, I2C
from time import ticks_ms
import framebuf
import sh1106
import config


class Display:
    def __init__(self):
        # Initialize I2C communication
        i2c = I2C(0,
                  sda=Pin(config.PIN_OLED_SDA),
                  scl=Pin(config.PIN_OLED_SCL),
                  freq=400_000)
        # library: SH1106_I2C(i2c, width, height, addr)
        # Initialize OLED display
        self.oled = sh1106.SH1106_I2C(i2c, 128, 64, config.OLED_ADDR)
        
        # Turn on the display and set brightness
        self.oled.sleep(False)
        self.oled.contrast(207)
        
         # Clear the display
        self.oled.fill(0)
        self.oled.show()

    def _big_text(self, text, x, y, scale):
        """Draw larger text."""
        w = 8 * len(text)

        # Create a temporary text buffer
        fb = framebuf.FrameBuffer(bytearray(w), w, 8, framebuf.MONO_VLSB)
        fb.text(text, 0, 0, 1)

        # Enlarge each active pixel
        for px in range(w):
            for py in range(8):
                if fb.pixel(px, py):
                    self.oled.fill_rect(x + px * scale, y + py * scale,
                                        scale, scale, 1)

    def clear(self):
        """Clear the display."""
        self.oled.fill(0)
        self.oled.show()

    def logo(self):
        """Show the logo from the library."""
        self.oled.fill(0)
        self.oled.show_logo()

    def show(self, freq, rssi, stereo, volume, preset_label, message=None,
             ps="", rt=""):
          """Draw the radio interface."""

        # Clear the display buffer
        o = self.oled
        o.fill(0)

        # Show preset, station name and frequency unit
        o.text(preset_label, 0, 0)
        o.text(ps[:8], 36, 0)                      
        o.text("MHz", 104, 0)

        # Show frequency in large text
        s = "%.1f" % freq
        self._big_text(s, (128 - 16 * len(s)) // 2, 11, 2)   

        # Show RDS RadioText (artist and song)
        if rt:                                     
            if len(rt) <= 16:   # Center short text
                o.text(rt, (128 - 8 * len(rt)) // 2, 31)
            else:               # Scroll long text every 300 ms
                text = rt + "   "
                idx = (ticks_ms() // 300) % len(text)
                o.text((text + text)[idx:idx + 16], 0, 31)

        o.text("Sig", 0, 44)
        o.rect(26, 44, 60, 8, 1)
          # Calculate signal bar width
        sig = max(0, min(58, rssi * 58 // 50))
        if sig:
            o.fill_rect(27, 45, sig, 6, 1)
         # Show a message instead of the volume bar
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
