# CJMCU-3001 CircuitPython Driver

CircuitPython driver for the CJMCU-3001 ambient light sensor module based on the Texas Instruments OPT3001 chip.

## About the CJMCU-3001

The CJMCU-3001 module contains the Texas Instruments OPT3001 digital ambient light sensor (ALS). This sensor measures the intensity of visible light and is designed to closely match the human eye's response with significant infrared rejection.

### Key Features

- **High Precision**: 23-bit effective dynamic range
- **Automatic Range Selection**: Automatically adjusts measurement range for optimal accuracy
- **Human Eye Match**: Spectral response closely matches human eye perception
- **Low Power**: Micropower operation with shutdown mode
- **I2C Interface**: Simple digital interface (400kHz)
- **Wide Range**: Measures from 0.01 lux to 83k lux
- **Fast Conversion**: 100ms or 800ms conversion times

### Applications

- Automatic display brightness control
- Security lighting
- Ambient light monitoring
- IoT light sensing
- Energy management systems

## Hardware Setup

### Wiring

```
CJMCU-3001    →    Microcontroller
---------------------------------
VCC           →    3.3V
GND           →    Ground
SDA           →    SDA (I2C Data)
SCL           →    SCL (I2C Clock)
ADDR          →    GND (for 0x44) or VDD (for 0x45)
```

### I2C Address Configuration

The OPT3001 I2C address is configured via the ADDR pin:

| ADDR Pin | I2C Address | Constant |
|----------|-------------|----------|
| GND | 0x44 | `OPT3001_ADDRESS_GND` (default) |
| VDD | 0x45 | `OPT3001_ADDRESS_VDD` |
| SDA | 0x46 | `OPT3001_ADDRESS_SDA` |
| SCL | 0x47 | `OPT3001_ADDRESS_SCL` |

## Installation

1. Copy the `lib/cjmcu3001.py` file to your CircuitPython device's `lib` directory:
   ```
   /CIRCUITPY/lib/cjmcu3001.py
   ```

2. Alternatively, copy the entire `lib` folder to your device.

## Quick Start

```python
import board
import busio
from lib.cjmcu3001 import CJMCU3001

# Initialize I2C and sensor
i2c = busio.I2C(board.SCL, board.SDA)
sensor = CJMCU3001(i2c)

# Read light intensity
lux = sensor.read_lux()
print(f"Light intensity: {lux:.2f} lux")
```

## Usage Examples

### Basic Light Reading

```python
import board
import busio
import time
from lib.cjmcu3001 import CJMCU3001

i2c = busio.I2C(board.SCL, board.SDA)
sensor = CJMCU3001(i2c)

while True:
    lux = sensor.read_lux()
    print(f"Light: {lux:.2f} lux")
    time.sleep(1)
```

### Using Different I2C Address

```python
from lib.cjmcu3001 import CJMCU3001, OPT3001_ADDRESS_VDD

# If ADDR pin is connected to VDD
sensor = CJMCU3001(i2c, address=OPT3001_ADDRESS_VDD)
```

### Adjusting Conversion Time

```python
from lib.cjmcu3001 import CJMCU3001, OPT3001_CONVERSION_100MS, OPT3001_CONVERSION_800MS

sensor = CJMCU3001(i2c)

# Fast updates (100ms) - lower accuracy
sensor.set_conversion_time(OPT3001_CONVERSION_100MS)

# Accurate readings (800ms) - higher accuracy (default)
sensor.set_conversion_time(OPT3001_CONVERSION_800MS)
```

### Single-Shot Mode (Power Saving)

```python
from lib.cjmcu3001 import CJMCU3001, OPT3001_MODE_SINGLE_SHOT

sensor = CJMCU3001(i2c)

# Take a single reading then go to sleep
sensor.set_mode(OPT3001_MODE_SINGLE_SHOT)
time.sleep(0.85)  # Wait for conversion
lux = sensor.read_lux()
# Sensor automatically enters low-power mode
```

### Setting Interrupt Thresholds

```python
sensor = CJMCU3001(i2c)

# Set low and high thresholds for interrupt generation
sensor.set_low_limit(100)   # 100 lux
sensor.set_high_limit(1000) # 1000 lux

# Read and check current level
lux = sensor.read_lux()
```

### Power Management

```python
sensor = CJMCU3001(i2c)

# Put sensor to sleep (low power mode)
sensor.shutdown()

# Wake up sensor
sensor.wakeup()
time.sleep(0.85)  # Wait for first reading
```

## API Reference

### Class: CJMCU3001

#### Constructor

```python
CJMCU3001(i2c, address=OPT3001_ADDRESS_GND)
```

Initialize the sensor.

**Parameters:**
- `i2c`: I2C bus object
- `address`: I2C address (default: `0x44`)

**Raises:**
- `RuntimeError`: If sensor is not found or ID doesn't match

#### Methods

##### `read_lux()`

Read the light intensity in lux.

**Returns:** `float` - Light intensity in lux (0.01 to 83,000 lux)

##### `read()`

Alias for `read_lux()`.

##### `read_raw()`

Read raw sensor data.

**Returns:** `tuple` - (exponent, mantissa) from the result register

##### `set_conversion_time(conversion_time)`

Set the conversion time for measurements.

**Parameters:**
- `conversion_time`: Either `OPT3001_CONVERSION_100MS` or `OPT3001_CONVERSION_800MS`

##### `set_mode(mode)`

Set the conversion mode.

**Parameters:**
- `mode`: One of:
  - `OPT3001_MODE_SHUTDOWN` - Low power mode
  - `OPT3001_MODE_SINGLE_SHOT` - Single measurement then shutdown
  - `OPT3001_MODE_CONTINUOUS` - Continuous measurements (default)

##### `set_low_limit(lux)`

Set the low limit for interrupt generation.

**Parameters:**
- `lux`: Low limit threshold in lux

##### `set_high_limit(lux)`

Set the high limit for interrupt generation.

**Parameters:**
- `lux`: High limit threshold in lux

##### `shutdown()`

Put the sensor into low-power shutdown mode.

##### `wakeup()`

Wake the sensor from shutdown mode (resume continuous mode).

##### `is_overflow()`

Check if the most recent reading resulted in overflow.

**Returns:** `bool` - True if overflow occurred

#### Properties

##### `manufacturer_id`

Get the manufacturer ID (should be `0x5449` for Texas Instruments).

##### `device_id`

Get the device ID (should be `0x3001`).

##### `config`

Get the current configuration register value.

## Constants

### I2C Addresses

- `OPT3001_ADDRESS_GND` = `0x44` (ADDR pin to GND)
- `OPT3001_ADDRESS_VDD` = `0x45` (ADDR pin to VDD)
- `OPT3001_ADDRESS_SDA` = `0x46` (ADDR pin to SDA)
- `OPT3001_ADDRESS_SCL` = `0x47` (ADDR pin to SCL)

### Conversion Modes

- `OPT3001_MODE_SHUTDOWN` - Shutdown mode
- `OPT3001_MODE_SINGLE_SHOT` - Single-shot mode
- `OPT3001_MODE_CONTINUOUS` - Continuous mode

### Conversion Times

- `OPT3001_CONVERSION_100MS` - 100ms conversion (faster)
- `OPT3001_CONVERSION_800MS` - 800ms conversion (more accurate, default)

## Light Level Reference

| Lux Range | Condition | Example |
|-----------|-----------|---------|
| 0.01 - 1 | Very Dark | Moonless night |
| 1 - 10 | Dark | Deep twilight |
| 10 - 50 | Dim | Twilight |
| 50 - 200 | Dark Indoors | Dimly lit room |
| 200 - 400 | Normal Indoor | Living room |
| 400 - 1,000 | Bright Indoor | Office lighting |
| 1,000 - 10,000 | Overcast Outdoor | Cloudy day |
| 10,000 - 50,000 | Full Daylight | Sunny day |
| 50,000 - 100,000 | Very Bright | Direct sunlight |

## Examples

The repository includes three example scripts:

1. **`example_simple.py`** - Simplest example for quick start
2. **`example_basic.py`** - Basic features with light level interpretation
3. **`example_advanced.py`** - Advanced features including:
   - Conversion time comparison
   - Single-shot mode
   - Threshold monitoring
   - Power management
   - Statistical analysis

## Technical Specifications

### OPT3001 Sensor Specifications

- **Measurement Range**: 0.01 lux to 83,000 lux
- **Resolution**: 23-bit effective
- **Accuracy**: ±20% (typical)
- **Supply Voltage**: 1.6V to 3.6V (module provides 3.3V regulation)
- **Supply Current**: 1.8 µA (active), 0.3 µA (shutdown)
- **Interface**: I2C (up to 400kHz)
- **Conversion Time**: 100ms or 800ms
- **Operating Temperature**: -40°C to 85°C

### Spectral Response

The OPT3001 spectral response is optimized to match the human eye's photopic response with excellent IR rejection, making it ideal for ambient light sensing applications where you want to replicate human perception of brightness.

## Troubleshooting

### Sensor Not Found

```
RuntimeError: Failed to find OPT3001! Manufacturer ID: 0x0000
```

**Solutions:**
- Check wiring connections (VCC, GND, SDA, SCL)
- Verify I2C address matches ADDR pin configuration
- Ensure 3.3V power supply is stable
- Try scanning I2C bus: `i2c.scan()`

### Incorrect Readings

**Solutions:**
- Ensure sensor lens is clean and unobstructed
- Check for overflow: `sensor.is_overflow()`
- Try different conversion times
- Verify stable power supply

### High Power Consumption

**Solutions:**
- Use single-shot mode instead of continuous
- Call `sensor.shutdown()` when not measuring
- Reduce measurement frequency

## License

MIT License

## Credits

Based on the Texas Instruments OPT3001 datasheet and reference designs.

## Related Resources

- [OPT3001 Datasheet](https://www.ti.com/product/OPT3001)
- [CircuitPython Documentation](https://docs.circuitpython.org/)
- [CJMCU-3001 Module Info](https://www.ti.com/lit/ds/symlink/opt3001.pdf)
