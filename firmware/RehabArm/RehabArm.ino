#include <Servo.h>
#include "control.hpp"
#include "calibration.hpp"

using namespace rehab;
const uint8_t SERVO_PIN[N]={9,10,11};
const uint8_t FEEDBACK_PIN[N]={A0,A1,A2};
const uint8_t STOP_PIN=2; // normally-closed loop to GND; open => fault
Servo servos[N];
Controller controller(CALIBRATION);
bool attached=false, demo=false, holding=false;
uint8_t demoIndex=0, length=0;
bool overflow=false;
char input[80];
uint32_t lastTelemetry=0, holdSince=0;
const Pose demoPoints[]={{{0,75,40}},{{-25,65,20}},{{0,90,55}},{{25,75,35}},{{0,75,40}}};
const uint8_t DEMO_COUNT=sizeof(demoPoints)/sizeof(demoPoints[0]);

bool stopClosed() { return digitalRead(STOP_PIN)==LOW; }
Raw feedback() {
    Raw r{};
    for(uint8_t i=0;i<N;i++) {
        analogRead(FEEDBACK_PIN[i]); // discard first reading after mux change
        long sum=0;
        for(uint8_t j=0;j<4;j++) sum+=analogRead(FEEDBACK_PIN[i]);
        r.a[i]=int(sum/4);
    }
    return r;
}
void disableOutputs() {
    for(uint8_t i=0;i<N;i++) servos[i].detach();
    attached=false; demo=false; holding=false;
}
void applyOutputs() {
    if(controller.state!=ARMED || !stopClosed()) { disableOutputs(); return; }
    if(!attached) {
        for(uint8_t i=0;i<N;i++) {
            // Prime pulse width before attaching and write again immediately.
            servos[i].writeMicroseconds(controller.output(i));
            servos[i].attach(SERVO_PIN[i],1100,1900);
            servos[i].writeMicroseconds(controller.output(i));
        }
        attached=true;
    }
    for(uint8_t i=0;i<N;i++) servos[i].writeMicroseconds(controller.output(i));
}
const char* stateName() {
    switch(controller.state) { case ARMED:return "ARMED"; case FAULT:return "FAULT"; default:return "DISARMED"; }
}
void telemetry(const Raw& raw,uint32_t now) {
    Serial.print(F("DATA,")); Serial.print(now); Serial.print(',');
    Serial.print(stateName()); Serial.print(','); Serial.print(int(controller.reason));
    for(uint8_t i=0;i<N;i++) { Serial.print(','); Serial.print(controller.commanded.q[i],2); }
    for(uint8_t i=0;i<N;i++) {
        Serial.print(',');
        if(controller.configOk() && sensorPlausible(CALIBRATION.axis[i],raw.a[i])) Serial.print(decode(CALIBRATION.axis[i],raw.a[i]),2);
        else Serial.print(F("NA"));
    }
    for(uint8_t i=0;i<N;i++) { Serial.print(','); Serial.print(raw.a[i]); }
    Serial.println();
}
void runDemo(uint32_t now) {
    if(!demo) return;
    if(controller.state!=ARMED) { demo=false; holding=false; return; }
    if(!controller.settled()) { holding=false; return; }
    if(!holding) { holding=true; holdSince=now; return; }
    if(uint32_t(now-holdSince)<1000u) return;
    holding=false;
    if(++demoIndex>=DEMO_COUNT) { demo=false; Serial.println(F("OK DEMO COMPLETE")); return; }
    if(!controller.request(demoPoints[demoIndex])) { controller.trip(CONFIG); disableOutputs(); }
}
void command(char* line) {
    Parsed p=parse(line);
    Raw raw=feedback();
    switch(p.cmd) {
      case ARM:
        if(controller.arm(raw,stopClosed(),millis())) { Serial.println(F("OK ARMED")); }
        else Serial.println(F("ERR ARM: calibration, closed stop loop and in-range feedback required"));
        break;
      case HOME: case MOVE:
        demo=false; holding=false;
        if(controller.request(p.cmd==HOME?home(CALIBRATION):p.pose)) Serial.println(F("OK TARGET"));
        else Serial.println(F("ERR TARGET: disarmed or outside configured range"));
        break;
      case DEMO:
        if(controller.request(demoPoints[0])) { demo=true; demoIndex=0; holding=false; Serial.println(F("OK DEMO")); }
        else Serial.println(F("ERR DEMO: arm first"));
        break;
      case STOP:
        controller.trip(USER_STOP); disableOutputs(); Serial.println(F("OK STOP LATCHED")); break;
      case CLEAR:
        if(controller.clear(stopClosed())) Serial.println(F("OK DISARMED; ARM required"));
        else Serial.println(F("ERR CLEAR: close stop loop and be in fault state"));
        break;
      case STATUS: telemetry(raw,millis()); break;
      default: Serial.println(F("ERR use ARM | HOME | MOVE yaw shoulder elbow | DEMO | STOP | CLEAR | STATUS"));
    }
}
void pollSerial() {
    // Limit work per loop so queued input cannot starve the physical stop check.
    for(uint8_t count=0;count<16 && Serial.available();count++) {
        char c=char(Serial.read());
        if(c=='\n') {
            if(!overflow && length) { input[length]='\0'; command(input); }
            else if(overflow) Serial.println(F("ERR line too long"));
            overflow=false; length=0;
        } else if(c!='\r') {
            if(length<sizeof(input)-1 && !overflow) input[length++]=c;
            else overflow=true;
        }
    }
}
void setup() {
    pinMode(STOP_PIN,INPUT_PULLUP);
    pinMode(LED_BUILTIN,OUTPUT);
    disableOutputs();
    Serial.begin(115200);
    Serial.println(F("BMET arm prototype | output disabled until ARM"));
    Serial.println(F("DATA,ms,state,fault,yaw_cmd,shoulder_cmd,elbow_cmd,yaw_est,shoulder_est,elbow_est,yaw_adc,shoulder_adc,elbow_adc"));
}
void loop() {
    const uint32_t now=millis();
    if(!stopClosed()) { controller.tick(Raw{},false,now); if(attached) disableOutputs(); }
    Raw r=feedback();
    controller.tick(r,stopClosed(),now);
    if(controller.state!=ARMED && attached) disableOutputs();
    pollSerial();
    runDemo(now);
    if(!stopClosed()) { controller.tick(Raw{},false,now); if(attached) disableOutputs(); }
    applyOutputs();
    digitalWrite(LED_BUILTIN,controller.state==ARMED?HIGH:LOW);
    if(uint32_t(now-lastTelemetry)>=200u && Serial.availableForWrite()>=48) { lastTelemetry=now; telemetry(r,now); }
}
