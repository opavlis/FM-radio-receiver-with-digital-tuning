FM Radio Receiver Documentation
===============================

Documentation for the Raspberry Pi Pico MicroPython firmware controlling a digitally tuned FM radio receiver with an Si4703 tuner, SH1106 OLED display, rotary encoder, and station presets.

.. toctree::
   :maxdepth: 2

Hardware Drivers
----------------

OLED Display (SH1106)
~~~~~~~~~~~~~~~~~~~~~

.. automodule:: sh1106
   :members:
   :undoc-members:
   :show-inheritance:

FM Tuner (Si4703)
~~~~~~~~~~~~~~~~~

.. automodule:: si4703
   :members:
   :undoc-members:

Application & Control Modules
-----------------------------

Display Manager (Display)
~~~~~~~~~~~~~~~~~~~~~~~~~

.. automodule:: display
   :members:
   :undoc-members:
   :exclude-members: ticks_ms

User Inputs (Inputs)
~~~~~~~~~~~~~~~~~~~~

.. automodule:: inputs
   :members:
   :undoc-members:
   :exclude-members: ticks_ms, ticks_diff

Station Presets (Presets)
~~~~~~~~~~~~~~~~~~~~~~~~~

.. automodule:: presets
   :members:
   :undoc-members:

Persistent Storage (Storage)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. automodule:: storage
   :members:
   :undoc-members:

Quick Usage Example
-------------------

.. code-block:: python

   from si4703 import Si4703
   from display import Display
   from presets import Presets
   from inputs import Encoder, Button, Potentiometer
   import storage

   radio = Si4703()
   oled = Display()
   enc = Encoder()
   btn = Button(15)
   pot = Potentiometer()

   freq, saved_list = storage.load_state()
   presets = Presets(saved_list)
   radio.tune(freq)

   # Main control loop snippet
   step = enc.read()
   if step:
       freq = round(freq + step * 0.1, 1)
       radio.tune(freq)
   if btn.click() == "short":
       presets.add(freq)
       storage.save_state(freq, presets.freqs)

   radio.poll_rds()
   vol = pot.read_volume()
   radio.set_volume(vol)
   rssi, stereo = radio.status()
   oled.show(freq, rssi, stereo, vol, presets.label(freq), ps=radio.ps, rt=radio.rt)