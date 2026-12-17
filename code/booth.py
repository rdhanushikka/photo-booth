"""Photo booth. Run on the Pi with:  python booth.py

Press the button: get ready, then three countdowns and three photos, then a printed strip.
Stop with Ctrl+C.

Try it without hardware:  python booth.py --fake-camera --no-printer --auto 1
"""
import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

import config
from hardware import Button, Camera, Printer, Screen
from strip import build_strip, font

W, H = config.SCREEN_WIDTH, config.SCREEN_HEIGHT
BANNER_HEIGHT = 46


def preview(photo, fast=False):
    if fast:
        small = ImageOps.fit(photo.convert("L"), (W // 2, H // 2), method=Image.Resampling.BILINEAR)
        img = small.resize((W, H), Image.Resampling.NEAREST).convert("RGB")
    else:
        img = ImageOps.fit(photo, (W, H)).convert("RGB")
    return ImageOps.mirror(img) if config.MIRROR_PREVIEW else img


def banner(img, text, size=28):
    d = ImageDraw.Draw(img)
    d.rectangle((0, H - BANNER_HEIGHT, W, H), fill=(0, 0, 0))
    d.text((W // 2, H - BANNER_HEIGHT // 2), text, font=font(size), fill=(255, 255, 255), anchor="mm")
    return img


def big_number(img, n):
    d = ImageDraw.Draw(img)
    d.ellipse((W // 2 - 70, H // 2 - 70, W // 2 + 70, H // 2 + 70), fill=(255, 255, 255), outline=(0, 0, 0), width=6)
    d.text((W // 2, H // 2), str(n), font=font(110), fill=(0, 0, 0), anchor="mm")
    return img


def message(line1, line2="", colour=(20, 30, 60)):
    img = Image.new("RGB", (W, H), colour)
    d = ImageDraw.Draw(img)
    d.text((W // 2, H // 2 - 24), line1, font=font(44), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, H // 2 + 34), line2, font=font(26), fill=(255, 255, 255), anchor="mm")
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake-camera", action="store_true", help="use a test pattern, no webcam needed")
    ap.add_argument("--no-printer", action="store_true", help="save strips but do not print")
    ap.add_argument("--spi", action="store_true", help="drive the Pi 5's 3.5 inch SPI panel directly")
    ap.add_argument("--touch", action="store_true", help="use the SPI touchscreen shutter")
    ap.add_argument("--remote", metavar="IP", help="accept signed presses from this button Pi")
    ap.add_argument("--auto", type=int, default=0, help="take this many strips without a button press, then stop")
    args = ap.parse_args()

    if args.touch and not args.spi:
        ap.error("--touch requires --spi")
    if args.spi:
        import tomllib
        pi_dir = Path(__file__).resolve().parents[1] / "pi"
        sys.path.insert(0, str(pi_dir))
        from camera import find_camera
        from display import panel
        from preview import SpiScreen

        settings = tomllib.loads((pi_dir / "booth.toml").read_text())
        config.MIRROR_PREVIEW = settings["preview"]["mirror"]
        if not args.fake_camera:
            device = settings["preview"]["device"]
            config.CAMERA_ID = find_camera() if device == "auto" else device
        with panel(**settings["display"]) as send_frame:
            screen = SpiScreen(send_frame, H - BANNER_HEIGHT)
            if args.touch:
                from touch import shutter
                with shutter(settings["display"]["rotation"]) as tapped:
                    run(args, screen, tapped)
            else:
                run(args, screen)
    else:
        run(args, Screen())


def run(args, screen, tapped=None):
    photo_dir = Path(config.PHOTO_DIR)
    photo_dir.mkdir(exist_ok=True)
    if args.spi and not args.fake_camera:
        from preview import LiveCamera
        camera = LiveCamera(config.CAMERA_ID, config.CAMERA_WIDTH, config.CAMERA_HEIGHT)
    else:
        camera = Camera(fake=args.fake_camera)
    remote = None
    if args.remote:
        from remote import Receiver
        remote = Receiver(args.remote)
    button = Button()
    printer = Printer("none" if args.no_printer else None)

    show_live = screen.show_live if args.spi else screen.show
    state, t0 = "LIVE", time.monotonic()
    was_pressed, photos, last, strips_done = False, [], None, 0
    print("Photo booth ready. Press the button.")
    try:
        while True:
            photo = camera.read()
            if photo is None:
                time.sleep(0.05)
                continue
            now = time.monotonic()
            elapsed = now - t0
            pressed = button.pressed()
            new_press = pressed and not was_pressed
            if tapped and tapped():
                new_press = True
            if remote and remote.poll(state == "LIVE"):
                new_press = True
            was_pressed = pressed
            if args.auto and state == "LIVE" and elapsed > 0.2:
                new_press = True

            if state == "LIVE":
                button.led(255 if int(elapsed * 1.5) % 2 else 40)       # slow "press me" pulse
                show_live(banner(preview(photo, fast=args.spi), "Press A for photos!"))
                if new_press:
                    print("Starting photo strip", flush=True)
                    photos, state, t0 = [], "READY", now
                else:
                    printer.keep_alive(now)

            elif state == "READY":
                button.led(255 if int(elapsed * 4) % 2 else 0)
                screen.show(message("Get ready!", f"{config.PHOTOS_PER_STRIP} photos coming up"))
                if elapsed >= config.READY_TIME:
                    state, t0 = "COUNTDOWN", now

            elif state == "COUNTDOWN":
                n = config.COUNTDOWN_TIME - int(elapsed)
                if n > 0:
                    button.led(255 if int(elapsed * (8 if n == 1 else 4)) % 2 else 0)
                    screen.show(banner(big_number(preview(photo), n), f"Photo {len(photos) + 1} of {config.PHOTOS_PER_STRIP}"))
                else:
                    if args.spi:
                        photo = photo.convert("L")
                    photos.append(photo)
                    last = preview(photo).convert("RGB")
                    photo.save(photo_dir / f"photo_{datetime.now():%Y%m%d_%H%M%S_%f}.jpg", quality=92)
                    button.led(255)
                    screen.show(Image.new("RGB", (W, H), (255, 255, 255)))
                    state, t0 = "FLASH", time.monotonic()

            elif state == "FLASH":
                if elapsed >= config.FLASH_TIME:
                    state, t0 = "REVIEW", now

            elif state == "REVIEW":
                button.led(0)
                screen.show(banner(last.copy(), "Nice one!"))
                if elapsed >= config.REVIEW_TIME:
                    if len(photos) < config.PHOTOS_PER_STRIP:
                        state, t0 = "COUNTDOWN", now
                    else:
                        strip = build_strip(photos)
                        strip.save(photo_dir / f"strip_{datetime.now():%Y%m%d_%H%M%S}.png")
                        print("Strip saved", flush=True)
                        printer.print_strip(strip)
                        state, t0 = "PRINTING", now

            elif state == "PRINTING":
                dots = "." * (1 + int(elapsed * 2) % 3)
                if printer.kind == "none":
                    screen.show(message("Photos saved!", "Ready for the next round"))
                else:
                    screen.show(message("Printing" + dots, "Grab your strip below"))
                if not printer.busy() and elapsed >= 2:
                    if printer.error:
                        screen.show(message("Printer is napping", "Your photos are saved!", (110, 40, 40)))
                        time.sleep(3)
                    strips_done += 1
                    if args.auto and strips_done >= args.auto:
                        break
                    state, t0 = "LIVE", time.monotonic()

            if not args.spi or state == "FLASH":
                time.sleep(0.03)
    except KeyboardInterrupt:
        print("\nPhoto booth stopped.")
    finally:
        if remote:
            remote.sock.close()
        camera.close()
        button.led(0)


if __name__ == "__main__":
    main()
