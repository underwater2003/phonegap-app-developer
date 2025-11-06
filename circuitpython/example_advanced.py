"""
Advanced example for CJMCU-3001 Ambient Light Sensor (OPT3001)

This example demonstrates advanced features:
- Different conversion times (100ms vs 800ms)
- Different conversion modes (continuous vs single-shot)
- Setting interrupt thresholds
- Low-power shutdown mode
- Comparing accuracy vs speed

Hardware Setup:
- Connect VCC to 3.3V
- Connect GND to Ground
- Connect SDA to SDA pin
- Connect SCL to SCL pin
- Connect ADDR to GND (for address 0x44)
"""

import board
import busio
import time
from lib.cjmcu3001 import CJMCU3001
from lib.cjmcu3001 import (
    OPT3001_MODE_SHUTDOWN,
    OPT3001_MODE_SINGLE_SHOT,
    OPT3001_MODE_CONTINUOUS,
    OPT3001_CONVERSION_100MS,
    OPT3001_CONVERSION_800MS
)

# Initialize I2C and sensor
i2c = busio.I2C(board.SCL, board.SDA)
print("Initializing CJMCU-3001 sensor...")
sensor = CJMCU3001(i2c)
print("Sensor initialized!\n")


# Example 1: Comparing conversion times
print("=" * 70)
print("Example 1: Comparing Conversion Times")
print("=" * 70)
print("Testing 100ms vs 800ms conversion times...\n")

# Test 800ms conversion (higher accuracy)
print("Using 800ms conversion time (higher accuracy):")
sensor.set_conversion_time(OPT3001_CONVERSION_800MS)
time.sleep(0.85)  # Wait for conversion

readings_800ms = []
for i in range(5):
    lux = sensor.read_lux()
    readings_800ms.append(lux)
    print(f"  Reading {i+1}: {lux:8.2f} lux")
    time.sleep(0.85)

avg_800ms = sum(readings_800ms) / len(readings_800ms)
print(f"Average: {avg_800ms:8.2f} lux\n")

# Test 100ms conversion (faster updates)
print("Using 100ms conversion time (faster updates):")
sensor.set_conversion_time(OPT3001_CONVERSION_100MS)
time.sleep(0.11)  # Wait for conversion

readings_100ms = []
for i in range(5):
    lux = sensor.read_lux()
    readings_100ms.append(lux)
    print(f"  Reading {i+1}: {lux:8.2f} lux")
    time.sleep(0.11)

avg_100ms = sum(readings_100ms) / len(readings_100ms)
print(f"Average: {avg_100ms:8.2f} lux")

# Calculate standard deviation to show noise difference
import math
std_800ms = math.sqrt(sum((x - avg_800ms)**2 for x in readings_800ms) / len(readings_800ms))
std_100ms = math.sqrt(sum((x - avg_100ms)**2 for x in readings_100ms) / len(readings_100ms))

print(f"\n800ms mode - Std Dev: {std_800ms:6.2f} (more stable)")
print(f"100ms mode - Std Dev: {std_100ms:6.2f} (less stable, but faster)")

time.sleep(2)


# Example 2: Single-shot mode
print("\n\n" + "=" * 70)
print("Example 2: Single-Shot Mode (Power Saving)")
print("=" * 70)
print("Taking measurements only when needed...\n")

# Switch back to 800ms for accuracy
sensor.set_conversion_time(OPT3001_CONVERSION_800MS)

for i in range(5):
    # Configure for single-shot measurement
    sensor.set_mode(OPT3001_MODE_SINGLE_SHOT)

    print(f"Measurement {i+1}:")
    print("  Sensor waking up and taking reading...")

    # Wait for conversion (sensor will auto-shutdown after)
    time.sleep(0.85)

    # Read the value
    lux = sensor.read_lux()
    print(f"  Light intensity: {lux:8.2f} lux")
    print("  Sensor returned to sleep mode")
    print()

    # Wait 2 seconds before next reading (sensor is asleep during this time)
    time.sleep(2)

# Return to continuous mode
sensor.set_mode(OPT3001_MODE_CONTINUOUS)
time.sleep(0.85)


# Example 3: Setting thresholds
print("\n" + "=" * 70)
print("Example 3: Threshold Monitoring")
print("=" * 70)
print("Setting up low and high thresholds...\n")

# Read current light level
current_lux = sensor.read_lux()
print(f"Current light level: {current_lux:.2f} lux")

# Set thresholds at ±20% of current value
low_threshold = current_lux * 0.8
high_threshold = current_lux * 1.2

sensor.set_low_limit(low_threshold)
sensor.set_high_limit(high_threshold)

print(f"Low threshold:  {low_threshold:.2f} lux")
print(f"High threshold: {high_threshold:.2f} lux")
print("\nMonitoring for 10 seconds...")
print("(Cover or expose the sensor to see threshold alerts)\n")

start_time = time.monotonic()
while time.monotonic() - start_time < 10:
    lux = sensor.read_lux()

    status = ""
    if lux < low_threshold:
        status = " [BELOW LOW THRESHOLD]"
    elif lux > high_threshold:
        status = " [ABOVE HIGH THRESHOLD]"
    else:
        status = " [Within thresholds]"

    print(f"Light: {lux:8.2f} lux{status}")
    time.sleep(0.5)


# Example 4: Power management
print("\n\n" + "=" * 70)
print("Example 4: Power Management")
print("=" * 70)

print("Current mode: Continuous")
print("Taking 3 readings...")
for i in range(3):
    lux = sensor.read_lux()
    print(f"  {lux:8.2f} lux")
    time.sleep(0.85)

print("\nEntering shutdown mode (low power)...")
sensor.shutdown()
print("Sensor is now in low-power mode")
print("Waiting 3 seconds...")
time.sleep(3)

print("\nWaking up sensor...")
sensor.wakeup()
time.sleep(0.85)  # Wait for first conversion

print("Sensor is active again")
print("Taking 3 more readings...")
for i in range(3):
    lux = sensor.read_lux()
    print(f"  {lux:8.2f} lux")
    time.sleep(0.85)


# Example 5: Continuous monitoring with statistics
print("\n\n" + "=" * 70)
print("Example 5: Continuous Monitoring with Statistics")
print("=" * 70)
print("Monitoring for 30 seconds (Ctrl+C to stop early)...")
print("-" * 70)

sensor.set_conversion_time(OPT3001_CONVERSION_800MS)
time.sleep(0.85)

readings = []
start_time = time.monotonic()

try:
    while time.monotonic() - start_time < 30:
        lux = sensor.read_lux()
        readings.append(lux)

        # Calculate statistics
        avg = sum(readings) / len(readings)
        min_lux = min(readings)
        max_lux = max(readings)

        print(f"\rCurrent: {lux:8.2f} lux | "
              f"Avg: {avg:8.2f} | "
              f"Min: {min_lux:8.2f} | "
              f"Max: {max_lux:8.2f} | "
              f"Samples: {len(readings):3d}", end="")

        time.sleep(0.85)

except KeyboardInterrupt:
    pass

print("\n" + "-" * 70)
print("\nFinal Statistics:")
print(f"  Total samples: {len(readings)}")
print(f"  Average: {sum(readings)/len(readings):.2f} lux")
print(f"  Minimum: {min(readings):.2f} lux")
print(f"  Maximum: {max(readings):.2f} lux")
print(f"  Range: {max(readings) - min(readings):.2f} lux")

if len(readings) > 1:
    variance = sum((x - avg)**2 for x in readings) / len(readings)
    std_dev = math.sqrt(variance)
    print(f"  Std Dev: {std_dev:.2f} lux")

print("\nShutting down sensor...")
sensor.shutdown()
print("Done!")
