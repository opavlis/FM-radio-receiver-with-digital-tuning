"""Inputs: rotary encoder, buttons, potentiometer."""

from machine import Pin, ADC
from time import ticks_ms, ticks_diff
import config


class Encoder:
    _TABLE = (0, -1, 1, 0,     
              1, 0, 0, -1, 
              -1, 0, 0, 1,
              0, 1, -1, 0)     

    def __init__(self):
        self.clk = Pin(config.PIN_ENC_CLK, Pin.IN, Pin.PULL_UP)
        self.dt = Pin(config.PIN_ENC_DT, Pin.IN, Pin.PULL_UP)
        self._state = (self.clk.value() << 1) | self.dt.value()                       
        self._delta = 0                                                              
        self.clk.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._irq)      
        self.dt.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._irq)

    def _irq(self, pin):                                                              
        s = (self.clk.value() << 1) | self.dt.value()                  
        self._delta += self._TABLE[(self._state << 2) | s]
        self._state = s

    def read(self):                                                                                              
        """Returns the number of steps since the last reading."""
        if abs(self._delta) < 4:
            return 0
        steps = int(self._delta / 4)
        self._delta -= steps * 4
        return steps


class Button:
    """Button connected to GND (active LOW)."""

    def __init__(self, pin_num):
        self.pin = Pin(pin_num, Pin.IN, Pin.PULL_UP)
        # for pressed()
        self._last_val = 1
        self._last_t = 0
        # for click()
        self._c_val = 1
        self._c_t = 0
        self._c_down = 0
        self._c_long = False

    def pressed(self):
        """True only once per press."""
        now = ticks_ms()
        val = self.pin.value()
        if val != self._last_val and ticks_diff(now, self._last_t) > 50:
            self._last_val = val
            self._last_t = now
            return val == 0
        return False

    def click(self):
        """None, 'short' (after release), or 'long' (after LONG_PRESS_MS while held)."""
        now = ticks_ms()
        val = self.pin.value()
        if val != self._c_val and ticks_diff(now, self._c_t) > 50:
            self._c_val = val
            self._c_t = now
            if val == 0:
                self._c_down = now
                self._c_long = False
            elif not self._c_long:
                return "short"
        elif (val == 0 and self._c_val == 0 and not self._c_long
              and ticks_diff(now, self._c_down) >= config.LONG_PRESS_MS):
            self._c_long = True
            return "long"
        return None
    


class Potentiometer:                                                             
    def __init__(self):
        self.adc = ADC(config.PIN_POT)

    def read_volume(self):
        """Volume 0..15."""
        total = 0
        for _ in range(8):
            total += self.adc.read_u16()
        return min(15, (total >> 3) * 16 // 65536)
        