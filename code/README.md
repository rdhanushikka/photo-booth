# Booth program

Runs on the Raspberry Pi. Press the button, get three countdowns and three photos, then a printed strip.

![Screens](../pictures/example-screens.png)

## What plugs into what

| Part | Connects to | How |
|---|---|---|
| Webcam | Pi | USB socket |
| 3.5 inch screen | Pi | Pushes onto the Pi's pin header |
| HUIJUTCHEN pocket printer | Pi | Bluetooth, no wire (it needs charging by USB) |
| Qwiic button | Pi | Four wires, see below |

Qwiic button wires:

| Wire | Pi pin |
|---|---|
| Red (3.3 V) | Pin 1 |
| Blue (SDA) | Pin 3 |
| Yellow (SCL) | Pin 5 |
| Black (ground) | Pin 6 |

**Open problem:** the screen pushes onto the same pins. If the screen has no spare pins on its back for these four wires, the button needs another route. Not solved yet.

## Files

| File | What it does |
|---|---|
| `config.py` | All the settings: party name, countdown length, which printer |
| `booth.py` | The booth itself |
| `hardware.py` | Camera, screen, button and printer |
| `strip.py` | Lays out the printed strip |
| `find_printer.py` | Finds the pocket printer's Bluetooth address |
| `test_print.py` | Prints one sample strip |

## Setting up the Pi

For the Pi 5 with the Hosyond display, use [the Pi setup script](../pi/README.md).
It supports a direct SPI screen with `booth.py --spi`. The original framebuffer setup follows.

```bash
sudo raspi-config nonint do_i2c 0
```

```bash
python3 -m venv ~/booth-venv
```

```bash
~/booth-venv/bin/pip install -r requirements.txt
```

## Trying it one part at a time

Each of these works with the other parts missing.

1. Program only, no hardware: `~/booth-venv/bin/python booth.py --fake-camera --no-printer --auto 1`
2. Add the webcam: `~/booth-venv/bin/python booth.py --no-printer` and press Enter to take photos
3. Run `~/booth-venv/bin/python find_printer.py`. Confirm the printer by switching it off and on between scans. Run `export BOOTH_PRINTER_ADDRESS='your-printer-address'` with its actual address, then `~/booth-venv/bin/python test_print.py` in the same shell.
4. Everything: `~/booth-venv/bin/python booth.py`

Photos and strips are saved in `captured_photos`, even if the printer fails.

## What has and has not been tested

- Tested on a laptop: the whole press-to-strip sequence with a fake camera and no printer, the strip layout, and the screen's colour conversion.
- The Pi 5 preview service has driven the real USB webcam and 3.5-inch screen. The full button-to-print sequence still needs a hardware test.

## Credits

- The flow (live view, get ready, countdown, flash, review) follows our friends' project, [A-Moment-in-Time](https://github.com/kmkluaymaii/A-Moment-in-Time).
- Bluetooth printing uses [funprint](https://github.com/eraldonio/funprint) (MIT licence).
