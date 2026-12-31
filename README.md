# BMET Robotic Rehabilitation Arm Portfolio

**Three-axis, Arduino-controlled desktop rehabilitation-motion demonstrator.** A complete AI-assisted educational mechanical/electrical/software design for exploring human-joint-inspired motion, not a medical device.

![Home-pose CAD assembly](media/assembly_home.jpg)

This concept links the mechanical design work in the [BMET CAD Portfolio](https://github.com/CherrY2526/bmet-cad-portfolio) with embedded control and robotics. It is a stand-alone tabletop model, with a marker rather than a gripper or human attachment. It must never support or contact a human limb.

## Deliverables

| Area | Files |
|---|---|
| Engineering report | [Full project report (PDF)](docs/Robotic_Rehabilitation_Arm_Engineering_Report.pdf) |
| Mechanical CAD | [All CAD exports (ZIP: 15 STEP, 15 STL, assembly, dimensions)](cad/CAD_Complete_Exports.zip) · [Individual STL previews](cad/parts/) · [Editable CadQuery source](cad/build.py) · [CAD guide](cad/README.md) |
| Fabrication and assembly | [Part gallery](media/part_gallery.jpg) · [Exploded concept](media/exploded_assembly.jpg) · [Build guide](docs/BUILD_GUIDE.md) |
| Arduino Uno | [Main firmware](firmware/RehabArm/RehabArm.ino) · [Control core](firmware/RehabArm/control.hpp) · [Calibration sketch](firmware/ServoCalibration/ServoCalibration.ino) |
| Electrical | [Wiring diagram](media/wiring.png) · [Wiring table](docs/WIRING.md) · [BOM](docs/BOM.csv) |
| Analysis and verification | [Test plan](docs/TEST_PLAN.md) · [CAD results](docs/cad_verification.txt) · [STL results](docs/mesh_verification.txt) · [Firmware results](docs/firmware_verification.txt) · [Synthetic motion trace](docs/demo/normal.csv) |
| Physical commissioning | [Calibration worksheet](docs/calibration_worksheet.csv) (blank; must be completed with real measurements) |

## Design snapshot

- Three controlled axes: base yaw, shoulder pitch, elbow flexion.
- 85 mm upper link and 65 mm forearm; 150 × 130 mm base.
- 15 unique custom printable designs (14 types used in the assembly plus one fit coupon).
- Arduino Uno + three standard-size positional feedback servos (Adafruit #1404 / D125F).
- Low-speed command profiles, endpoint bounds, explicit arm/disarm, motion demo, ADC feedback logging, stop-input and tracking-fault latching.
- No motion on startup; calibration is deliberately locked until measured endpoints are entered.

## Quick start (digital only)

1. Download and extract CAD archive and open the assembly in STEP-capable CAD.
2. Review the [build guide](docs/BUILD_GUIDE.md) and do not print the full arm until the interface coupon is measured.
3. On macOS/Linux with a C++ compiler, run `bash tests/run_tests.sh`. For reproducible synthetic motion, compile `tests/simulate.cpp` with C++11 and provide two output CSV filenames.
4. **For physical use:** select Uno in Arduino IDE, install the official Servo library and compile both sketches. Follow the separate calibration steps and physical stop/power instructions before enabling motion. The supplied configuration cannot arm until measured values are entered.

## Verified development results

| Digital check | Result |
|---|---|
| STEP re-import and solid validity | 15 passed |
| STL closed-edge incidence | 15 passed |
| Sampled rigid-body pose interference | 27 poses, no overlaps above 0.1 mm³ |
| Portable control tests and sketch host-mock checks | 20 passed |
| Synthetic motion example | Completed 12.40 s; blocked yaw latched tracking fault at 2.70 s |

These are numerical and software results only. The target Arduino toolchain was not present, so the sketches were host-tested with mock Arduino interfaces, not compiled for the real AVR target. No printing, real motor operation, physical wiring, electrical/clinical safety validation, or continuous collision sweep was performed. Purchased-part models are approximate; actual dimensions, powered current and mechanical fit require verification. The motor disconnect and support cradle are required bench precautions, not a certified fail-safe system.

## References

- [Adafruit D125F feedback servo](https://www.adafruit.com/product/1404) and [datasheet](https://cdn-shop.adafruit.com/product-files/1404/D125F_Servo_Data.pdf)
- [Arduino Uno R3](https://docs.arduino.cc/hardware/uno-rev3/)
- [Arduino Servo library](https://github.com/arduino-libraries/Servo) and [servo power guidance](https://docs.arduino.cc/learn/electronics/servo-motors/)
- [SKF 608 bearing dimensions](https://www.skf.com/hr/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-608)

The design uses fictional demonstration motion and no patient data. Review, modify, build safely, and document the steps you personally perform before presenting the project as working hardware.
