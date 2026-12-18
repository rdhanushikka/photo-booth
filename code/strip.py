"""Builds the printed photo strip. Needs only Pillow, so it can be tested on any computer."""
from datetime import datetime
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import config

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",   # Raspberry Pi
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",      # Mac
    "/Library/Fonts/Arial Bold.ttf",
]


def font(size):
    for path in FONT_PATHS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def build_strip(photos, when=None):
    """photos: list of PIL images. Returns one tall greyscale image, PRINT_WIDTH wide."""
    when = when or datetime.now()
    w = config.PRINT_WIDTH
    margin, gap = 12, 12
    pw = w - 2 * margin
    ph = pw * 3 // 4                      # each photo is cropped to 4:3
    header, footer = 96, 64
    h = header + len(photos) * (ph + gap) + footer
    strip = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(strip)
    d.text((w // 2, 34), config.STRIP_TITLE, font=font(40), fill=0, anchor="mm")
    d.text((w // 2, 74), config.STRIP_SUBTITLE, font=font(26), fill=0, anchor="mm")
    y = header
    for p in photos:
        tile = ImageOps.fit(p.convert("L"), (pw, ph), method=Image.Resampling.LANCZOS)
        # Lift dark tones before dithering, keeping paper white and ink black.
        tile = tile.point(lambda v: v + 0.55 * v * (1 - v / 255) ** 2)
        tile = tile.filter(ImageFilter.UnsharpMask(radius=3, percent=50, threshold=4))
        strip.paste(tile, (margin, y))
        d.rectangle((margin, y, margin + pw - 1, y + ph - 1), outline=0, width=2)
        y += ph + gap
    d.text((w // 2, y + 22), when.strftime("%b %d, %Y  %I:%M %p"), font=font(20), fill=0, anchor="mm")
    return strip
