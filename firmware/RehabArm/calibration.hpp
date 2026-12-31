#pragma once
#include "control.hpp"
// Deliberately locked: no guessed feedback calibration can enable arm motion.
// Replace the zeroes with measured endpoint pulse/ADC values from YOUR hardware.
// Only set calibrated=true after verifying geometry, directions and raw readings.
constexpr rehab::Settings CALIBRATION = {{
    // q_lo, q_hi, q_home, pulse_lo, pulse_hi, adc_lo, adc_hi
    { -35.0f, 35.0f,  0.0f, 0, 0, 0, 0 }, // base yaw
    {  55.0f, 95.0f, 75.0f, 0, 0, 0, 0 }, // upper link absolute pitch
    {  15.0f, 65.0f, 40.0f, 0, 0, 0, 0 }  // elbow flexion (forearm pitch = shoulder-elbow)
}, false};
