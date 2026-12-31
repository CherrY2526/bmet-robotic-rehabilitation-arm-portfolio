#pragma once
#include "Arduino.h"
class Servo {
    bool active=false;
public:
    uint8_t attach(int,int=544,int=2400){if(!active){active=true;++mock::attached;}return 1;}
    void detach(){if(active){active=false;--mock::attached;}}
    void writeMicroseconds(int){}
};
