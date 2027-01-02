# ScoutExport for Butter Bot Rev 14

Download the entire branch as a ZIP and extract it. Keep CAD/ScoutExport, CAD/ScoutRoute and STL in their original locations.

1. Open a clean Rev 14 ScoutRoute assembly in Fusion Design. Restore ScoutExplode and return the robot to its neutral pose. Use the original component names.
2. Press Shift+S, choose Scripts, click + and select the ScoutExport folder. Run ScoutExport.
3. Pick a writable parent directory. Each run creates a new ButterBot_R14_… folder with nine groups and PrintManifest.csv. A folder marked INCOMPLETE.txt must be discarded.

Each of the 62 installed pieces gets its own file and quantity 1. This includes both tracks, all six sprockets and repeated parts such as the four lid tabs. Do not multiply these quantities by the number of sides. The six fit samples and grille drilling template in group 09 have quantity 0. Use those as needed before production. Do not also print the older standalone equivalents.

The script exports 57 native solids from Fusion and copies the five original mesh inputs directly from ScoutRoute. Edits to imported meshes in Fusion are excluded. Only components listed in parts.csv are selected, regardless of visibility. This skips reference hardware, wire loops, screw models and any custom additions. Missing or duplicate expected names stop the run. Names alone cannot verify design revision.

STL dimensions are interpreted in mm. Review orientation, supports, cavities, material and fit in your slicer. The material column is a suggestion. Follow the [assembly notes](../ScoutRoute/README.txt), particularly for trapped nuts. This prototype still requires bench testing.

Run python test_export.py outside Fusion to check file handling with simulated solids and the real input meshes. Actual solid tessellation requires Fusion.
