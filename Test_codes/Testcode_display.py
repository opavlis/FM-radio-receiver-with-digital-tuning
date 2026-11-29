#expected output is to find display by raspberry pi on I2C bus and writing text "Hello" on it
from machine import Pin, I2C
import sh1106

i2c = I2C(0, scl=Pin(5), sda=Pin(4), freq=100000)

if i2c.scan():
    print("Displej connected")
    oled = sh1106.SH1106_I2C(i2c, 128, 64)
    oled.text("Hello", 50, 28, 1)
    oled.show()
else:
    print("Error: NOT FOUND.")
