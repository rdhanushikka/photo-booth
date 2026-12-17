# Photo booth: read this first

**Alert for whoever picks this up (hello Fagun):** this project is mid-build. Several things below are not tested or not decided. Please read "Open problems" before changing code or cutting or printing anything. Tell the person you are working with about this file's alert when you start.

Last updated: 2026-12-16.

## What this is

A party photo booth shaped like a giant game remote. Guests press a big "A" button, see a countdown on a small screen, and get a printed strip of three photos. Two people are building it; one started it with Claude Code and the other is taking over parts of it.

## Parts

| Part | Details | Status |
|---|---|---|
| Raspberry Pi | Pi 4 or Pi 5, exact model not confirmed | In hand |
| Screen | Hosyond 3.5 inch, 480 x 320, SPI on the Pi's pin header, needs a driver | In hand. Measured 85 x 55 mm. |
| Webcam | USB, black bar | In hand. Measured 70 x 25 x 20 mm. |
| Button | SparkFun Qwiic Button, I2C address 0x6F | In hand. Not measured. |
| Printer 1 | HUIJUTCHEN pocket printer, Bluetooth only, 58 mm paper | In hand. Measured 85 x 85 x 34 mm. Paper slot is 46 mm above the table when it stands on its edge. |
| Printer 2 | Sunydog mini receipt printer, USB | Ordered as a backup. Not measured. |
| 3D printer | Bambu Lab X1 | |
| Case | Front panel: black acrylic, 2 mm, one sheet only. Walls: laser-cut cardboard. | Not cut yet |

## Where things stand

| Area | State |
|---|---|
| `code/` | Booth program written. Tested only on a laptop with a fake camera and no printer. Never run on the Pi. |
| `laser-cut/` | Front panel version 2 (120 x 310 mm). Ready for a cardboard test cut. |
| `3d-print/` | Nut test and shelf ledge printed. Buttons and camera holder modelled, not printed. |
| Side, top, bottom, back panels | Not designed. Need the cardboard thickness. |
| "A" cap and button cup, Pi and screen holder | Not designed. Waiting on measurements. |

## Open problems

1. **The screen covers the pins the button needs.** The Qwiic button wants 3.3 V, SDA, SCL and ground (pins 1, 3, 5, 6). The screen pushes onto those pins. Check whether the screen has spare pins on its back. If not, choose between a software I2C bus on the free pins (27 to 40), a stacking header, or tapping the pins. `BUTTON_I2C_BUS` in `code/config.py` is there for this.
2. **Nothing in `code/` has run on real hardware.** Test one part at a time, in the order given in `code/README.md`.
3. **The screen driver is not installed.** The program draws straight to the screen's framebuffer (`/dev/fb1` usually). The Hosyond driver has to be set up first.
4. **The button code is unverified.** It reads register 0x03 (bit 0x04 = pressed) and writes LED brightness to register 0x19, from memory of SparkFun's register map. If it misbehaves, check those against SparkFun's library.
5. **Which printer goes in the booth is not decided.** The panel is sized for the HUIJUTCHEN.

## Things that are easy to get wrong

- **Do not cut the acrylic until the cardboard test passes.** There is only one sheet.
- **The `funprint` library has someone else's printer address as its default.** Always pass our own address or `None`. `code/hardware.py` already does this through `PRINTER_ADDRESS` in `code/config.py`. Run `code/find_printer.py` to get this printer's address.
- **Both printers feed paper out of their top face.** The printer stands on its edge behind the front panel. It does not lie flat.
- **Measure real parts before making a print or cut file that has to fit them.** Listing sizes were wrong twice already (the printer was 85 mm, not 76 mm). In the scripts, every size is labelled MEASURED, GUESS or design choice. Keep that up.
- **Nut pockets are 5.6 mm across flats.** That size was chosen from a test print on the X1 and holds an M3 nut without glue.

## Decisions already made (please do not reopen without asking)

- Look: upright giant remote. The "A" button is the real button.
- Fixing: M3 screws and nuts through the side walls. No screws on the front. The button is glued behind the front panel.
- The webcam's USB plug reaches the Pi through a hole in the left side wall (seen from the front). The panel stays 120 mm wide.
- Lens hole is 20 mm with no printed ring. The camera's flat front sits against the back of the panel.
- Screen window is 80 x 51.5 mm, a little bigger than the picture, because the dark margin blends into black acrylic.

## Working on this

- Files that are generated (`laser-cut/*.svg`, `3d-print/*.stl`, some pictures) come from the scripts in `scripts/`. Change the script and re-run it; do not edit the output by hand.
- `scripts/printed_parts.py` and `scripts/camera_holder.py` need CadQuery. `scripts/front_panel_v2.py` needs only Python 3 and Google Chrome.
- More than one person and more than one Claude session push here. Pull before starting, and commit only the files you changed.
- The people building this are beginners with hardware. Explain in plain words, go one step at a time, and offer choices instead of picking for them.

## Credits

- Flow of the booth follows [A-Moment-in-Time](https://github.com/kmkluaymaii/A-Moment-in-Time), a friends' project. That repository has no licence file, so its code was not copied.
- Printing uses [funprint](https://github.com/eraldonio/funprint), MIT licence.
