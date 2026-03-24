from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

from .exceptions import GP8403AddressError, GP8403NotFoundError


class OutputRange(IntEnum):
    VOLTAGE_5V = 0x00
    VOLTAGE_10V = 0x11


VALID_ADDRESSES = tuple(range(0x58, 0x60))
CURRENT_REG = 0x02
CHANNEL_0_REG = CURRENT_REG
CHANNEL_1_REG = CURRENT_REG << 1
RANGE_REG = 0x01
DAC_MAX_VALUE = 4095


@dataclass(frozen=True)
class ChannelState:
    millivolts: int
    raw_value: int


class GP8403:
    def __init__(self, *, bus: int, address: int | None = None) -> None:
        self._bus_number = bus
        self._address = address
        self._range = OutputRange.VOLTAGE_5V
        self._max_mv = 5000

        if self._address is not None and self._address not in VALID_ADDRESSES:
            raise GP8403AddressError(
                f"Invalid address 0x{self._address:02X}. Valid GP8403 addresses are 0x58-0x5F."
            )

    @property
    def address(self) -> int:
        if self._address is None:
            raise GP8403NotFoundError("GP8403 address has not been resolved yet.")
        return self._address

    @classmethod
    def scan(cls, *, bus: int) -> list[int]:
        found: list[int] = []
        with _open_bus(bus) as smbus:
            for address in VALID_ADDRESSES:
                try:
                    smbus.read_byte(address)
                except OSError:
                    continue
                found.append(address)
        return found

    def initialise(self) -> int:
        if self._address is None:
            matches = self.scan(bus=self._bus_number)
            if not matches:
                raise GP8403NotFoundError(
                    f"No GP8403 device found on I2C bus {self._bus_number}."
                )
            self._address = matches[0]

        with _open_bus(self._bus_number) as smbus:
            try:
                smbus.read_byte(self.address)
            except OSError as exc:
                raise GP8403NotFoundError(
                    f"GP8403 at 0x{self.address:02X} is not reachable on I2C bus {self._bus_number}."
                ) from exc
        return self.address

    def set_output_range(self, output_range: OutputRange) -> None:
        self._range = output_range
        self._max_mv = 10000 if output_range == OutputRange.VOLTAGE_10V else 5000
        with _open_bus(self._bus_number) as smbus:
            smbus.write_i2c_block_data(self.address, RANGE_REG, [int(output_range)])

    def set_voltage_mv(self, *, channel: int, millivolts: int) -> ChannelState:
        self._validate_channel(channel)
        clamped_mv = max(0, min(self._max_mv, int(millivolts)))
        raw_value = min(DAC_MAX_VALUE, int(clamped_mv * DAC_MAX_VALUE / self._max_mv))
        value = raw_value << 4
        data = [value & 0xFF, (value >> 8) & 0xFF]
        register = CHANNEL_0_REG if channel == 0 else CHANNEL_1_REG
        with _open_bus(self._bus_number) as smbus:
            smbus.write_i2c_block_data(self.address, register, data)
        return ChannelState(millivolts=clamped_mv, raw_value=raw_value)

    def set_percent(self, *, channel: int, percent: float) -> ChannelState:
        clamped_percent = max(0.0, min(100.0, float(percent)))
        millivolts = int(self._max_mv * (clamped_percent / 100.0))
        return self.set_voltage_mv(channel=channel, millivolts=millivolts)

    def set_both_percent(self, *, percent_channel_0: float, percent_channel_1: float) -> tuple[ChannelState, ChannelState]:
        state_0 = self.set_percent(channel=0, percent=percent_channel_0)
        state_1 = self.set_percent(channel=1, percent=percent_channel_1)
        return state_0, state_1

    def set_both_voltage_mv(self, *, channel_0_mv: int, channel_1_mv: int) -> tuple[ChannelState, ChannelState]:
        state_0 = self.set_voltage_mv(channel=0, millivolts=channel_0_mv)
        state_1 = self.set_voltage_mv(channel=1, millivolts=channel_1_mv)
        return state_0, state_1

    def _validate_channel(self, channel: int) -> None:
        if channel not in (0, 1):
            raise ValueError("GP8403 channel must be 0 or 1.")


def _open_bus(bus: int):
    try:
        from smbus2 import SMBus
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "smbus2 is required to use gp8403-python on Linux or Raspberry Pi."
        ) from exc
    return SMBus(bus)
