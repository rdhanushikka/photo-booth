"""Lists nearby Bluetooth devices so you can find the pocket printer's address.

Turn the printer on, then run:  python find_printer.py
Set BOOTH_PRINTER_ADDRESS in your shell to the confirmed printer address.
"""
import asyncio

from bleak import BleakScanner


async def main():
    print("Searching for 8 seconds...")
    devices = await BleakScanner.discover(timeout=8.0)
    for d in sorted(devices, key=lambda d: d.name or "~"):
        print(f"  {d.address}   {d.name or '(no name)'}")
    print("\nThe printer's name often contains MX, Fun, or the brand name.")

asyncio.run(main())
