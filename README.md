# gp8403-python

Small Linux and Raspberry Pi Python driver for the GP8403 dual-channel 12-bit I2C DAC.

This package is aimed at service-style Python applications running on Linux, not CircuitPython boards.

## Features

- Dual-channel GP8403 support
- 0-5V and 0-10V output range support
- `smbus2` backend for Raspberry Pi and Linux
- Optional I2C address probing
- Simple percentage and millivolt helpers

## Installation

```bash
pip install gp8403-python
```

## Usage

```python
from gp8403 import GP8403, OutputRange

dac = GP8403(bus=1, address=0x58)
dac.initialise()
dac.set_output_range(OutputRange.VOLTAGE_10V)
dac.set_voltage_mv(channel=0, millivolts=5000)
dac.set_percent(channel=1, percent=50)
```

## Notes

- Valid I2C addresses are `0x58` through `0x5F`.
- Percent values are mapped against the configured output range.
- The EEPROM/power-on store flow is intentionally not part of the initial release.

