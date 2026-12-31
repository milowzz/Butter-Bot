Read SHOULDERS.txt for the new pivot assembly.
ScoutColor | Read FITS.txt first. All dimensions in mm.
Use only this revision's parts together. The four Test files are optional.
Servo fit revision
Replace 02B and 02C together. The rear screw centers are now 30 mm apart.
Case 24 x 12 x 23. Pocket 26 x 14 x 25 at the retainer.
Nominal centered free clearance is 1 mm per face. Front wall 3 mm.
Left pivot pin reference ends at X -13. Pivot axis unchanged.
Dry fit the actual case, tabs, output shaft and cable. Use fitted shims or
firm pads to take up remaining play while keeping the shaft centered.
The retainer alone will not clamp a nominal case with this gap.
Check the thin wall by the horn relief in slicer preview before printing.

ScoutColor | Prototype assembly guide | mm
Extract the entire folder. In Fusion Scripts and Add-Ins, add the ScoutColor
folder and run ScoutColor. It opens a new design. Leave HEIGHT at 180.
The four revised shell meshes are in the folder. Export the new solid parts
01C, 02, 02B, 03A, 03B and 03C from Fusion individually as needed.
Do not print REF bodies. Hide them for interference checks. All hardware
sizes below are starting choices. Test on scrap before installing inserts.
Print orientation is independent of the assembled CAD position.

1. Lower spine and cover
Use two M3 x 8 socket screws and short M3 heat inserts (4 mm long,
4 mm pilot assumed). Install the inserts flush into the bottom of 02.
Seat the tongue in Base2 from above. Route wires through the matching slots.
Place 01C under the lid, then drive the screws up through the clamp
on 14 mm centers. Nominal thread entry is 4.1 mm. Check that the plate
seats against the lid, with no cable trapped under it.

2. Head and upper spine
Install the same short M3 inserts flush at the top of 02B. With the face
off, seat HeadWire on the chest. Lay 03A inside with its beveled surface
down, notch forward. Route wires through the notch. Drive two M3 x 16
screws down from inside on 21.6 mm centers. Use a short hex key or
right-angle driver. Nominal entry is 4 mm. Confirm both ends bear on
the sloping floor before tightening. Check motion by hand.

3. Camera and face
Install four short M2.5 inserts in FaceWire. The blind pilots are 3.6 mm
diameter x 6 deep. Choose inserts for this pilot and about 4.5 mm length.
The two 03B rails assume a 34 x 28 x 8 camera envelope. Check the
actual PCB, connectors, lens and antenna first. Place rails around the
upper and lower edges of the board BEFORE bonding the rails to the face.
Center the lens, then bond the rail feet only, allowing about 0.1 mm for
adhesive. Keep the board insulated and add removable tape at the sides
to stop sideways travel. Fit the LED and wire loops with enough slack
or detachable connections to remove the face.

Use four 03C spacers, preferably 4 OD tubing with 2.9 ID, 38.5 long.
Set the head rear down. Feed four M2.5 x 45 screws from outside the
back, slide the tubes over them inside, then engage all four bosses
before tightening evenly. The 37.1 x 37 pattern leaves the front clean.
Rear screw heads sit proud on the 2 mm wall. Do not countersink.
Nominal thread entry is 4.5 mm. Shorten screws if they bottom out.

4. Tray corners
The existing pegs now have 1.9 clearance bores ending at Z8. Before
electronics installation, finish each bore through the curved underside
with a 1.9 mm drill from the peg end. Spotface from underneath for a flat
screw seat about 3.4 diameter at Z6.8 (assembled coordinates), checking
your screw head first. The lid has four blind 1.3 pilots 3.77 deep.
Start with four M1.6 x 20 small pan head screws and tap the pilots
for M1.6 x 0.35. Expected engagement 2.77 mm. Test first, thin peg
walls can split. Keep the cover seated while lightly tightening.

Validation
Revised meshes checked for paired oriented edges. Rear tube paths
sampled against the shell. Script syntax checked only. Fusion booleans,
physical tolerances, loaded motion, camera fit and screw access need
a dry run. Shoulder holes included. See SHOULDERS.txt.
The SG90 and battery remain reference envelopes. Fit the lower post
and lid before committing to a battery or electronics layout.

Driver notes
Print DRV8833Holder once on its 10 x 11 mm foot. No tray changes.
Position centered left-right with the foot spanning Y4 to Y15, tall wall
toward battery. Floor Z5.18, nominal adhesive allowance 0.32 mm.
Fit board upright, pin rows vertical, components toward motors.
Assumed PCB thickness 1.6, slot 1.85. Use a thin removable insulating
adhesive on the tall wall for retention. Check underside solder and
component clearance before securing. Dry fit the lid with wiring installed.
Allow low-profile soldered leads. Full jumper housings may foul motors.
The board is a footprint reference. No header or component geometry.
Check actual dimensions, motor stall current and temperature under load.
Fusion and physical fit untested. Previous mechanical limitations remain.
