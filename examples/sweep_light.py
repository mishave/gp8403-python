from __future__ import annotations

import argparse
import time

from gp8403 import GP8403, OutputRange


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Sweep a GP8403 output from 0% to 100% in fixed steps.")
    parser.add_argument("--bus", type=int, default=1, help="Linux I2C bus number.")
    parser.add_argument("--address", type=lambda value: int(value, 0), default=0x5F, help="GP8403 I2C address.")
    parser.add_argument("--channel", type=int, choices=(0, 1), default=1, help="DAC channel to drive.")
    parser.add_argument("--step", type=int, default=5, help="Percentage step size.")
    parser.add_argument("--hold-seconds", type=float, default=2.0, help="Seconds to wait between steps.")
    parser.add_argument("--range", choices=("5v", "10v"), default="10v", help="Output range.")
    parser.add_argument("--return-to-zero", action="store_true", help="Set the channel back to 0%% at the end.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    dac = GP8403(bus=args.bus, address=args.address)
    resolved_address = dac.initialise()
    dac.set_output_range(OutputRange.VOLTAGE_10V if args.range == "10v" else OutputRange.VOLTAGE_5V)

    print(f"GP8403 ready on bus={args.bus} address=0x{resolved_address:02X} channel={args.channel}")
    for percent in range(0, 101, args.step):
        state = dac.set_percent(channel=args.channel, percent=percent)
        print(f"{percent:3d}% -> {state.millivolts:5d} mV (raw={state.raw_value:4d})")
        time.sleep(args.hold_seconds)

    if args.return_to_zero:
        state = dac.set_percent(channel=args.channel, percent=0)
        print(f"Reset -> {state.millivolts:5d} mV (raw={state.raw_value:4d})")


if __name__ == "__main__":
    main()
