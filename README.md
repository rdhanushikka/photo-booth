# Photo booth

A party photo booth shaped like a giant game remote. Press the big "A" button, see a countdown on the screen, and get a printed photo strip.

Inside: Raspberry Pi, USB webcam, 3.5 inch screen, SparkFun Qwiic button, and a small thermal printer. The box is laser-cut cardboard; a few small parts are 3D printed and held with M3 screws and nuts through the side walls.

![Front, back and side](pictures/photo-booth-front-back-side-nuts.png)

## Files

| Folder | File | What it is | Status |
|---|---|---|---|
| `laser-cut` | `photo-booth-front-panel.svg` | Front panel, 120 x 290 mm. Red = cut, blue = engrave. | Ready. Screen window is a typical size, not measured. |
| `3d-print` | `photo-booth-nut-fit-test.stl` | Test block with three M3 nut pockets (5.6, 5.8, 6.0 mm). Cut corner marks the 5.6 end. Print 1, first. | Ready |
| `3d-print` | `photo-booth-shelf-ledge.stl` | Ledge the printer shelf rests on. Print 2. | Ready. Nut pocket (5.8 mm) is a guess until the test piece is tried. |
| `laser-cut` | `photo-booth-front-panel-button-holes.svg` | Same panel, but the arrow pad and three small buttons are cut out so printed buttons sit in the holes. | Ready, with the same open points as the panel above. |
| `3d-print` | `photo-booth-arrow-pad-button.stl` | Placeholder arrow pad that sits in its hole. Flange glues to the back of the panel. Print 1. | Ready. Made for a 2 mm panel. |
| `3d-print` | `photo-booth-small-round-button.stl` | Placeholder small button. Print 3. | Ready. Made for a 2 mm panel. |
| `pictures` | | Drawings of the design | |
| `scripts` | | The Python scripts that made the files above | |

Print settings: PLA, 0.2 mm layers, 3 walls, 20% infill, no supports.

## Not made yet

- Pi bar, webcam cradle, webcam ring, "A" button cap, button holder (need measurements of the real parts)
- The rest of the cardboard box (needs cardboard thickness and the laser cutter's bed size)

## Open questions

- The paper slot position on both panel files is probably 5 to 15 mm too low: both printers feed paper out of their top face, so the printer must stand on edge behind the panel. Do not cut the acrylic until the printer is measured.

- The Pi's USB sockets face a side wall with only about 10 mm of room. Fix not chosen yet: right-angle USB adapters, a hole in the side wall, or a wider booth.
- Which printer goes in the booth: HUIJUTCHEN (Bluetooth) or Sunydog (USB).

## Scripts

`front_panel.py` and the picture scripts need Python 3 and Google Chrome. `printed_parts.py` needs CadQuery.
