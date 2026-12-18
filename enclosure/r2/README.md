# R2 • mounts and black acrylic

[Illustrated assembly guide](R2-assembly-guide.pdf) · [Front alignment diagram](R2-front-alignment.png) · [Optional card guides](laser/R2-card-wall-guides.svg)

**Bolt the brackets to the side walls before gluing their feet to the front.** The actual screw holes set the positions. Print page 7 of the guide at 100% on Letter paper and check the 100 mm scale mark. For a laser, the card SVG cuts the same two flat strips and two notched guides on stiff card. Measure the 156 mm spans after cutting. No extra acrylic is needed.

Keep the existing [165 × 310 × 2 mm front](../../laser-cut/photo-booth-front-panel-v3-wide-button-holes.svg). The enclosure has **80 mm of internal depth** and measures **84 mm front to back** across the acrylic. The two Pis, printer and camera fit in the nominal model. Test the actual hardware in card before cutting the 2 mm black acrylic.

![R2 assembled, open and exploded](cad/R2-assembly.png)

[STEP assembly](cad/Booth-R2.step) · [3D model](cad/Booth-R2.glb) · [Tolerances and fit checks](cad/Fit-notes.md)

Use the side-wall slots 23 mm from the inside of the front for the main Pi bridge and 30 mm for the printer bar. The V3 holder clears the bridge by 7.2 mm at the overlap. Route the button lead sideways, then upward. The rear Pi, fan and servo board mount on the cover. Leave enough slack to disconnect the lead when opening the cover.

## 1. Print the 20 mounting brackets

Use the **5.6 mm hex pocket** at the cut corner of the [nut-fit test](../../3d-print/photo-booth-nut-fit-test.stl). All 20 brackets and both four-hole bars use the same 3 mm deep hex recess centred on a 3.4 mm through-hole. The old top-loading slot illustration applies only to earlier parts.

Press each nut into the hex opening on the **inside face** before assembly. Start the screw from the round hole on the outside. The four rear Pi tray screws still take loose nuts. The acrylic cut files are unchanged.

Open [R2-brackets-20-hole-down.stl](R2-brackets-20-hole-down.stl) at 100% in millimetres. The file contains **20 identical brackets** in four rows of five, with 6 mm gaps. The full set measures 99 × 118 × 15 mm. It excludes spacers and all other holders. Keep the supplied orientation with the **round screw openings on the bed and hex pockets facing up**. Use 0.20 mm layers, four walls and **supports off**. Disable auto-orientation. The first layer should show 20 rectangles with a round hole in each.

The [main Pi bridge](../../3d-print/photo-booth-main-pi-bridge.stl) and [printer bar](../../3d-print/photo-booth-printer-bar.stl) with the revised nut pockets are separate files. The other existing holders also stay off this plate.

### A-button holder · separate print

![Fit the board into the holder and align the key with the camera](R2-button-fit.png)

1. Print **one [V3 holder](../../3d-print/photo-booth-a-button-holder-v3.stl)** at 100% scale, flat back down, 0.20 mm layers, four walls and supports off. Set 16 solid bottom layers for a solid 3.2 mm back. Reuse the black cap. Skip the old cup and spacers.
2. Put the board’s two holes at the notched end. Check that the PCB sits flat and the pin tips drop into the wells. Fit two additional M3 × 10 mm screws from the switch side with nuts on the back. Snug them gently. Plug the cable in through either side before closing.
3. Insert the cap from behind the acrylic. Aim both tab and notch toward the camera. Hold the rim against the panel with a 0.2 mm allowance for adhesive. Check that the cap clicks and returns freely. Adjust the gap if needed before bonding only the rim. Keep glue off the cap, switch and cable. The board will be captive after bonding.

## 2. Choose one laser layout

Cut the same outlines in card for a first fit. Use red vector cuts at 1:1. Check that a wall measures 80 × 306 mm in the laser software. Cut interior features first. The SVGs specify nominal finished geometry. Apply measured kerf compensation only once in the cutter software.

- [R2-all-five.svg](laser/R2-all-five.svg) cuts both sides, top, floor and removable back in one job. The 412 × 314 mm layout uses 4 mm gaps on a 420 × 322 mm page. All R2 layouts start at the top left (X = 0, Y = 0). If your cutter needs edge clearance, offset the entire job in the laser software and frame it before cutting. Keep the scale at 100%.
- Alternatively use [R2-four-panels.svg](laser/R2-four-panels.svg) (256 × 322 mm canvas) for the two walls, top and floor, and [R2-back.svg](laser/R2-back.svg) (168 × 314 mm canvas) for one back. Reserve space for the back before cutting the first four. Both options produce the same parts.
- [R2-scrap-joint.svg](laser/R2-scrap-joint.svg) is a small optional adhesive and screw test on scrap. Bond one bracket's 15 × 25 foot to the plain piece with the screw face flush to the edge. Put the drilled piece at a right angle with its hole 9.2 mm from the plain piece. Test the joint after the adhesive has cured.
- The [cardboard jig](laser/R2-card-only-jig.svg) provides a temporary back and two width gauges. Measure the gauges after cutting. They should be 156 mm long.

## 3. Check the fit before using the black sheet

1. Put the cable notches at the rear, larger notch above smaller. Face all clipped corners towards the front. Centre the 155 × 80 mm top and floor between the walls with 0.5 mm per side. Target 156 mm between the walls and 2.5 mm from the outer walls to each front edge. The floor's inside surface sits 4 mm above the front's bottom.
2. Measure both bars and the narrowest point along their insertion path. Allow at least 1 mm total extra width. At nominal size the bars measure 154.4 mm. Check the gaps at the eight bar screws before tightening. If needed, fill the measured gaps separately to keep the walls straight. Dry-fit the display, the webcam USB plug, the printer with its charging plug, the second Pi with its fan and the button lead. Check paper feed, rear closure and removal before committing to acrylic.

## 4. Assemble the shell

![Front bracket holes, cross-section and spacing guides](R2-front-alignment.png)

1. **Six front brackets.** With the front face down, use the three round holes nearest each wall’s clipped edge. Seat the nuts inside, start screws from outside and turn each foot flat. The temporary card guides sit about 70 and 185 mm from the camera end. Brace the walls square and check the diagonals. Keep the inner spacing at 156 mm and the outside at 160 mm. Check both bars before gluing.
2. **One wall at a time.** Mark the wall ends. Remove the notched guides and lift one wall with all three brackets still attached. Protect the wall edge. Apply adhesive only under the feet, keep a dry margin and lower onto the marks. Refit the guides and brace through the adhesive’s specified cure. Check that both walls unscrew and refit.
3. **Eight end brackets.** Refit the walls. Use the remaining four round holes per wall to locate the feet against the top and floor. Bond one end at a time. Keep the side seams and the 0.5 mm gap on each side free of glue.
4. **Six rear brackets.** Undo the six front screws and lift off the empty shell. Bolt the last six brackets to the protected back through its perimeter holes. Two feet point toward the top, two toward the floor and one toward each wall. Follow page 5 to bond each foot to the shell while the back holds it in position. Leave the back free of adhesive.
5. **Hardware.** After full cure, check removal and refitting before installing the electronics. The four inner screws hold the button Pi tray to the back. Undo only the six perimeter screws to open the booth. Support the cover and unplug the button cable before lifting the cover clear.

The nominal CAD and file geometry were checked digitally. The physical fit, adhesive, kerf, cable routing and individual printer settings still need a trial.

## 5. Rebuild the files

Run these commands from the repository root in a Python 3.12 virtual environment. The coupon, brackets and bar ends share the same cutter in [nut_fit.py](../../scripts/nut_fit.py). The scripts use the wide front SVG and the existing holders from `3d-print/`. They regenerate the plate, laser layouts and GLB. The STEP assembly, preview, alignment diagram and illustrated guide are snapshots of this revision.

```sh
python -m pip install -r enclosure/r2/src/requirements.txt
python scripts/screw_holders.py
python enclosure/r2/src/button_holder.py
python enclosure/r2/src/check_fit.py
python enclosure/r2/src/mounts.py
python enclosure/r2/src/laser.py
python enclosure/r2/src/model.py
```
