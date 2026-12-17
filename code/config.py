"""Settings for the photo booth. Change values here, not in the other files."""

import os
from pathlib import Path

# --- the party ---
STRIP_TITLE = "WII SPORTS"
STRIP_SUBTITLE = "BATTLE ROYALE"
PHOTOS_PER_STRIP = 3

# --- timing, in seconds ---
READY_TIME = 1.5        # "Get ready!" screen after the button is pressed
COUNTDOWN_TIME = 3      # 3 .. 2 .. 1 before each photo
FLASH_TIME = 0.25       # white flash when a photo is taken
REVIEW_TIME = 1.5       # how long each photo stays on screen

# --- camera ---
CAMERA_ID = 0           # 0 = first USB webcam
CAMERA_WIDTH, CAMERA_HEIGHT = 1280, 720
MIRROR_PREVIEW = True   # the screen acts like a mirror; printed photos are not mirrored

# --- screen (Hosyond 3.5 inch, 480 x 320) ---
SCREEN_WIDTH, SCREEN_HEIGHT = 480, 320
SCREEN_ROTATE = 0       # 0 or 180, if the picture is upside down
FRAMEBUFFER = None      # None = find the small screen automatically, or e.g. "/dev/fb1"

# --- Qwiic button ---
BUTTON_I2C_BUS = 1      # 1 = the Pi's normal I2C pins (pin 3 SDA, pin 5 SCL)
BUTTON_ADDRESS = 0x6F   # SparkFun Qwiic Button default

# --- printer ---
PRINTER_KIND = "funprint"   # "funprint" = HUIJUTCHEN pocket printer over Bluetooth
                            # "escpos"   = Sunydog receipt printer over USB
                            # "none"     = do not print, only save the strips
PRINTER_ADDRESS = os.environ.get("BOOTH_PRINTER_ADDRESS") or None
MXW01_FILE = Path.home() / ".config/photo-booth/mxw01"
if PRINTER_KIND == "funprint" and not PRINTER_ADDRESS and MXW01_FILE.is_file():
    PRINTER_KIND = "mxw01"
    PRINTER_ADDRESS = MXW01_FILE.read_text().strip()
PRINT_WIDTH = 384           # dots across 58 mm paper (both printers)
ESCPOS_USB_IDS = (0x0416, 0x5011)   # GUESS for the Sunydog; check with `lsusb`

# --- where photos and strips are saved ---
PHOTO_DIR = "captured_photos"
