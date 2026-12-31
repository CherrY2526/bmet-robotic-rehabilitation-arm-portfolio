#pragma once
// Portable motion and fault logic, shared by Arduino firmware and host tests.
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

namespace rehab {
constexpr uint8_t N = 3;
enum State : uint8_t { DISARMED, ARMED, FAULT };
enum Fault : uint8_t { NONE, STOP_LOOP, USER_STOP, SENSOR_RANGE, TRACKING, CONFIG };
enum Command : uint8_t { INVALID, ARM, HOME, MOVE, DEMO, STOP, CLEAR, STATUS };
struct Pose { float q[N]; };
struct Raw { int a[N]; };
struct Axis {
    float lo, hi, home;
    int pulseLo, pulseHi;  // measured endpoint pulses (may be reversed)
    int adcLo, adcHi;      // measured ADC at those physical endpoints (may be reversed)
};
struct Settings { Axis axis[N]; bool calibrated; };
struct Parsed { Command cmd; Pose pose; };
inline float absf(float x) { return x < 0 ? -x : x; }
inline int mini(int a,int b) { return a < b ? a : b; }
inline int maxi(int a,int b) { return a > b ? a : b; }
inline float clamp(float x,float lo,float hi) { return x < lo ? lo : x > hi ? hi : x; }
inline bool finite(float x) { return isfinite(x); }
inline float lerp(float a,float b,float t) { return a+(b-a)*t; }
inline bool validAxis(const Axis& a) {
    return finite(a.lo) && finite(a.hi) && finite(a.home) && a.hi>a.lo &&
        a.home>=a.lo && a.home<=a.hi &&
        mini(a.pulseLo,a.pulseHi)>=1100 && maxi(a.pulseLo,a.pulseHi)<=1900 &&
        abs(a.pulseHi-a.pulseLo)>=30 &&
        mini(a.adcLo,a.adcHi)>=12 && maxi(a.adcLo,a.adcHi)<=1011 &&
        abs(a.adcHi-a.adcLo)>=25;
}
inline float decode(const Axis& a,int raw) {
    return lerp(a.lo,a.hi,float(raw-a.adcLo)/float(a.adcHi-a.adcLo));
}
inline int pulse(const Axis& a,float q) {
    float t=(clamp(q,a.lo,a.hi)-a.lo)/(a.hi-a.lo);
    return int(lerp(float(a.pulseLo),float(a.pulseHi),t)+0.5f);
}
inline bool sensorPlausible(const Axis& a,int raw) {
    return raw >= 8 && raw <= 1015 &&
        raw >= mini(a.adcLo,a.adcHi)-12 && raw <= maxi(a.adcLo,a.adcHi)+12;
}
inline bool within(const Settings& s,const Pose& p) {
    for(uint8_t i=0;i<N;i++) if(!finite(p.q[i]) || p.q[i]<s.axis[i].lo || p.q[i]>s.axis[i].hi) return false;
    return true;
}
inline Pose home(const Settings& s) {
    return {{s.axis[0].home,s.axis[1].home,s.axis[2].home}};
}
inline bool near(const Pose& a,const Pose& b,float eps) {
    for(uint8_t i=0;i<N;i++) if(absf(a.q[i]-b.q[i])>eps) return false;
    return true;
}
// Bounded ASCII parser; no heap allocations via Arduino String.
inline Parsed parse(char* line) {
    Parsed p{INVALID,{{0,0,0}}};
    char* save=nullptr;
    char* cmd=strtok_r(line," \t\r",&save);
    if(!cmd) return p;
    if(!strcmp(cmd,"ARM")) p.cmd=ARM;
    else if(!strcmp(cmd,"HOME")) p.cmd=HOME;
    else if(!strcmp(cmd,"DEMO")) p.cmd=DEMO;
    else if(!strcmp(cmd,"STOP")) p.cmd=STOP;
    else if(!strcmp(cmd,"CLEAR")) p.cmd=CLEAR;
    else if(!strcmp(cmd,"STATUS")) p.cmd=STATUS;
    else if(!strcmp(cmd,"MOVE")) {
        p.cmd=MOVE;
        for(uint8_t i=0;i<N;i++) {
            char* token=strtok_r(nullptr," \t\r",&save);
            if(!token) { p.cmd=INVALID; return p; }
            char* end=nullptr;
            p.pose.q[i]=float(strtod(token,&end));
            if(end==token || *end!='\0' || !finite(p.pose.q[i])) { p.cmd=INVALID; return p; }
        }
    }
    if(strtok_r(nullptr," \t\r",&save)) p.cmd=INVALID;
    return p;
}

class Controller {
public:
    explicit Controller(const Settings& s): settings(s), commanded(home(s)), target(home(s)), measured(home(s)) {}
    bool configOk() const {
        if(!settings.calibrated) return false;
        for(uint8_t i=0;i<N;i++) if(!validAxis(settings.axis[i])) return false;
        return true;
    }
    bool read(const Raw& raw) {
        if(!configOk()) return false;
        for(uint8_t i=0;i<N;i++) {
            if(!sensorPlausible(settings.axis[i],raw.a[i])) return false;
        }
        for(uint8_t i=0;i<N;i++) measured.q[i]=decode(settings.axis[i],raw.a[i]);
        return true;
    }
    bool arm(const Raw& raw,bool loopClosed,uint32_t now) {
        if(state!=DISARMED || !loopClosed || !configOk() || !read(raw) || !within(settings,measured)) return false;
        commanded=measured;
        target=commanded; // engage at sensed position, no deliberate move to home
        lastStep=now; armTime=now; badTracking=false; state=ARMED; reason=NONE;
        return true;
    }
    void trip(Fault f) { state=FAULT; reason=f; target=commanded; badTracking=false; }
    bool clear(bool loopClosed) {
        if(state!=FAULT || !loopClosed) return false;
        state=DISARMED; reason=NONE; return true;
    }
    bool request(const Pose& q) {
        if(state!=ARMED || !within(settings,q)) return false;
        target=q; return true;
    }
    // The NC input is checked every loop; time-limited 20 ms motion ticks.
    void tick(const Raw& raw,bool loopClosed,uint32_t now) {
        if(!loopClosed) { if(state!=FAULT) trip(STOP_LOOP); return; }
        if(state!=ARMED) { read(raw); return; }
        if(!read(raw)) { trip(SENSOR_RANGE); return; }
        if(uint32_t(now-lastStep)>=20u) {
            lastStep=now; // intentionally no catching up after an interrupted loop
            constexpr float step=0.30f; // 15 degrees/s maximum command rate
            for(uint8_t i=0;i<N;i++) commanded.q[i]+=clamp(target.q[i]-commanded.q[i],-step,step);
        }
        if(uint32_t(now-armTime)<1000u) return;  // startup tracking grace
        if(!near(commanded,measured,12.0f)) {
            if(!badTracking) { badTracking=true; trackingSince=now; }
            else if(uint32_t(now-trackingSince)>=800u) trip(TRACKING);
        } else badTracking=false;
    }
    int output(uint8_t i) const { return pulse(settings.axis[i],commanded.q[i]); }
    bool settled() const { return state==ARMED && near(commanded,target,.02f) && near(measured,target,4.0f); }
    State state=DISARMED; Fault reason=NONE;
    Settings settings; Pose commanded,target,measured;
private:
    uint32_t lastStep=0,armTime=0,trackingSince=0;
    bool badTracking=false;
};
}
