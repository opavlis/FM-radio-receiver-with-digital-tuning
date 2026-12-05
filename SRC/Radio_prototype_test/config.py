"""Radio pin and constant configuration."""

# OLED (I2C0)
PIN_OLED_SDA = 4
PIN_OLED_SCL = 5
OLED_ADDR = 0x3C         

# Si4703 (I2C1)
PIN_FM_SDIO = 18
PIN_FM_SCLK = 19
PIN_FM_RST = 6
PIN_FM_GPIO2 = 7
FM_ADDR = 0x10          

# Encoder
PIN_ENC_CLK = 16
PIN_ENC_DT = 17
PIN_ENC_SW = 15

# Potentiometer and buttons
PIN_POT = 26
PIN_BTN1 = 11
PIN_BTN2 = 12          
                

# Band (Europe)
FREQ_MIN = 87.5
FREQ_MAX = 108.0
FREQ_STEP = 0.1
DEFAULT_FREQ = 100.0

# Presets (saved stations)
MAX_PRESETS = 8
LONG_PRESS_MS = 1000 
MESSAGE_MS = 1500  

# State file (last frequency + presets)
STATE_FILE = "radio.json"
SAVE_DELAY_MS = 3000
