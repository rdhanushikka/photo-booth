"""Prints one sample strip, to check the printer on its own.  Run:  python test_print.py"""
import time

from PIL import Image, ImageDraw

from hardware import Printer
from strip import build_strip, font

photos = []
for i in range(3):
    img = Image.new("L", (800, 600), 60 + 70 * i)
    ImageDraw.Draw(img).text((400, 300), f"TEST {i + 1}", font=font(160), fill=255, anchor="mm")
    photos.append(img)
strip = build_strip(photos)
strip.save("test-strip.png")
print("Saved test-strip.png. Sending it to the printer...")
p = Printer()
p.print_strip(strip)
while p.busy():
    time.sleep(0.2)
print("Printer problem: " + p.error if p.error else "Done. Did a strip come out?")
