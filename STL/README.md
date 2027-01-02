# Butter Bot Rev 14 print set

Use [PrintManifest.csv](PrintManifest.csv) as the checklist. Each installed position has its own STL. Print each quantity-1 row once, including the repeated tabs and spacers. Dimensions are in millimeters. Orient each part in your slicer.

| Folder | Pieces | Suggested filament |
| --- | ---: | --- |
| [Base](01_Base) | 7 | PETG |
| [Spine](02_Spine) | 3 | PETG |
| [Head](03_Head) | 5 | PETG |
| [Arms](04_Arms) | 10 | PETG |
| [Sprockets](05_Sprockets) | 6 | PETG |
| [Tracks](06_TPU_Tracks) | 2 | TPU 95A |
| [Electronics mounts](07_Electronics_Mounts) | 6 | PETG |
| [Bearings and spacers](08_Bearings_and_Spacers) | 23 | PETG |

Start with the [fit samples and grille template](09_Tolerance_Tests). These seven optional files have quantity 0. Check the motor shaft, nut and board fits before printing a full set. Read the [assembly notes](../CAD/ScoutRoute/README.txt) before slicing the face for captive nuts. Front6 and Rear8 are speaker spacers.

See the [BOM](../BOM/Scout_BOM_Rev14.xlsx) for purchased hardware. Check physical fit before powering the prototype. The [Fusion exporter](../CAD/ScoutExport) uses the test files and original mesh inputs to regenerate this set. Keep the repository layout intact.

[Previous standalone files](https://github.com/milowzz/Butter-Bot/tree/084a86b42f4346b3fcc645cfe43d68e39daefaef/STL) are archived for reference.
