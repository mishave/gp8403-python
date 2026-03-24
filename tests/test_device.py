from gp8403.device import GP8403, OutputRange


def test_percent_is_clamped_and_scaled() -> None:
    device = GP8403(bus=1, address=0x58)
    device._address = 0x58  # noqa: SLF001
    device._max_mv = 10000  # noqa: SLF001

    called: dict[str, int] = {}

    def fake_set_voltage_mv(*, channel: int, millivolts: int):
        called["channel"] = channel
        called["millivolts"] = millivolts
        return millivolts

    device.set_voltage_mv = fake_set_voltage_mv  # type: ignore[method-assign]

    result = device.set_percent(channel=1, percent=150)

    assert result == 10000
    assert called == {"channel": 1, "millivolts": 10000}


def test_range_sets_expected_max_mv() -> None:
    device = GP8403(bus=1, address=0x58)
    assert device._range == OutputRange.VOLTAGE_5V  # noqa: SLF001
    assert device._max_mv == 5000  # noqa: SLF001
