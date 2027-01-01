# Butter Bot

Butter Bot (Scout) is a 180 mm tracked camera robot prototype built around a Freenove ESP32-S3-WROOM CAM. Two N20 motors drive independent TPU tracks. An SG90 pitches the head and torso together. Both shoulder pivots are manual.

<img src="Butter%20Bot.png" width="46%" alt="Butter Bot"> <img src="docs/images/scout.png" width="46%" alt="Butter Bot CAD illustration with the recessed eye, wire loops and tracked base">

## Power architecture

![Revision 06 power paths from the protected 2S pack to the LM2596 and DRV8833](docs/images/power.png)

<details>
<summary>Compact power flow</summary>

```mermaid
flowchart TD
    BAT[2S LiPo] --> PROT[Fuse and protection]
    PROT --> BUCK["LM2596 — 5 V"]
    PROT --> PTC[Motor branch PTC]
    BUCK --> ESP[ESP32-S3]
    BUCK --> SERVO[SG90]
    BUCK --> AMP[Audio amplifier]
    PTC --> DRV[DRV8833]
    ESP -. PWM .-> DRV
    DRV --> LM[Left motor]
    DRV --> RM[Right motor]
```

</details>

## Start here

1. Review [BOM revision 06](Scout_BOM.xlsx) for mechanical parts, electronics, stock and open decisions.
2. Register [ScoutColor](ScoutColor) and [ScoutSmooth](ScoutSmooth) as separate scripts in Autodesk Fusion. Run ScoutColor first, then ScoutSmooth in that design. Enter play or an angle from -10 to 30 degrees. Enter 0 to reset.
3. For a quick schematic preview, download [ScoutPitch.html](ScoutPitch.html) and open it locally.
4. Check [fits](ScoutColor/FITS.txt), [assembly](ScoutColor/README.txt) and [shoulders](ScoutColor/SHOULDERS.txt) before printing. Bond the separate eye bowl concentrically to the face. The LED adapter is cosmetic.

## Prototype status

The Gens Ace 250 mAh 2S pack is a reference envelope. Validate lead routing, restraint and cell protection. The proposed motor path uses protected pack power to the DRV8833 with PWM. Verify startup behavior, current and heating before battery operation. The 6 V buck-boost remains a fallback. Test the LM2596 under load across the battery range before relying on the 5 V rail.

Camera GPIOs 7, 15 and 16 conflict with the original audio wiring. Resolve these before connecting the amplifier. The MicroPython tilt example needs a pin assignment and calibration. Full robot firmware and physical validation remain open.
