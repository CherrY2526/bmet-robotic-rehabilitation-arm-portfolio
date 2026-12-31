#include "mock_arduino/Arduino.h"
#include <cassert>
#include <iostream>
namespace mock {uint32_t clock=0; bool closed=true; int adc[3]={250,250,250}; int attached=0;}
SerialMock Serial;
#ifdef TEST_CALIBRATION
#include "../firmware/ServoCalibration/ServoCalibration.ino"
#else
#include "../firmware/RehabArm/RehabArm.ino"
#endif
int main(){
    setup();assert(mock::attached==0);
    Serial.push("ARM\n");loop();
#ifdef TEST_CALIBRATION
    assert(mock::attached==1);Serial.push("SET 1600\n");loop();assert(pulseUs==1500);
    Serial.push("SET 1525\n");loop();assert(pulseUs==1525);
    mock::closed=false;loop();assert(mock::attached==0);
    std::cout<<"PASS calibration sketch host integration (increment limit, open loop detach)\n";
#else
    assert(mock::attached==0&&controller.state==DISARMED);
    Serial.push("MOVE 0 75 40\n");loop();assert(mock::attached==0);
    mock::closed=false;loop();assert(controller.state==FAULT);
    mock::closed=true;Serial.push("CLEAR\n");loop();assert(controller.state==DISARMED);
    std::cout<<"PASS main sketch host integration (factory lock, stop latch, clear)\n";
#endif
}
