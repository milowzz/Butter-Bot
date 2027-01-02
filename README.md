# Butter Bot · Revision 14 (1.4V)

Butter Bot is a 180 mm tracked camera robot. Two N20 gearmotors drive independent TPU tracks. An SG90 pitches the upper body and camera head together. The arms pivot manually.

**Prototype for fit testing.** Start with the [bill of materials](BOM/Scout_BOM_Rev14.xlsx) and [assembly notes](CAD/ScoutRoute/README.txt). The [print set](STL) includes 62 installed pieces and 7 optional files. Use the [quantity manifest](STL/PrintManifest.csv) to plan prints. Physical fit and powered operation still need testing. Keep Rev 06 printed parts separate from this build.

<img src="Butter%20Bot.png" width="830" alt="Butter Bot concept with a tapered head, recessed camera and tracked base">

## Run the Fusion assembly

Download the repository as a ZIP and extract it. In Fusion, open Scripts and Add-Ins with Shift+S. Use the plus menu to add each of the four folders under CAD as a separate script. Keep the supporting meshes and JSON files beside ScoutRoute.py.

| Script | Use |
| --- | --- |
| [ScoutRoute](CAD/ScoutRoute) | Run first. Creates a new direct design with 27 named screw references. |
| [ScoutExplode](CAD/ScoutExplode/START.txt) | Enter explode, a percentage such as 60, or restore. Run restore before editing, exporting or bending. |
| [ScoutSmooth](CAD/ScoutSmooth) | Enter play or a pitch angle from −10° to +30°. Enter 0 to reset. |
| [ScoutExport](CAD/ScoutExport) | Regenerate the STL folders and quantity manifest after restoring the neutral assembly. |

The exploded view moves components in the design workspace. It does not check collisions. See [screw locations](CAD/ScoutExplode/ScrewLocations.csv) for nominal seat positions in mm. The factory servo center screw is excluded.

## Build order

1. Check [fits](CAD/ScoutRoute/FITS.txt) and print the nut, shaft and PCB edge samples in [STL](STL). Verify the actual shaft profile and servo horn.
2. Dry-fit the [base and converter rails](docs/assembly/BASE.txt). Check the front axle ends, solder joints, battery restraint and wiring space before bonding. The modeled clearance to the maximum battery body is only 0.65 mm.
3. Fit the [arms and idlers](CAD/ScoutRoute/SHOULDERS.txt). Follow the [spine and face instructions](CAD/ScoutRoute/README.txt). Use the BOM for quantities.
4. Install the [speaker tray](docs/assembly/MOUNT.txt) with Front6 toward the face and Rear8 against the rear shell. Dry-fit the speaker before drilling. The shell mesh has no grille holes.
5. Thread the [22 AWG harness](Electronics/ROUTING.txt) before fitting connectors. Check the [rear loop](Electronics/RearLoop.png) through the entire pitch range with the drive disengaged.

[Base layout](docs/images/Base_Layout.png) · [LM2596 mount](docs/images/Buck_Mount.png) · [Speaker mount](docs/images/Speaker_Mount.png)

## Power and control

![Proposed 2S supply, motor and logic branches with wire gauges](docs/images/power.png)

The design assumes a protected 2S supply. Confirm actual protection, cell cutoff, fusing, motor stall current, 6 V motor limits and LM2596 regulation under combined load before battery operation. Verify wire ratings and voltage drop. The 6 V buck-boost remains a fallback.

GPIO 7, 15 and 16 conflict with the camera in the original audio wiring. Resolve all three before connecting the NS4168. The [tilt example](Firmware/tilt.py) needs a free pin and calibration. Full firmware, amplifier and microphone mounts, camera carrier fit, motor restraints and servo load tests remain open.

## Revision history

Revision 14 consolidates the lower-cost fasteners, sleeves, routed spine, Adafruit #3923 tray, converter rails and reversible exploded view from revisions 07–13. Earlier illustrations show design intent. The screw references use smooth shanks. Additional nuts and most washers are omitted from CAD.

[Revision 06 archive](https://github.com/milowzz/Butter-Bot/tree/24490c635c2f6deea664193996ec89faac06dd2f) · [Original ScoutColor script](https://github.com/milowzz/Butter-Bot/tree/24490c635c2f6deea664193996ec89faac06dd2f/ScoutColor)
