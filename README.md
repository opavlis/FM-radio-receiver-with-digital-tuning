# FM radio receiver with digital tuning
![MicroPython](https://img.shields.io/badge/MicroPython-1.29.0-2B2728?logo=micropython&logoColor=yellow)
![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi%20Pico%20W-C51A4A?logo=raspberrypi&logoColor=red)

This is a project for Digital Electronics 2 (BPC-DE2) on Brno University of Technology BUT FEEC.  
The goal of this project was to make a fully functional FM radio based on Raspberry Pi Pico W.

## Project functionality
A rotary encoder adjusts the FM module frequency; pressing it saves the selected frequency to memory, while holding it down deletes the station from memory. By pressing button 1 or 2, you can switch between the saved frequencies. A potentiometer controls the radio's volume. Both the frequency and the volume are displayed on an OLED screen, and functional RDS also displays the name of the radio station or the currently playing song.

## Sphinx documentation
The project uses Sphinx to generate API documentation from docstrings in `Libraries/`. Source files are located in the `docs/` directory (`conf.py`, `index.rst`).
Dependencies
`sphinx`
`sphinx-rtd-theme`
Building Locally
Install the required documentation packages:  
```bash  
`pip install -r docs/requirements.txt`
```  
## Team members
+ **Martin Morávek** - *SW engineer + documentation* (Block schematic, rotary encoder, FM module and potentiometer testing, pinout)
+ **Adrian Munteanu** - *SW engineer and design* (Wiring diagram, photos/videos shooting, pinout)
+ **Antonín Navrkal** - *HW and SW engineer* (FM module and OLED display testing, pinout, Sphinx)
+ **Ondřej Pavliš** - *HW and SW engineer + documentation* (GitHub repository, FM module testing, pinout)

## Components used and Pin/Bus plan
| Raspberry Pi Pico W | Parameters | OLED Graphic Display Module | Signal  ->  GPIO / Pin |
| :--- | :--- | :--- | :--- |
| <img src="Images/RPi.png" alt="Raspberry Pi Pico W" width="300"> |2 × SPI<br>2 × I2C<br>2 × UART<br>3 × 12bit ADC<br>16 × PWM channel |<img src="Images/OLEDdisplay.png" alt="OLED" width="250"> | SDA    ->    GP4(I2C0 SDA)<br>SCL    ->    GP5(I2C0 SCL)<br>VCC    ->    3V3<br>GND    ->    GND |

| Rotary encoder | Signal  ->  GPIO / Pin | FM STEREO module Si4703 | Signal -> GPIO / Pin |
| :--- | :--- | :--- | :--- |
| <img src="Images/Rotaryencoder.png" alt="OLED" width="300"> | CLK    ->    GP16<br>DT    ->    GP17<br>SW    ->    GP15<br>+    ->    3V3<br>GND    ->    GND | <img src="Images/FMradiomodule.png" alt="FM STEREO module Si4703" width="250"> | SDIO   ->  GP18(I2C1 SDA)<br>SCLK   ->   GP19(I2C1 SCL)<br>RST   ->   GP6<br>GPIO2   ->   GP7<br>3.3V   ->   3V3<br>GND   ->   GND |


| Potentiometer | Signal -> GPIO / Pin | 2x Buttons | Signal -> GPIO / Pin |
| :--- | :--- | :--- | :--- |
| <img src="Images/Potentiometer.png" alt="Potentiometer" width="300"> | Middle pin   ->   GP26<br>Left pin   ->   3V3<br>Right pin   ->   GND | <img src="Images/button.png" alt="Button" width="250"> | **Button 1**<br>IN   ->   GP11<br>OUT   ->   GND<br><br>**Button 2**<br>IN   ->   GP12<br>OUT   ->   GND |

## Libraries used
+ **FM module** - [si4703](Libraries/si4703.py), Pin, I2C
+ **OLED display** - [sh1106](Libraries/sh1106.py), Pin, I2C
  
## Block diagram
<img src="Images/Block_schematic.png" alt="Block diagram" width="600">

## Wiring diagram
<img src="Images/Wirediagram.png" alt="Wiring diagram" width="800">

## Testing individual components
### OLED Graphic Display Module 
- tested by wiring it to a breadboard, detecting it on the I2C bus and [displaying the text "Hello"](Images/Displaytestphoto.jpeg) using a [simple script](Test_codes/Testcode_display.py).

### FM STEREO module Si4703  
- similary to the Graphic Display this module was tested by [wiring it to a breadboard](Images/FMtest_photo.jpeg), detecting it on the I2C bus and [trying the radio connection](Images/FMtest.png) with a [script](Test_codes/Testcode_FMmodule.py). A library for the Si4703 chip was required for this task. 

### Rotary encoder 
- connected to Raspberry Pi Pico W and a [script](Test_codes/Testcode_encoder.py)  was used to [monitor how the encoder's rotation value changes](https://github.com/user-attachments/assets/8ddd04d8-184d-408e-8234-26b96ce2e8c1).

### Potentiometer
- also connected to Raspberry Pi Pico W, ADC values were monitored and then recalculated in [script](Test_codes/Testcode_potentiometer.py) to [show in volts](https://github.com/user-attachments/assets/616e78eb-3505-48d2-8ab4-cd8b1321fbca).

## Testing radio prototype

 <img src="Images/Radio_prototype.jpeg" alt="Radio prototype" width="600">
 
The radio prototype was wired by individual components and tested. It was then tuned and tested.  
Volume control worked without any issues; however, frequency tuning via the rotary encoder did not function correctly, due to the encoder reading timing. The display output was not in the correct format [(see video)](https://github.com/user-attachments/assets/3bbfe1c6-6959-4c00-ab18-f13ab3c12de9). These errors will be fixed in the next version.

## Testing radio
All of the bugs written in previous paragraph were fixed. RDS was implemented to display station name and song title. Whole code for radio (without [libraries](Libraries)) is [(here)](SRC/Radio_final).

## Demonstration video
https://github.com/user-attachments/assets/eeb28aaf-2654-4f55-891a-cf6c7f6049e0

## Poster
 <img src="Images/poster.png" alt="Poster" width="300">

## Timing plan / Concurrency plan
+ Encoder & buttons: poll/interrupt frequently with non-blocking timing (every ~20 ms)
+ Potentiometer: read periodically without blocking (every ~20 ms)
+ FM module: update only on tuning/state change (on event); RDS data polled periodically (every ~20 ms)
+ OLED display: refresh on fixed interval (every ~200 ms)

## Instruction manual
1. Download all files from [(SRC)](SRC/Radio_final) and [Libraries](Libraries).
2. Upload them on Raspberry Pi Pico W
3. Wire the circuit based on the [wiring diagram](Images/Wirediagram.png).
4. Connect headphones/speaker to headphone jack on si4703 module (it works as an antenna as well)
5. Run the [(main.py)](SRC/Radio_final/main.py) code
6. Controlling is described [here](#Project-functionality)

## GitHub structure  

```text
├── Images/
│   ├── Block_schematic.png
│   ├── Displaytest.png
│   ├── Displaytestphoto.jpeg
│   ├── FMradiomodule.png
│   ├── FMtest.png
│   ├── FMtest_photo.jpeg
│   ├── OLEDdisplay.png
│   ├── Potentiometer.png
│   ├── Prototype_error.mp4
│   ├── RPi.png
│   ├── Radio_prototype.jpeg
│   ├── Rotaryencoder.png
│   ├── Wirediagram.png
│   ├── button.png
│   └── poster.png
├── LICENSE
├── Libraries/
│   ├── sh1106.py
│   └── si4703.py
├── README.md
├── SRC/
│   └── Radio_final/
│       ├── config.py
│       ├── display.py
│       ├── inputs.py
│       ├── main.py
│       ├── presets.py
│       └── storage.py
├── Test_codes/
│   ├── Testcode_FMmodule.py
│   ├── Testcode_display.py
│   ├── Testcode_encoder.py
│   └── Testcode_potentiometer.py
└── docs/
    ├── Makefile
    ├── conf.py
    ├── index.rst
    ├── make.bat
    └── requirements.txt
```
## Note
For this project, generative AI was used ([Claude AI](https://claude.ai), [Google Gemini](https://gemini.google.com))  for consultation and assistance with writing the code. It was also used to create the [si4703](Libraries/si4703.py) library, as no suitable existing MicroPython library could be found.  



