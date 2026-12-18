# R2 • mounts and black acrylic

Keep the existing [165 × 310 × 2 mm front](../../laser-cut/photo-booth-front-panel-v3-wide-button-holes.svg). The enclosure has **80 mm of internal depth** and measures **84 mm front to back** across the acrylic. The two Pis, printer and camera fit in the nominal model. Test the actual hardware in card before cutting the 2 mm black acrylic.

![R2 assembled, open and exploded](cad/R2-assembly.png)

[STEP assembly](cad/Booth-R2.step) · [3D model](cad/Booth-R2.glb) · [Tolerances and fit checks](cad/Fit-notes.md)

Use the side-wall slots 23 mm from the inside of the front for the main Pi bridge and 30 mm for the printer bar. The shutter cup has 2.8 mm nominal clearance under the bridge. Route the button lead upward. The rear Pi, fan and servo board mount on the cover. Leave enough slack to disconnect the lead when opening the cover.

## 1. Print one bracket first

Use the **5.6 mm hex pocket** at the cut corner of the [nut-fit test](../../3d-print/photo-booth-nut-fit-test.stl). All 20 brackets and both four-hole bars use the same 3 mm deep hex recess centred on a 3.4 mm through-hole. The old top-loading slot illustration applies only to earlier parts.

Press each nut into the hex opening on the **inside face** before assembly. Start the screw from the round hole on the outside. The four rear Pi tray screws still take loose nuts. The acrylic cut files are unchanged.

Open [R2-mounts.3mf](R2-mounts.3mf) in your slicer in millimetres at 100%. Keep separate objects. This is unsliced geometry arranged on a 256 × 256 mm plate. Use the printer and material profile for the actual machine. Start with 0.20 mm layers and four walls. Print by layer and preview the supports, brims and machine clearances before starting.

- Select Bracket 01 by itself first. Its bore prints horizontally, so check it with the same hardware that fit the upright coupon. Test an M3 nut in the pocket and an M3 × 10 screw with a 0.5 mm washer through 2 mm scrap. Check that the nut seats, stays aligned and resists spinning. If it fits, exclude that bracket from the remaining print.
- Use supports beneath the flat peg heads on the **camera holder** and **button Pi tray**. Allow support to start on their bases. Leave supports off the other parts. Keep nut pockets empty and the wide rim of the switch cup on the bed.
- The plate has 20 identical brackets, a main Pi bridge, printer bar, camera holder, button Pi tray, switch cup and eight optional 0.8 mm spacers. Skip anything already made. Use spacers only where the measured gap fits. No decorative parts are included.

## 2. Choose one laser layout

Cut the same outlines in card for a first fit. Use red vector cuts at 1:1. Check that a wall measures 80 × 306 mm in the laser software. Cut interior features first. The SVGs specify nominal finished geometry. Apply measured kerf compensation only once in the cutter software.

- [R2-all-five.svg](laser/R2-all-five.svg) cuts both sides, top, floor and removable back in one job. The 412 × 314 mm layout uses 4 mm gaps on a 420 × 322 mm page. All R2 layouts start at the top left (X = 0, Y = 0). If your cutter needs edge clearance, offset the entire job in the laser software and frame it before cutting. Keep the scale at 100%.
- Alternatively use [R2-four-panels.svg](laser/R2-four-panels.svg) (256 × 322 mm canvas) for the two walls, top and floor, and [R2-back.svg](laser/R2-back.svg) (168 × 314 mm canvas) for one back. Reserve space for the back before cutting the first four. Both options produce the same parts.
- [R2-scrap-joint.svg](laser/R2-scrap-joint.svg) is a small optional adhesive and screw test on scrap. Bond one bracket's 15 × 25 foot to the plain piece with the screw face flush to the edge. Put the drilled piece at a right angle with its hole 9.2 mm from the plain piece. Test the joint after the adhesive has cured.
- The [cardboard jig](laser/R2-card-only-jig.svg) provides a temporary back and two width gauges. Measure the gauges after cutting. They should be 156 mm long.

## 3. Check the fit before using the black sheet

1. Put the cable notches at the rear, larger notch above smaller. Face all clipped corners towards the front. Centre the 155 × 80 mm top and floor between the walls with 0.5 mm per side. Target 156 mm between the walls and 2.5 mm from the outer walls to each front edge. The floor's inside surface sits 4 mm above the front's bottom.
2. Measure both bars and the narrowest point along their insertion path. Allow at least 1 mm total extra width. At nominal size the bars measure 154.4 mm. Use measured spacers at their eight screws so tightening leaves the walls straight. Dry-fit the display, the webcam USB plug, the printer with its charging plug, the second Pi with its fan and the button lead. Check paper feed, rear closure and removal before committing to acrylic.
3. Load and retain the nuts. The 20 brackets divide into six bonded to the back of the front, four to the top and four to the floor for side screws, plus six facing the back. Attach those six to the shell, two each on the top and floor and one on each wall. Align the receiver ends flush with a flat temporary rear template. Leave the rear panel free of glue. Fit both ends before tightening the second wall.
4. The single 160 × 306 mm back comes off with the six perimeter screws. The other four hold the Pi tray. Support the back and disconnect the button cable before lifting it away.

The nominal CAD and file geometry were checked digitally. The physical fit, adhesive, kerf, cable routing and individual printer settings still need a trial.

## 4. Rebuild the files

Run these commands from the repository root in a Python 3.12 virtual environment. The coupon, brackets and bar ends share the same cutter in [nut_fit.py](../../scripts/nut_fit.py). The scripts use the wide front SVG and the existing holders from `3d-print/`. They regenerate the plate, laser layouts and GLB. The STEP assembly and preview image are separate snapshots of this revision.

```sh
python -m pip install -r enclosure/r2/src/requirements.txt
python scripts/screw_holders.py
python enclosure/r2/src/check_fit.py
python enclosure/r2/src/mounts.py
python enclosure/r2/src/laser.py
python enclosure/r2/src/model.py
```
