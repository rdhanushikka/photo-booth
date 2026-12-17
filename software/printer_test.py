"""Printer test for the photo booth.

Three commands:

    python printer_test.py scan         list Bluetooth devices nearby (to find the printer)
    python printer_test.py bluetooth    print a test strip on the HUIJUTCHEN pocket printer
    python printer_test.py usb          print a test strip on a USB receipt printer (Sunydog)

Add a picture of your own with  --image some-photo.jpg
The test strip is also saved next to this file as test-strip.png, so you can see what was sent.
"""
import argparse
import asyncio
import datetime
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
PRINT_WIDTH = 384          # dots across: both printers print 48 mm wide at 8 dots per mm
PRINTER_NAME_HINTS = ("MX", "Fun", "MXW", "HUIJU", "Print")


def _font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",      # Raspberry Pi
                 "/System/Library/Fonts/Supplemental/Arial Bold.ttf",          # Mac
                 "/Library/Fonts/Arial Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_test_strip(photo_path=None):
    """Build a black-and-white strip, PRINT_WIDTH dots wide."""
    w = PRINT_WIDTH
    parts = []

    head = Image.new("L", (w, 150), 255)
    d = ImageDraw.Draw(head)
    d.rectangle([4, 4, w - 5, 145], outline=0, width=4)
    d.text((w // 2, 48), "PHOTO BOOTH", font=_font(40), fill=0, anchor="mm")
    d.text((w // 2, 104), "printer test", font=_font(28), fill=0, anchor="mm")
    parts.append(head)

    if photo_path:
        photo = ImageOps.exif_transpose(Image.open(photo_path)).convert("L")
        photo = photo.resize((w, max(1, round(photo.height * w / photo.width))), Image.LANCZOS)
        parts.append(photo)
    else:
        # grey steps and thin lines: shows how well the printer handles shades and detail
        steps = Image.new("L", (w, 90), 255)
        d = ImageDraw.Draw(steps)
        for i in range(8):
            d.rectangle([i * w // 8, 0, (i + 1) * w // 8, 60], fill=int(255 * i / 7))
        for x in range(0, w, 6):
            d.line([x, 66, x, 88], fill=0, width=1)
        parts.append(steps)

    foot = Image.new("L", (w, 70), 255)
    ImageDraw.Draw(foot).text((w // 2, 35), datetime.datetime.now().strftime("%b %d %Y  %H:%M"),
                              font=_font(24), fill=0, anchor="mm")
    parts.append(foot)

    strip = Image.new("L", (w, sum(p.height for p in parts)), 255)
    y = 0
    for p in parts:
        strip.paste(p, (0, y))
        y += p.height
    out = os.path.join(HERE, "test-strip.png")
    strip.save(out)
    return out


def cmd_scan(_args):
    try:
        from bleak import BleakScanner
    except ImportError:
        sys.exit("The 'bleak' package is missing. Run:  pip install -r requirements.txt")

    async def scan():
        print("Looking for Bluetooth devices for 8 seconds. Make sure the printer is switched on.")
        return await BleakScanner.discover(timeout=8.0)

    devices = sorted(asyncio.run(scan()), key=lambda d: d.name or "~")
    if not devices:
        print("No devices found. Is Bluetooth on, and is this program allowed to use it?")
        return
    for d in devices:
        likely = d.name and any(h.lower() in d.name.lower() for h in PRINTER_NAME_HINTS)
        print(f"{d.name or '(no name)':28s} {d.address}{'   <-- probably the printer' if likely else ''}")
    print("\nUse the address of the printer like this:")
    print("    python printer_test.py bluetooth --address THE-ADDRESS")


def cmd_bluetooth(args):
    try:
        from funprint import FunPrinter
    except ImportError:
        sys.exit("The 'funprint' package is missing. Run:  pip install -r requirements.txt")
    strip = make_test_strip(args.image)
    print(f"Test strip saved as {strip}")
    print("Connecting to the printer over Bluetooth. Close the Fun Print phone app first, or it keeps the printer to itself.")
    # address=None lets the library search for a printer by its name
    FunPrinter(address=args.address).print_image(strip, feed=80)
    print("Sent. A strip should be coming out.")


def cmd_usb(args):
    try:
        import usb.core
        from escpos.printer import Usb
    except ImportError:
        sys.exit("The 'python-escpos' package is missing. Run:  pip install -r requirements.txt")

    def is_printer(dev):          # USB device class 7 means "printer"
        try:
            return any(intf.bInterfaceClass == 7 for cfg in dev for intf in cfg)
        except Exception:
            return False

    if args.vendor and args.product:
        vid, pid = int(args.vendor, 16), int(args.product, 16)
    else:
        found = [d for d in usb.core.find(find_all=True) if is_printer(d)]
        if not found:
            sys.exit("No USB printer found. Check the cable and that the printer is switched on.\n"
                     "On a Raspberry Pi, 'lsusb' lists what is plugged in.")
        vid, pid = found[0].idVendor, found[0].idProduct
        print(f"Found a USB printer: vendor {vid:04x}, product {pid:04x}")
    strip = make_test_strip(args.image)
    print(f"Test strip saved as {strip}")
    p = Usb(vid, pid)
    p.image(strip)
    p.text("\n\n\n")
    p.close()
    print("Sent. A strip should be coming out.")


def main():
    ap = argparse.ArgumentParser(description="Print a test strip on the photo booth printer.")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("scan", help="list Bluetooth devices nearby").set_defaults(func=cmd_scan)
    b = sub.add_parser("bluetooth", help="print over Bluetooth (HUIJUTCHEN pocket printer)")
    b.add_argument("--address", help="the printer's Bluetooth address, from 'scan'. Leave out to search by name.")
    b.add_argument("--image", help="a photo to print in the middle of the strip")
    b.set_defaults(func=cmd_bluetooth)
    u = sub.add_parser("usb", help="print over a USB cable (Sunydog receipt printer)")
    u.add_argument("--vendor", help="USB vendor number in hex, for example 0416 (leave out to search)")
    u.add_argument("--product", help="USB product number in hex, for example 5011")
    u.add_argument("--image", help="a photo to print in the middle of the strip")
    u.set_defaults(func=cmd_usb)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
