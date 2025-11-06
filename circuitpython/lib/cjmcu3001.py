"""
CircuitPython driver for CJMCU-3001 (OPT3001) Ambient Light Sensor

The CJMCU-3001 module contains the Texas Instruments OPT3001 digital ambient
light sensor (ALS) that measures the intensity of visible light. The sensor
has a spectral response that closely matches the human eye and includes
significant infrared rejection.

Features:
- Measures light intensity in lux
- I2C interface
- Automatic full-scale range selection
- 23-bit effective dynamic range
- Low power consumption

Author: CircuitPython Community
License: MIT
"""

import time
from micropython import const

# I2C Addresses (depending on ADDR pin configuration)
OPT3001_ADDRESS_GND = const(0x44)  # ADDR pin connected to GND
OPT3001_ADDRESS_VDD = const(0x45)  # ADDR pin connected to VDD
OPT3001_ADDRESS_SDA = const(0x46)  # ADDR pin connected to SDA
OPT3001_ADDRESS_SCL = const(0x47)  # ADDR pin connected to SCL

# Register Addresses
OPT3001_REG_RESULT = const(0x00)
OPT3001_REG_CONFIG = const(0x01)
OPT3001_REG_LOW_LIMIT = const(0x02)
OPT3001_REG_HIGH_LIMIT = const(0x03)
OPT3001_REG_MANUFACTURER_ID = const(0x7E)
OPT3001_REG_DEVICE_ID = const(0x7F)

# Configuration Register Bits
OPT3001_CONFIG_RN_MASK = const(0x0F00)  # Range number mask
OPT3001_CONFIG_CT_BIT = const(0x0800)   # Conversion time bit
OPT3001_CONFIG_M_MASK = const(0x0600)   # Mode of conversion mask
OPT3001_CONFIG_OVF_BIT = const(0x0100)  # Overflow flag
OPT3001_CONFIG_CRF_BIT = const(0x0080)  # Conversion ready flag
OPT3001_CONFIG_FH_BIT = const(0x0040)   # Flag high field
OPT3001_CONFIG_FL_BIT = const(0x0020)   # Flag low field
OPT3001_CONFIG_L_BIT = const(0x0010)    # Latch field
OPT3001_CONFIG_POL_BIT = const(0x0008)  # Polarity field
OPT3001_CONFIG_ME_BIT = const(0x0004)   # Mask exponent field
OPT3001_CONFIG_FC_MASK = const(0x0003)  # Fault count field

# Conversion Modes
OPT3001_MODE_SHUTDOWN = const(0x0000)
OPT3001_MODE_SINGLE_SHOT = const(0x0200)
OPT3001_MODE_CONTINUOUS = const(0x0600)  # Default: continuous conversions

# Conversion Time
OPT3001_CONVERSION_100MS = const(0x0000)  # 100ms conversion time
OPT3001_CONVERSION_800MS = const(0x0800)  # 800ms conversion time (default)

# Expected ID values
OPT3001_MANUFACTURER_ID = const(0x5449)  # "TI" in ASCII
OPT3001_DEVICE_ID = const(0x3001)


class CJMCU3001:
    """
    Driver for the CJMCU-3001 Ambient Light Sensor (OPT3001)

    :param i2c: The I2C bus the sensor is connected to
    :param address: The I2C address of the sensor (default: 0x44)

    Example:
        >>> import board
        >>> import busio
        >>> from cjmcu3001 import CJMCU3001
        >>> i2c = busio.I2C(board.SCL, board.SDA)
        >>> sensor = CJMCU3001(i2c)
        >>> lux = sensor.read_lux()
        >>> print(f"Light intensity: {lux:.2f} lux")
    """

    def __init__(self, i2c, address=OPT3001_ADDRESS_GND):
        self.i2c = i2c
        self.address = address
        self._buffer = bytearray(3)

        # Verify device by checking manufacturer and device IDs
        mfg_id = self._read_register(OPT3001_REG_MANUFACTURER_ID)
        dev_id = self._read_register(OPT3001_REG_DEVICE_ID)

        if mfg_id != OPT3001_MANUFACTURER_ID:
            raise RuntimeError(
                f"Failed to find OPT3001! Manufacturer ID: 0x{mfg_id:04X} "
                f"(expected 0x{OPT3001_MANUFACTURER_ID:04X})"
            )

        if dev_id != OPT3001_DEVICE_ID:
            raise RuntimeError(
                f"Failed to find OPT3001! Device ID: 0x{dev_id:04X} "
                f"(expected 0x{OPT3001_DEVICE_ID:04X})"
            )

        # Initialize the sensor with default configuration
        self._initialize()

    def _write_register(self, register, value):
        """Write a 16-bit value to a register"""
        self._buffer[0] = register
        self._buffer[1] = (value >> 8) & 0xFF  # High byte
        self._buffer[2] = value & 0xFF          # Low byte

        while not self.i2c.try_lock():
            pass
        try:
            self.i2c.writeto(self.address, self._buffer)
        finally:
            self.i2c.unlock()

    def _read_register(self, register):
        """Read a 16-bit value from a register"""
        self._buffer[0] = register

        while not self.i2c.try_lock():
            pass
        try:
            self.i2c.writeto(self.address, self._buffer, end=1)
            self.i2c.readfrom_into(self.address, self._buffer, start=1)
        finally:
            self.i2c.unlock()

        return (self._buffer[1] << 8) | self._buffer[2]

    def _initialize(self):
        """Initialize the sensor with default configuration"""
        # Configure for continuous conversion mode with 800ms conversion time
        # Automatic full-scale range selection
        config = (OPT3001_MODE_CONTINUOUS |
                 OPT3001_CONVERSION_800MS |
                 0x0C00)  # Automatic full-scale range

        self._write_register(OPT3001_REG_CONFIG, config)

        # Wait for first conversion to complete
        time.sleep(0.85)  # Wait slightly longer than conversion time

    def _wait_for_conversion(self):
        """Wait for conversion to complete"""
        timeout = 100  # 100 iterations max
        count = 0

        while count < timeout:
            config = self._read_register(OPT3001_REG_CONFIG)
            if config & OPT3001_CONFIG_CRF_BIT:  # Check conversion ready flag
                return True
            time.sleep(0.01)
            count += 1

        return False

    def read_raw(self):
        """
        Read raw sensor data

        :return: Tuple of (exponent, mantissa) from the result register
        """
        # Wait for conversion to be ready
        if not self._wait_for_conversion():
            raise RuntimeError("Timeout waiting for conversion")

        # Read the result register
        result = self._read_register(OPT3001_REG_RESULT)

        # Extract exponent (bits 15-12) and mantissa (bits 11-0)
        exponent = (result >> 12) & 0x0F
        mantissa = result & 0x0FFF

        return exponent, mantissa

    def read_lux(self):
        """
        Read light intensity in lux

        The OPT3001 returns measurements as a 4-bit exponent and 12-bit mantissa.
        The lux value is calculated as: mantissa * 2^exponent * 0.01

        :return: Light intensity in lux as a float
        """
        exponent, mantissa = self.read_raw()

        # Calculate lux: mantissa * 2^exponent * 0.01
        lux = mantissa * (1 << exponent) * 0.01

        return lux

    def read(self):
        """
        Alias for read_lux() for convenience

        :return: Light intensity in lux as a float
        """
        return self.read_lux()

    def set_conversion_time(self, conversion_time):
        """
        Set the conversion time for measurements

        :param conversion_time: Either OPT3001_CONVERSION_100MS or OPT3001_CONVERSION_800MS

        100ms provides faster updates but lower accuracy
        800ms provides higher accuracy but slower updates
        """
        config = self._read_register(OPT3001_REG_CONFIG)

        # Clear conversion time bit and set new value
        config = (config & ~OPT3001_CONFIG_CT_BIT) | conversion_time

        self._write_register(OPT3001_REG_CONFIG, config)

        # Wait for settings to take effect
        time.sleep(0.01)

    def set_mode(self, mode):
        """
        Set the conversion mode

        :param mode: One of:
            - OPT3001_MODE_SHUTDOWN: Low power mode
            - OPT3001_MODE_SINGLE_SHOT: Single measurement then shutdown
            - OPT3001_MODE_CONTINUOUS: Continuous measurements (default)
        """
        config = self._read_register(OPT3001_REG_CONFIG)

        # Clear mode bits and set new mode
        config = (config & ~OPT3001_CONFIG_M_MASK) | mode

        self._write_register(OPT3001_REG_CONFIG, config)

        # Wait for settings to take effect
        time.sleep(0.01)

    def set_low_limit(self, lux):
        """
        Set the low limit for interrupt generation

        :param lux: Low limit threshold in lux
        """
        # Convert lux to exponent and mantissa format
        exponent, mantissa = self._lux_to_raw(lux)
        limit = (exponent << 12) | mantissa
        self._write_register(OPT3001_REG_LOW_LIMIT, limit)

    def set_high_limit(self, lux):
        """
        Set the high limit for interrupt generation

        :param lux: High limit threshold in lux
        """
        # Convert lux to exponent and mantissa format
        exponent, mantissa = self._lux_to_raw(lux)
        limit = (exponent << 12) | mantissa
        self._write_register(OPT3001_REG_HIGH_LIMIT, limit)

    def _lux_to_raw(self, lux):
        """
        Convert lux value to exponent and mantissa format

        :param lux: Lux value to convert
        :return: Tuple of (exponent, mantissa)
        """
        # Find appropriate exponent
        exponent = 0
        mantissa = int(lux / 0.01)

        while mantissa > 4095 and exponent < 15:
            exponent += 1
            mantissa = int(lux / (0.01 * (1 << exponent)))

        mantissa = min(mantissa, 4095)  # Ensure mantissa fits in 12 bits

        return exponent, mantissa

    def shutdown(self):
        """Put the sensor into low-power shutdown mode"""
        self.set_mode(OPT3001_MODE_SHUTDOWN)

    def wakeup(self):
        """Wake the sensor from shutdown mode (resume continuous mode)"""
        self.set_mode(OPT3001_MODE_CONTINUOUS)

    def is_overflow(self):
        """
        Check if the most recent reading resulted in overflow

        :return: True if overflow occurred, False otherwise
        """
        config = self._read_register(OPT3001_REG_CONFIG)
        return bool(config & OPT3001_CONFIG_OVF_BIT)

    @property
    def manufacturer_id(self):
        """Get the manufacturer ID (should be 0x5449 for TI)"""
        return self._read_register(OPT3001_REG_MANUFACTURER_ID)

    @property
    def device_id(self):
        """Get the device ID (should be 0x3001)"""
        return self._read_register(OPT3001_REG_DEVICE_ID)

    @property
    def config(self):
        """Get the current configuration register value"""
        return self._read_register(OPT3001_REG_CONFIG)
