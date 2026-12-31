# Verification plan and bench record

## Digital checks already executed

- 15 custom single-body STEP models re-imported, matching source volumes.
- 15 binary STL meshes passed finite, nondegenerate triangle and closed welded-edge incidence tests.
- 27 nominal poses on a 3 × 3 × 3 joint grid: no inspected rigid-body overlap above 0.1 mm³. Approximate purchased envelopes are included except matching shaft/horn pairs. This is not a continuous collision or tolerance-stack check; fasteners and cables are omitted.
- 18 portable C++ control assertions + 2 Arduino sketch host-mock checks passed. Actual Uno/AVR compilation is not performed in this workspace.
- Two host simulations use fictional first-order motor response. Normal demo reached final hold at 12.40 s (max command-to-estimate difference 2.50°); simulated yaw blockage latched tracking fault at 2.70 s (max difference 24.00°). No hardware data.

## Required physical bench checks — NOT RUN

| ID | Test | Proposed bench acceptance criterion | Actual / result |
|---|---|---|---|
| B01 | Measure servo and bearing interfaces, print P15 | Secure clearance without forcing; adjust dimensions from measurements | Not run |
| B02 | Check each printed joint and base | No cracks, delamination, loose fastener or bind; base secured | Not run |
| B03 | Dry assembly and cable sweep | No collision, pinch or tension in cable loops; verify with actual fasteners and guarding | Not run |
| B04 | Single servo supply voltage/current | Within purchased spec; measured peak within each supply, switch, wire, connector, distribution rating | Not run |
| B05 | Feedback divider and ADC | Node remains inside Uno ADC supply range under all measured conditions; disconnect read invalid | Not run |
| B06 | Endpoint and midpoint calibration | Measured endpoint+midpoint angles recorded; provisional midpoint error ≤ 5° unloaded | Not run |
| B07 | Compile both sketches with actual Arduino IDE/AVR target | Build for Uno succeeds; firmware upload and serial boot log verified | Not run |
| B08 | One-axis unloaded sweep | Actual vs estimated angle logged; no stalls; position reaches limited target | Not run |
| B09 | NC loop open and software STOP | Output pulses detach and software fault latches; no automatic rearm | Not run |
| B10 | Separate rail disconnect | With supported arm, servo power is physically removed; no unexpected movement | Not run |
| B11 | Three-axis supervised motion | No dragging, excessive current/heat, collision, or unexpected feedback errors | Not run |
| B12 | Repetition | Five no-payload cycles with position/voltage/current logs and post-inspection | Not run |

Do not intentionally stall a real servo to test the tracking fault; simulate the fault electrically/software-only with motor rail off or through the host test. Do not rely on a hobby servo to hold a load when PWM or power is removed. Acceptance thresholds are planned educational goals, not safety or clinical standards.

## Evidence to collect

Add a dated log, printer material/settings, actual part measurements, firmware revision and Arduino build output, calibration worksheet, CSV serial logs, photos of secured assembly and a supervised video. Note failed tests and corrective design changes. Do not claim physical tests until performed.
