"""The four pieces of hardware: camera, screen, button, printer.

Each class also works with the part missing, so the booth can be tried one part at a time.
The overall flow follows our friends' project, A-Moment-in-Time
(https://github.com/kmkluaymaii/A-Moment-in-Time).
"""
import glob
import os
import select
import sys
import threading

import numpy as np
from PIL import Image

import config


# ----------------------------- camera -----------------------------
class Camera:
    def __init__(self, fake=False):
        self.cap = None
        self.n = 0
        if fake:
            return
        import cv2
        self.cv2 = cv2
        backend = cv2.CAP_V4L2 if sys.platform.startswith("linux") else cv2.CAP_ANY
        self.cap = cv2.VideoCapture(config.CAMERA_ID, backend)
        if backend == cv2.CAP_V4L2:
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        if not self.cap.isOpened():
            raise RuntimeError("Cannot open the webcam. Is it plugged in?")

    def read(self):
        """Returns a PIL image, or None if no frame was ready."""
        if self.cap is None:                      # fake camera: a moving test pattern
            self.n += 1
            x = np.linspace(0, 255, config.CAMERA_WIDTH, dtype=np.uint8)
            row = np.roll(x, self.n * 40)
            frame = np.stack([np.tile(row, (config.CAMERA_HEIGHT, 1))] * 3, axis=2)
            return Image.fromarray(frame)
        ok, frame = self.cap.read()
        if not ok:
            return None
        return Image.fromarray(self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB))

    def close(self):
        if self.cap is not None:
            self.cap.release()


# ----------------------------- screen -----------------------------
def find_small_screen():
    """Looks for the SPI screen's framebuffer (usually /dev/fb1; /dev/fb0 if HDMI is unused)."""
    if config.FRAMEBUFFER:
        return config.FRAMEBUFFER
    best = None
    for name_file in sorted(glob.glob("/sys/class/graphics/fb*/name")):
        dev = "/dev/" + name_file.split("/")[-2]
        name = open(name_file).read().strip().lower()
        if any(k in name for k in ("ili", "fb_", "mipi", "st77", "panel")):
            return dev
        best = best or dev
    return best


class Screen:
    """Draws PIL images straight onto the small screen. With no screen, saves screen-preview.png."""

    def __init__(self):
        self.dev = find_small_screen()
        self.bpp = 16
        if self.dev:
            try:
                fb = self.dev.split("/")[-1]
                self.bpp = int(open(f"/sys/class/graphics/{fb}/bits_per_pixel").read())
                w, h = open(f"/sys/class/graphics/{fb}/virtual_size").read().strip().split(",")
                self.fb_size = (int(w), int(h))
            except OSError:
                self.dev = None
        if not self.dev:
            print("No small screen found: writing screen-preview.png instead.")
        self.count = 0

    def show(self, img):
        img = img.convert("RGB")
        if config.SCREEN_ROTATE:
            img = img.rotate(config.SCREEN_ROTATE)
        if not self.dev:
            self.count += 1
            if self.count % 10 == 1:
                img.save("screen-preview.png")
            return
        if img.size != self.fb_size:
            img = img.resize(self.fb_size)
        a = np.asarray(img, dtype=np.uint16)
        if self.bpp == 16:                         # RGB565
            data = ((a[..., 0] >> 3) << 11 | (a[..., 1] >> 2) << 5 | (a[..., 2] >> 3)).astype("<u2").tobytes()
        else:                                      # 32-bit BGRA
            b = np.asarray(img, dtype=np.uint8)
            data = np.dstack([b[..., 2], b[..., 1], b[..., 0], np.full(b.shape[:2], 255, np.uint8)]).tobytes()
        with open(self.dev, "wb") as f:
            f.write(data)


# ----------------------------- button -----------------------------
REG_STATUS, REG_LED = 0x03, 0x19     # from SparkFun's Qwiic Button register map
BIT_PRESSED = 0x04


class Button:
    """SparkFun Qwiic Button over I2C. With no button found, the Enter key takes its place."""

    def __init__(self):
        self.bus = None
        self.led_now = None
        try:
            from smbus2 import SMBus
            self.bus = SMBus(config.BUTTON_I2C_BUS)
            if self.bus.read_byte_data(config.BUTTON_ADDRESS, 0x00) != 0x5D:
                raise ValueError("Unexpected Qwiic device ID")
            print("Qwiic button found.")
        except Exception as e:
            if self.bus is not None:
                self.bus.close()
            self.bus = None
            print(f"Qwiic button not found ({e}). Press Enter in this window to take photos.")

    def pressed(self):
        if self.bus is not None:
            try:
                return bool(self.bus.read_byte_data(config.BUTTON_ADDRESS, REG_STATUS) & BIT_PRESSED)
            except OSError:
                return False
        if sys.stdin and sys.stdin.isatty() and select.select([sys.stdin], [], [], 0)[0]:
            sys.stdin.readline()
            return True
        return False

    def led(self, brightness):
        """0 = off, 255 = full."""
        if self.bus is None or brightness == self.led_now:
            return
        try:
            self.bus.write_byte_data(config.BUTTON_ADDRESS, REG_LED, int(brightness))
            self.led_now = brightness
        except OSError:
            pass


# ----------------------------- printer -----------------------------
class Printer:
    """Prints a strip in the background so the screen keeps moving."""

    def __init__(self, kind=None):
        self.kind = kind or config.PRINTER_KIND
        self.thread = None
        self.error = None
        self.next_probe = 0
        self.probe = None
        self.online = None

    def keep_alive(self, now):
        if self.kind != "mxw01" or now < self.next_probe or self.busy():
            return
        if self.probe and self.probe.is_alive():
            return
        self.next_probe = now + 30
        self.probe = threading.Thread(target=self._check_status, daemon=True)
        self.probe.start()

    def _check_status(self):
        try:
            from mxw01 import check_status
            if not check_status(config.PRINTER_ADDRESS):
                return
            if not self.online:
                print("MXW01 keepalive connected", flush=True)
            self.online = True
        except Exception as exc:
            if self.online is not False:
                print("MXW01 keepalive unavailable, retrying:", exc, flush=True)
            self.online = False

    def busy(self):
        return self.thread is not None and self.thread.is_alive()

    def print_strip(self, strip):
        self.error = None
        if self.kind == "none":
            return
        self.thread = threading.Thread(target=self._run, args=(strip,), daemon=True)
        self.thread.start()

    def _run(self, strip):
        try:
            if self.kind == "mxw01":
                from mxw01 import print_image
                print_image(config.PRINTER_ADDRESS, strip)
            elif self.kind == "funprint":
                if not config.PRINTER_ADDRESS:
                    raise ValueError("Set BOOTH_PRINTER_ADDRESS to your printer's Bluetooth address")
                import asyncio
                from funprint import AsyncFunPrinter

                async def send():
                    async with AsyncFunPrinter(address=config.PRINTER_ADDRESS, auto_reset_adapter=False) as printer:
                        await printer.print_image(strip, feed=100)

                asyncio.run(send())
            elif self.kind == "escpos":
                from escpos.printer import Usb
                p = Usb(*config.ESCPOS_USB_IDS)
                p.image(strip.convert("1"))
                p.text("\n\n\n")
                p.close()
            else:
                raise ValueError(f"Unknown PRINTER_KIND {self.kind!r}")
        except Exception as e:                    # never let a printer problem stop the party
            self.error = str(e)
            print("Printer problem:", e)
