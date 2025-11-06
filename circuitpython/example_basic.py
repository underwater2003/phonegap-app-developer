"""
Basic example for CJMCU-3001 Ambient Light Sensor (OPT3001)

This example demonstrates:
- Reading light intensity in lux
- Interpreting light levels (dark, indoor, outdoor, etc.)
- Checking for overflow conditions
- Displaying sensor information

Hardware Setup:
- Connect VCC to 3.3V
- Connect GND to Ground
- Connect SDA to SDA pin
- Connect SCL to SCL pin
- Connect ADDR to GND (for address 0x44)

Compatible with: Raspberry Pi Pico, Adafruit boards, and other CircuitPython devices
"""

import board
import busio
import time
import math
from lib.cjmcu3001 import CJMCU3001

# Initialize I2C
i2c = busio.I2C(board.SCL, board.SDA)

# Initialize the CJMCU-3001 sensor
print("Initializing CJMCU-3001 sensor...")
sensor = CJMCU3001(i2c)  # Default address 0x44

# Display sensor information
print("Sensor initialized successfully!")
print("Manufacturer ID: 0x{:04X}".format(sensor.manufacturer_id))
print("Device ID: 0x{:04X}".format(sensor.device_id))
print("Configuration: 0x{:04X}".format(sensor.config))
print()


def interpret_light_level(lux):
    """
    Interpret the light level and return a descriptive string

    :param lux: Light intensity in lux
    :return: Description of light level
    """
    if lux < 1:
        return "Very Dark / Pitch Black"
    elif lux < 10:
        return "Dark (Deep Twilight)"
    elif lux < 50:
        return "Dim (Twilight)"
    elif lux < 200:
        return "Dark Indoors"
    elif lux < 400:
        return "Normal Indoor Lighting"
    elif lux < 1000:
        return "Bright Indoor / Overcast Outdoor"
    elif lux < 10000:
        return "Bright Outdoor (Cloudy)"
    elif lux < 50000:
        return "Full Daylight"
    else:
        return "Very Bright / Direct Sunlight"


# Main loop - read sensor data continuously
print("Reading sensor data (Ctrl+C to exit)...")
print("=" * 70)

try:
    while True:
        # Read light intensity
        lux = sensor.read_lux()

        # Get raw exponent and mantissa
        exponent, mantissa = sensor.read_raw()

        # Check for overflow
        overflow = sensor.is_overflow()

        # Interpret light level
        description = interpret_light_level(lux)

        # Display results
        print("\nLight Intensity: {:10.2f} lux".format(lux))
        print("Level: {}".format(description))
        print("Raw values: Exponent={}, Mantissa={}".format(exponent, mantissa))

        if overflow:
            print("WARNING: Sensor overflow detected!")

        # Visual bar representation (scaled logarithmically)
        if lux > 0:
            bar_length = int(min(50, max(0, math.log10(lux) * 10)))
            bar = "█" * bar_length
            print("[" + bar + " " * (50 - len(bar)) + "]")
        else:
            print("[" + " " * 50 + "]")

        print("-" * 70)
        time.sleep(1)  # Wait 1 second before next reading

except KeyboardInterrupt:
    print("\n\nProgram stopped by user")
    print("Shutting down sensor...")
    sensor.shutdown()
    print("Done!")
