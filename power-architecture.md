## Power Architecture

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
