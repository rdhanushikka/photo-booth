"""XPT2046 on the Hosyond panel, using SPI0 CE1 alongside the display."""

from contextlib import contextmanager
from threading import Event, Thread

import spidev


@contextmanager
def shutter(rotation):
    spi = spidev.SpiDev()
    spi.open(0, 1)
    spi.max_speed_hz = 500_000
    stopped, tapped = Event(), Event()

    def read(command):
        _, high, low = spi.xfer2([command, 0, 0])
        return (high << 8 | low) >> 3

    def poll():
        armed, released = True, 0
        while not stopped.wait(0.012):
            if read(0xB0) < 60:
                released += 1
                if released >= 5:
                    armed = True
                continue
            released = 0
            if armed:
                vertical, horizontal = read(0xD0), read(0x90)
                if rotation == 180:
                    vertical = 4095 - vertical
                if 100 < vertical < 1160 and 1050 < horizontal < 3050 and read(0xB0) >= 60:
                    tapped.set()
                    armed = False

    def consume():
        if not tapped.is_set():
            return False
        tapped.clear()
        return True

    thread = Thread(target=poll, daemon=True)
    thread.start()
    try:
        yield consume
    finally:
        stopped.set()
        thread.join()
        spi.close()
