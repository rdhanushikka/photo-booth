# R2 assembly study • millimetres

Do not use the earlier side-kit cutting templates with this assembly. R2 is a proposed geometry for inspection before measuring the actual prints. The existing 165 × 310 × 2 face stays unchanged. This study assumes the cut-through decorative button version. Model axes in STEP are X across the face, Y down from its top, Z into the enclosure from the rear surface of the face. GLB uses metres and Y up.

## What changed

- The R1 back had a 155.0 bracket span in a 155.0 opening. Its zero sliding allowance could cause binding. R2 leaves all six receiver brackets on the shell, two each on the roof, floor and walls. Six screws enter from the rear. The other four rear screw heads secure the tray. Remove only the perimeter screws. Support the panel, open it slightly and unplug the button lead before lifting the back away.
- The two 2 mm walls now have 156.0 between them and span 160.0 outside. They are inset 2.5 on each side of the face. The front contact edges of the walls and end plates are clipped to keep them inside the rounded face. Side-to-end seams have 0.5 clearance each at nominal width. Roof and floor span 155 at full width. Their inside surfaces sit at Y=4 and 306. The rear panel measures 160 × 306 × 2. The nominal shell depth is 84 including the face and back.
- The paired bar screws are at Y=123 and 197 for the camera Pi and 251.5 and 271.5 for the printer. This places the printer bar centre at Y=261.5, 2 above the printer centre. The printer rests on the floor and the slot centre is Y=260. Seat the printer by hand before fixing the bar.
- The revised floor feet at X=25 and 140 give the nominal 85-wide printer 2.5 lateral room at each rear bracket. Move it straight back only after withdrawing the bar and disconnecting the charging cable. The two middle receivers span Y=208.5 to 233.5. The camera bridge ends at 204. Keep this 4.5 gap clear.

## Nut and screw alignment

The cut-corner pocket on the test print is the reference. The 20 brackets, four Pi bridge locations and four printer bar locations have a 5.6 mm across-flats hex recess 3 mm deep and a concentric Ø3.4 mm through-hole. Seat nuts from the inside, along the screw axis. On the R2 print plate each bracket is rotated so the screw hole runs vertically, as on the fit coupon. The round opening sits on the bed and the hex pocket opens upward. The separate bridge and printer bar retain horizontal bores.

| Nominal dimensions in mm | Bracket | Bridge or bar |
|---|---:|---:|
| Printed thickness along screw | 7 | 6 |
| Plastic from outside of print to nut seat | 4 | 3 |
| Wall + washer + shim | 2 + 0.5 + 0 | 2 + 0.5 + 0.8 |
| Distance from screw head underside to seated nut | 6.5 | 6.3 |
| M3 × 10 tip beyond a 2.4 thick nut | 1.1 | 1.3 |

These dimensions assume a fully seated nut and fully threaded screw. Verify the actual washers, shims, exposed tips and thread engagement. The screw blocks are 2 mm shorter on the inside than the open-slot version. Their outside faces, mounting centres and glue footprints are unchanged. The four 2 mm thick rear Pi tray tabs still have through-holes and separate nuts.

## Fit gates before any acrylic

1. Measure both printed bars across their ends and the minimum inside width over the entire slide path, including wall bow. Target at least 1.0 total clearance. Example only, with a bar 0.3 oversize and each wall 0.2 inward, R1 gives 155 − 0.4 − 154.7 = −0.1, R2 gives 156 − 0.4 − 154.7 = 0.9. This example still misses the 1.0 target by 0.1. Set the jig to the widest real bar plus at least 1.0 plus the expected total inward bow. Change mating panels if the jig width changes. Fill the actual gaps at bar screws with fitted removable U-shims during fastening, nominally 0.8 per side. Do not bend the acrylic inward.
2. Check a printed bracket on a laser-cut scrap coupon, using the intended M3 nut, adhesive and screw. The assumed glue line is 0.2. A 4.2 wall hole has 0.6 radial allowance around a 3.0 screw before kerf or placement error. The printed 3.4 bore has 0.2 nominal radial allowance. Do not sum these allowances as guaranteed float. Measure the finished hole and bond with the actual screws inserted and all receiver ends flush with the rear plane. Use broad washers, tighten by hand. Keep adhesive off the removable cover.
3. The Ø29.4 button in Ø30 has only 0.3 radial room. The D-pad flange and cup have about 0.5 separation. A cup at Z=24.2 has 2.8 to the underside of the bridge at 27. Route the Qwiic lead upward. Check button travel and real screen/board alignment. The board pins have about 0.25 radial clearance in the proposed PCB holes.
4. Check the 85.8 printer opening against the real printer including any protrusions. The 85 nominal body has just 0.4 per side. Verify charging port access, the actual power and USB plug bends, the camera pocket (0.25 per side), clearance above the second Pi's fan, GPIO header and button cable, and a service loop for the removable back. Check stability and add feet to support the rear of the floor.
5. Test in cardboard with the electronics unpowered. Install the front components, then fit the Pi bridge and its routed cables. Test full travel of the printer and bar. Fit the rear tray, then the single cover. Rehearse removal. Retain nuts before removing fasteners. No adhesive or material strength has been tested.

## Scope of checks

R2 uses the wide front from 9cb002b and the revised hex-pocket mounts. The GLB uses the actual exported STLs for printed parts. STEP uses the corresponding CadQuery definitions, including the bracket, and sampled contours for the panels. The 88 part bounding boxes agreed within 0.12 on each coordinate. Display, switch, Pi boards, cooling assembly, ports, webcam and printer are representative envelopes. Fasteners show simplified heads, washers and shanks. No real cables, individual nuts, retaining bands, shims, glue solids or feet are included. The A engraving can depend on the CAD font.

The fit check compares the screw bore and both ends of each hex recess with the coupon profile at all 28 mounting locations. At nominal dimensions, the mesh test checked all component pairs with overlapping bounding boxes for positive solid intersections. Rear withdrawal was sampled at 15 offsets from 1 to 90, after releasing screws and removing obstructing service parts in order. The printer exit test omits the paper and cable. No intersections above 0.0001 cubic mm were found in those checks. This is not a continuous swept-volume, stress, thermal or physical validation. The models are for reviewing fit, not final laser paths.
