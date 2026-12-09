#expected output is to find FM radio module by raspberry pi and tuning radio by manually writing the radio frquency (and choose volume) 
import sys
import time

# ---------------- PINOUT ----------------
PIN_FM_SDIO = 18      
PIN_FM_SCLK = 19      
PIN_FM_RST = 6        
PIN_FM_GPIO2 = 7      
FM_ADDR = 0x10        

FREQ_MIN = 87.5       
FREQ_MAX = 108.0
FREQ_STEP = 0.1
# -------------------------------------------------------


class _Config:
    
    pass


cfg = _Config()
cfg.PIN_FM_SDIO = PIN_FM_SDIO
cfg.PIN_FM_SCLK = PIN_FM_SCLK
cfg.PIN_FM_RST = PIN_FM_RST
cfg.PIN_FM_GPIO2 = PIN_FM_GPIO2
cfg.FM_ADDR = FM_ADDR
cfg.FREQ_MIN = FREQ_MIN
cfg.FREQ_MAX = FREQ_MAX
cfg.FREQ_STEP = FREQ_STEP
sys.modules["config"] = cfg      

import si4703                    
try:
    radio = si4703.Si4703()
    print("Searched I2C addresses:", radio.i2c.scan())   # expected [16]

    vol = int(input("Volume 0-15: "))
    radio.set_volume(vol)

    while True:
        text = input("Frequency v MHz (q = end): ")
        if text.strip().lower() == "q":
            break

        freq = float(text.replace(",", "."))
        if not FREQ_MIN <= freq <= FREQ_MAX:
            print("Frequency out of bandwith", FREQ_MIN, "-", FREQ_MAX)
            continue

        radio.tune(freq)
        rssi, stereo = radio.status()
        print("Searched:", freq, "MHz, signal:", rssi, "stereo:", stereo)

        # nekolik sekund cekani na RDS
        end = time.ticks_add(time.ticks_ms(), 8000)
        while time.ticks_diff(end, time.ticks_ms()) > 0:
            radio.poll_rds()
            time.sleep_ms(20)
        print("Station:", radio.ps, "| Text:", radio.rt)

except Exception as e:
    print("error:", e)
