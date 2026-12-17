"""MPI3501-style 480x320 panel on SPI0 CE0, with a 16-bit parallel bridge."""

import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

import lgpio
import spidev

WIDTH, HEIGHT = 480, 320
FRAME_BYTES = WIDTH * HEIGHT * 2
DC, RESET = 24, 25


def open_header():
    for path in sorted(Path("/dev").glob("gpiochip[0-9]*")):
        chip = lgpio.gpiochip_open(int(path.name.removeprefix("gpiochip")))
        if lgpio.gpio_get_chip_info(chip)[3] == "pinctrl-rp1":
            return chip
        lgpio.gpiochip_close(chip)
    raise RuntimeError("Raspberry Pi 5 RP1 GPIO controller unavailable")


@contextmanager
def panel(rotation, spi_hz):
    if rotation not in (0, 180) or not 1_000_000 <= spi_hz <= 32_000_000:
        raise ValueError("Use 0 or 180 degrees and 1–32 MHz for this display")
    chip = open_header()
    spi = spidev.SpiDev()

    def command(code, params=b""):
        spi.max_speed_hz = min(spi_hz, 8_000_000)
        lgpio.gpio_write(chip, DC, 0)
        spi.writebytes([0, code])
        lgpio.gpio_write(chip, DC, 1)
        if params:
            spi.writebytes([byte for value in params for byte in (0, value)])

    pending = None

    def finish():
        nonlocal pending
        if pending is not None:
            pending.result()
            pending = None

    def show(frame, rows=HEIGHT, *, x=0, y=0, width=WIDTH):
        nonlocal pending
        finish()
        if not (0 <= x < x + width <= WIDTH and 0 <= y < y + rows <= HEIGHT):
            raise ValueError("Window outside display")
        if len(frame) != rows * width * 2:
            raise ValueError("Pixel data does not match display window")
        command(0x2A, (*divmod(x, 256), *divmod(x + width - 1, 256)))
        command(0x2B, (*divmod(y, 256), *divmod(y + rows - 1, 256)))
        command(0x2C)
        spi.max_speed_hz = spi_hz
        pixels = memoryview(frame)
        if rows == HEIGHT or len(pixels) <= 65536:
            spi.writebytes2(pixels)
        else:
            # Overlap the final 64 KiB (~21 ms at 25 MHz) with preparing the next frame.
            spi.writebytes2(pixels[:-65536])
            pending = writer.submit(spi.writebytes2, pixels[-65536:])

    try:
        spi.open(0, 0)
        spi.mode = 0
        lgpio.gpio_claim_output(chip, DC, 1)
        lgpio.gpio_claim_output(chip, RESET, 1)
        time.sleep(0.12)
        lgpio.gpio_write(chip, RESET, 0)
        time.sleep(0.02)
        lgpio.gpio_write(chip, RESET, 1)
        time.sleep(0.12)
        command(0x01)
        time.sleep(0.15)
        command(0xB0)
        command(0x11)
        time.sleep(0.25)
        command(0x3A, [0x55])
        command(0xC2, [0x44])
        command(0xC5, bytes(4))
        command(0xE0, bytes.fromhex("0f 1f 1c 0c 0f 08 48 98 37 0a 13 04 11 0d 00"))
        for register in (0xE1, 0xE2):
            command(register, bytes.fromhex("0f 32 2e 0b 0d 05 47 75 37 06 10 03 24 20 00"))
        command(0x29)
        time.sleep(0.10)
        command(0x36, [0xE8 if rotation == 0 else 0x28])
        with ThreadPoolExecutor(max_workers=1) as writer:
            try:
                yield show
            finally:
                finish()
    finally:
        spi.close()
        lgpio.gpiochip_close(chip)
