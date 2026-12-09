"""inputs: encoder, buttons, potentiometer."""

from machine import Pin, ADC
from time import ticks_ms, ticks_diff
import config


class Encoder:
     # Lookup table for detecting rotation direction
    _TABLE = (0, -1, 1, 0,     
              1, 0, 0, -1, 
              -1, 0, 0, 1,
              0, 1, -1, 0)     

    def __init__(self):
        # Initialize encoder input pins with pull-up resistors
        self.clk = Pin(config.PIN_ENC_CLK, Pin.IN, Pin.PULL_UP)
        self.dt = Pin(config.PIN_ENC_DT, Pin.IN, Pin.PULL_UP)

        # Read initial encoder state
        self._state = (self.clk.value() << 1) | self.dt.value()

        # Initialize rotation counter
        self._delta = 0 

        # Enable interrupts on both rising and falling edges
        self.clk.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._irq)      
        self.dt.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._irq)

    def _irq(self, pin):
        """Handle encoder signal changes."""
        # Read current encoder state
        s = (self.clk.value() << 1) | self.dt.value() 

        # Update rotation counter using the lookup table
        self._delta += self._TABLE[(self._state << 2) | s]

         # Save current state for the next interrupt
        self._state = s

    def read(self):                                                                                              
         """Return the number of steps since the last reading."""
        if abs(self._delta) < 4:
            return 0
        steps = int(self._delta / 4)
        self._delta -= steps * 4
        return steps


class Button:
    """button connected with GND"""

    def __init__(self, pin_num):
        # Initialize button input with a pull-up resistor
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
         """Return True when the button is newly pressed."""
        now = ticks_ms()
        val = self.pin.value()

        # Detect state change with 50 ms debounce
        if val != self._last_val and ticks_diff(now, self._last_t) > 50:
            self._last_val = val
            self._last_t = now

            # LOW means the button is pressed
            return val == 0
        return False

    def click(self):
        """Detect short and long button presses."""
        # Read current time and button state
        now = ticks_ms()
        val = self.pin.value()

        # Detect state change with 50 ms debounce
        if val != self._c_val and ticks_diff(now, self._c_t) > 50:
            self._c_val = val
            self._c_t = now
            if val == 0:
                # Save the time when the button is pressed
                self._c_down = now
                self._c_long = False
            elif not self._c_long:
                # Detect a short press when the button is released
                return "short"

         # Check if the button is held long enough
        elif (val == 0 and self._c_val == 0 and not self._c_long
              and ticks_diff(now, self._c_down) >= config.LONG_PRESS_MS):
            self._c_long = True
            return "long"
        return None
    


class Potentiometer:                                                             
    def __init__(self):
         # Initialize analog input
        self.adc = ADC(config.PIN_POT)

    def read_volume(self):
         """Return volume level from 0 to 15."""
        total = 0
        for _ in range(8):
            total += self.adc.read_u16()
        return min(15, (total >> 3) * 16 // 65536)
