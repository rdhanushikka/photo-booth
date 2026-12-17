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
        self.previous = None
        self.grain = Image.effect_noise((WIDTH, HEIGHT), 4)
        self.refresh = 0

    def show_live(self, image):
        frame = self._render(image)
        pixels = np.frombuffer(frame, dtype=np.uint16).reshape(HEIGHT, WIDTH)
        if self.previous is None:
            self.send(frame)
            self.previous = pixels.copy()
            return

        # Count changed dots against the last pixels actually sent, in 16x16 tiles.
        changed = pixels != self.previous
        changed[self.live_rows:] = False
        counts = changed.reshape(HEIGHT // 16, 16, WIDTH // 16, 16).sum(axis=(1, 3))
        dirty = counts >= 8
        # Refresh one strip per frame so slow fades settle even below the threshold.
        dirty[self.refresh] = True
        self.refresh = (self.refresh + 1) % ((self.live_rows + 15) // 16)
        if dirty.sum() * 256 >= self.live_rows * WIDTH * 0.75:
            self.send(frame[:self.live_rows * WIDTH * 2], self.live_rows)
            self.previous[:self.live_rows] = pixels[:self.live_rows]
            return

        for row, mask in enumerate(dirty):
            y = row * 16
            end = min(y + 16, self.live_rows)
            edges = np.flatnonzero(np.diff(mask, prepend=False, append=False))
            for left, right in edges.reshape(-1, 2):
                x, stop = int(left) * 16, int(right) * 16
                block = pixels[y:end, x:stop]
                self.send(block.tobytes(), end - y, x=x, y=y, width=stop - x)
                self.previous[y:end, x:stop] = block

    def show(self, image):
        self.previous = None
        self.refresh = 0
        self.send(self._render(image))

    def _render(self, image):
        small = image.convert("L").resize((WIDTH // 2, HEIGHT // 2), Image.Resampling.BOX)
        small = ImageEnhance.Contrast(small).enhance(1.1)
        gray = small.resize((WIDTH, HEIGHT), Image.Resampling.NEAREST)
        frame = ImageChops.add(gray, self.grain, offset=-128)
        return monochrome(frame.tobytes())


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
