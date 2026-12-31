# Wiring and signal assignments

![External servo power, common ground and three feedback dividers](../media/wiring.png)

| Net | Uno connection | External component |
|---|---|---|
| Yaw command | D9 | Yaw servo signal |
| Shoulder command | D10 | Shoulder servo signal |
| Elbow command | D11 | Elbow servo signal |
| Yaw measured shaft position | A0 | Yaw fourth feedback lead via divider / filter |
| Shoulder measured shaft position | A1 | Shoulder fourth feedback lead via divider / filter |
| Elbow measured shaft position | A2 | Elbow fourth feedback lead via divider / filter |
| Stop loop | D2 (internal pull-up) | Dry normally-closed contact to common ground |
| Reference | GND | Star ground common with external 5 V DC supply |
| Logic power | USB | Computer or approved USB supply |
| Servo power | **No connection to Uno 5 V pin** | Separate regulated nominal 5 V supply, rated switch, protection and DC distribution |

Repeat the divider for each servo: fourth feedback lead → 47 kΩ (1%) → ADC node → 47 kΩ (1%) → common GND. Place a 100 nF capacitor from ADC node to ground near Arduino. Approximate ratio 1/2 and time constant 2.35 ms for an ideal low-impedance source; actual feedback potentiometer impedance and bus voltage can affect the reading. The firmware reads repeatedly and requires measured calibration under the same power and ADC conditions. Verify actual output and divider voltage with a meter first. A disconnected wire should tend toward ground through the lower resistor, but not every failure is detectable.

The D125F feedback wire supplies an analog position signal; it measures the servo's internal output-shaft position, not motion of an independently instrumented mechanical linkage. The inner servo loop holds position; Arduino uses bounded slew-rate commands and supervisory feedback, not clinical force control. Wire colors vary—identify the actual manufacturer's pinout.

A regulated 5 V 5 A adapter is a **provisional** size, not verified sufficient for three motors. Use an enclosed adapter, current-limited commissioning, supply/load measurements, and appropriately rated DC terminals, protection, disconnect and wiring. Bulk capacitance 470–1000 µF (≥10 V rating) may assist transient behavior; observe polarity and check supply response. Do not tie external +5 V to the Uno's 5 V pin, and do not carry servo current through a solderless breadboard. Power cut can permit gravity-driven drop; use a fixed bench support/catch.
