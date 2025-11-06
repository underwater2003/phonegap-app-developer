"""
Simple quick-start example for CJMCU-3001 Ambient Light Sensor (OPT3001)

This is the simplest possible example to get started quickly.
Just reads and displays light intensity in lux.

Hardware Setup:
- VCC -> 3.3V
- GND -> Ground
- SDA -> SDA (I2C Data)
- SCL -> SCL (I2C Clock)
- ADDR -> GND (for address 0x44, or VDD for 0x45)

Compatible with: Raspberry Pi Pico, Adafruit boards, and other CircuitPython devices
"""

import board
import busio
import time
from lib.cjmcu3001 import CJMCU3001

# Setup I2C and sensor
i2c = busio.I2C(board.SCL, board.SDA)
sensor = CJMCU3001(i2c)  # Default address 0x44 (ADDR pin to GND)

print("CJMCU-3001 Ambient Light Sensor - Simple Example")
print("Press Ctrl+C to exit\n")

# Read light intensity continuously
while True:
    # Get lux value
    lux = sensor.read_lux()

    # Display result
    print("Light intensity: {:8.2f} lux".format(lux))

    time.sleep(1)  # Update every second
