"""Local webcam preview. --check tests real frames without touching GPIO or SPI."""

import argparse
import subprocess
import time
import tomllib
from pathlib import Path
from threading import Condition, Thread

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance

from camera import find_camera, stream_command, gray_command
from display import FRAME_BYTES, HEIGHT, WIDTH, panel

# Ordered dots keep shadows stable. Each SPI pixel is strictly 0000 or FFFF.
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.uint8)
THRESHOLD = np.tile(BAYER * 16 + 8, (HEIGHT // 4, WIDTH // 4)).ravel()


def monochrome(pixels):
    white = np.frombuffer(pixels, dtype=np.uint8) >= THRESHOLD
    return (white.astype(np.uint16) * 65535).tobytes()


class SpiScreen:
    """Display the booth app's composed frames as full-screen black and white dots."""

    def __init__(self, send, live_rows=HEIGHT):
        self.send = send
        self.live_rows = live_rows
        self.live = False
        self.grains = [Image.effect_noise((WIDTH, HEIGHT), 4) for _ in range(9)]
        self.index = 0

    def show_live(self, image):
        self._draw(image, self.live_rows if self.live else HEIGHT)
        self.live = True

    def show(self, image):
        self.live = False
        self._draw(image, HEIGHT)

    def _draw(self, image, rows):
        small = image.convert("L").resize((WIDTH // 2, HEIGHT // 2), Image.Resampling.BOX)
        small = ImageEnhance.Contrast(small).enhance(1.1)
        gray = small.resize((WIDTH, HEIGHT), Image.Resampling.NEAREST)
        grain = self.grains[self.index]
        self.index = (self.index + 1) % len(self.grains)
        frame = ImageChops.add(gray, grain, offset=-128)
        self.send(monochrome(frame.tobytes()), rows)


def title(message):
    ips = subprocess.check_output(["hostname", "-I"], text=True).split()
    ip = next((addr for addr in ips if ":" not in addr), "Starting network")
    print(message, ip, flush=True)
    image = Image.new("1", (WIDTH // 3, HEIGHT // 3))
    draw = ImageDraw.Draw(image)
    for y, line in [(35, message), (56, ip)]:
        draw.text(((image.width - draw.textlength(line)) // 2, y), line, fill=255)
    pixels = image.resize((WIDTH, HEIGHT), Image.Resampling.NEAREST).convert("L").tobytes()
    return monochrome(pixels)


def frames(command, size=WIDTH * HEIGHT):
    # Always read the newest frame, even if an SPI transfer takes longer than a frame.
    changed = Condition()
    latest = None
    with subprocess.Popen(command, stdout=subprocess.PIPE) as camera:
        def read():
            nonlocal latest
            while True:
                frame = camera.stdout.read(size)
                with changed:
                    latest = frame
                    changed.notify()
                if len(frame) != size:
                    return

        reader = Thread(target=read, daemon=True)
        reader.start()
        try:
            while True:
                with changed:
                    if not changed.wait_for(lambda: latest is not None, timeout=10):
                        raise RuntimeError("No webcam image for 10 seconds")
                    frame, latest = latest, None
                if len(frame) != size:
                    raise RuntimeError("Webcam stream ended")
                yield frame
        finally:
            camera.terminate()
            reader.join(timeout=2)
            if reader.is_alive():
                camera.kill()
                reader.join()


class LiveCamera:
    def __init__(self, device, width, height):
        self.size = width, height
        self.stream = frames(gray_command(device, width, height), width * height)

    def read(self):
        return Image.frombytes("L", self.size, next(self.stream))

    def close(self):
        self.stream.close()


def main(check):
    config = tomllib.loads(Path(__file__).with_name("booth.toml").read_text())
    settings = config["preview"]
    device = settings["device"]
    if device == "auto":
        device = find_camera()
    print("Webcam", device, flush=True)
    command = stream_command(device, WIDTH, HEIGHT, settings["fps"], settings["mirror"])
    if check:
        assert len(title("CAMERA CHECK")) == FRAME_BYTES
        for count, frame in enumerate(frames(command), 1):
            if count == 12:
                print(f"Camera OK: {count} frames, {len(monochrome(frame))} bytes each. Display not accessed.")
                return
    with panel(**config["display"]) as show:
        show(title("PHOTO BOOTH"))
        time.sleep(3)
        for count, frame in enumerate(frames(command), 1):
            show(monochrome(frame))
            if count == 1:
                started = time.monotonic()
                print("First webcam frame sent to SPI0 CE0", flush=True)
            elif count == 61:
                print(f"Preview delivered {60 / (time.monotonic() - started):.1f} updates/s to SPI", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
