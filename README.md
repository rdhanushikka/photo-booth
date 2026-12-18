# Photo booth

> **Building the 80 mm acrylic enclosure?** Follow the [R2 build guide](enclosure/r2/README.md) for the 165 × 310 mm front, [illustrated assembly instructions](enclosure/r2/R2-assembly-guide.pdf), the [20-bracket STL](enclosure/r2/R2-brackets-20-hole-down.stl), [laser files](enclosure/r2/laser) and [CAD assembly](enclosure/r2/cad). R2 has 156 mm between the walls and a single removable back. The older cardboard dimensions below apply to the earlier prototype.
>
> **Picking this up?** Read [CLAUDE.md](CLAUDE.md) first. It lists what is untested, what is undecided, and what not to cut or print yet. Claude Code reads that file by itself when it opens this folder.

A party photo booth shaped like a giant game remote. Press the big "A" button, see a countdown on the screen, and get a printed photo strip.

Inside: Raspberry Pi, USB webcam, 3.5 inch screen, SparkFun Qwiic button, and a small thermal printer. The box is laser-cut cardboard; a few small parts are 3D printed and held with M3 screws and nuts through the side walls.

![Front, back and side, with two Pis](pictures/photo-booth-front-back-side-two-pis.png)

## Files

For the Raspberry Pi 5 with the 3.5-inch screen, start with [camera preview and startup setup](pi/README.md).

| Folder | File | What it is | Status |
|---|---|---|---|
| `laser-cut` | `photo-booth-front-panel.svg` | Front panel version 2, 120 x 310 mm, buttons engraved. Red = cut, blue = engrave. | Ready for a cardboard test. Sized from the measured screen, camera and printer. |
| `3d-print` | `photo-booth-nut-fit-test.stl` | Test block with three M3 nut pockets (5.6, 5.8, 6.0 mm). The 5.6 mm pocket at the cut corner gave the best fit. R2 uses that profile on the brackets and bars. | Ready |
| `3d-print` | `photo-booth-shelf-ledge.stl` | Ledge for a printer shelf. | Not needed for the square pocket printer, which stands on the floor of the box. Kept in case the other printer is used. |
| `3d-print` | `photo-booth-camera-holder-v7-flat-pegs.stl` | Camera holder, current version. Glues to the back of the front panel around the lens hole. Pocket 70.5 x 25.5 mm. A rubber band loops over the peg with a 13 mm wide head on each side and across the back of the camera. Print 1, flat rim down, **supports ON** (the peg heads are flat underneath). | Ready, not printed yet. (The other `camera-holder` files are older tries: side slits, open hooks, closed loops.) |
| `3d-print` | `photo-booth-main-pi-bridge.stl` | Holder for the main (camera) Pi. A plate behind the Pi with pins in the Pi's four holes; it presses the screen against the front panel. The 154.4 mm bridge fits between the R2 side walls. Press the nuts into the inward-facing hex pockets first. Insert M3 screws from the outside. Print 1, plate down, no supports. | Ready, not printed yet. Screen + Pi measured 24 mm thick. |
| `3d-print` | `photo-booth-printer-bar.stl` | Holder for the printer. A bar behind the printer with two cheeks, screwed to both side walls the same way. Print 1, plate down, no supports. | Ready, not printed yet. Replaces the glue-on `photo-booth-printer-guide.stl`. |
| `3d-print` | `photo-booth-button-pi-tray.stl` | Tray for the button Pi: four posts with short pins under the Pi's mounting holes, two flat-headed pegs for one rubber band over the top. Print 1, plate down, **supports ON** for the peg heads. | Ready, not printed yet. Made from the Pi's published sizes, not checked on the real board. |
| `laser-cut` | `photo-booth-front-panel-v3-wide-button-holes.svg` | **Current front panel, 165 x 310 mm.** Same holes as version 2, centred on a wider panel, so the USB plugs on the Pi fit inside the box (36 mm each side of the Pi, with 4 mm walls). The `-v3-wide.svg` twin has the decoration buttons engraved instead of cut. | Ready for a cardboard test cut. Width is from a rough plug length ("a bit over 20 mm"). |
| `laser-cut` | `photo-booth-front-panel-button-holes.svg` | Same panel, but the arrow pad and three small buttons are cut out so printed buttons sit in the holes. | Ready for a cardboard test. |
| `3d-print` | `photo-booth-arrow-pad-button.stl` | Placeholder arrow pad that sits in its hole. Flange glues to the back of the panel. Print 1. | Ready. Made for a 2 mm panel. |
| `3d-print` | `photo-booth-small-round-button.stl` | Placeholder small button. Print 3. | Ready. Made for a 2 mm panel. |
| `code` | | The booth program for the Raspberry Pi. See `code/README.md`. | Written. Tested without hardware only. |
| `3d-print` | `photo-booth-a-button-cap.stl` | The big "A" cap. Pokes through the 30 mm hole from behind. Print 1. | Ready, from best guesses. |
| `3d-print` | `photo-booth-a-button-cup.stl` | Cup, version 2. Glues behind the panel and holds the Qwiic button board on four corner pads, with room and two slots for the plug and cable. Print 1, **wide rim on the bed, supports OFF**. | Ready, not printed yet. The button's height (11 mm) is still a guess. |
| `3d-print` | `photo-booth-a-button-shim.stl` | 1 mm C-shaped spacer half. Two halves sit on the cup's corner pads in front of the board. Print 4 only if the button is held pressed. | Ready |
| `pictures` | | Drawings of the design | |
| `scripts` | | The Python scripts that made the files above | |

Print settings: PLA, 0.2 mm layers, 3 walls, 20% infill, no supports.

## Not made yet

- Pi bar, webcam cradle, webcam ring, "A" button cap, button holder (need measurements of the real parts)
- The rest of the cardboard box (needs cardboard thickness and the laser cutter's bed size)

## Open questions

- Front panel version 2 assumes a 4 mm cardboard floor under the printer (not measured) and a 120 mm width, which holds only if the USB plug problem below is solved without widening the booth. Test in cardboard before cutting the acrylic.

- The Pi's USB sockets face a side wall with only about 10 mm of room. Fix not chosen yet: right-angle USB adapters, a hole in the side wall, or a wider booth.
- Which printer goes in the booth: HUIJUTCHEN (Bluetooth) or Sunydog (USB). Panel version 2 is sized for the HUIJUTCHEN (85 x 85 x 34 mm, paper slot 46 mm up when standing on edge).

## Scripts

`front_panel_v2.py` and the picture scripts need Python 3 and Google Chrome. `scripts/old` holds the version 1 panel scripts. `printed_parts.py` needs CadQuery.
