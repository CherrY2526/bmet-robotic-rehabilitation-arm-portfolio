// Single-servo bench calibration ONLY. Disconnect linkages and other servos.
// Start with a restrained empty test horn, at mid-position, and external 5 V rail.
// NC logic loop D2-GND; a separate physical DC disconnect remains required.
#include <Servo.h>
#include <stdlib.h>
#include <string.h>
Servo servo;
bool armed=false;
char line[32];
uint8_t used=0;
bool tooLong=false;
const uint8_t STOP_PIN=2;
int pulseUs=1500;
uint32_t last=0;
bool closed() { return digitalRead(STOP_PIN)==LOW; }
void detach() { servo.detach(); armed=false; }
void handle() {
    if(!strcmp(line,"STOP")) { detach(); Serial.println(F("DISARMED")); return; }
    if(!strcmp(line,"ARM") && closed()) {
        pulseUs=1500; servo.writeMicroseconds(pulseUs); servo.attach(9,1100,1900);
        servo.writeMicroseconds(pulseUs); armed=true; Serial.println(F("ARMED AT 1500us")); return;
    }
    if(!strncmp(line,"SET ",4) && armed && closed()) {
        char* end; long v=strtol(line+4,&end,10);
        if(end!=line+4 && *end=='\0' && v>=1100 && v<=1900 && labs(v-pulseUs)<=25) {
            pulseUs=int(v); servo.writeMicroseconds(pulseUs); Serial.println(F("OK")); return;
        }
    }
    Serial.println(F("ERR: ARM, then SET 1100..1900 in <=25us increments, or STOP"));
}
void setup() {
    pinMode(STOP_PIN,INPUT_PULLUP);
    Serial.begin(115200);
    detach();
    Serial.println(F("BENCH ONLY: one unloaded servo; ARM, SET us, STOP. Confirm feedback voltage first."));
}
void loop() {
    if(!closed()) detach();
    for(uint8_t i=0;i<12 && Serial.available();i++) {
        char c=char(Serial.read());
        if(c=='\n') {
            if(!tooLong && used) { line[used]='\0';handle(); }
            else if(tooLong) Serial.println(F("ERR line too long"));
            used=0;tooLong=false;
        } else if(c!='\r') {
            if(used<sizeof(line)-1 && !tooLong) line[used++]=c; else tooLong=true;
        }
    }
    if(armed && !closed()) detach();
    uint32_t now=millis();
    if(uint32_t(now-last)>=250u) {
        last=now;
        analogRead(A0);
        Serial.print(F("CAL,"));Serial.print(armed?pulseUs:0);Serial.print(',');Serial.println(analogRead(A0));
    }
}
