#include "../firmware/RehabArm/control.hpp"
#include "../firmware/RehabArm/calibration.hpp"
#include <cstdio>
#include <cstdlib>
using namespace rehab;
// Synthetic calibration for tests only. These values must never drive a servo.
constexpr Settings S={{{-35,35,0,1300,1700,180,320},{55,95,75,1400,1700,220,300},
                      {15,65,40,1700,1350,315,215}},true};
void check(bool b,const char* name) { if(!b){std::fprintf(stderr,"FAIL %s\n",name);std::exit(1);} std::printf("PASS %s\n",name); }
Raw rawFor(Pose p) {
    Raw r{};
    for(int i=0;i<N;i++) { const Axis& a=S.axis[i];r.a[i]=int(lerp(a.adcLo,a.adcHi,(p.q[i]-a.lo)/(a.hi-a.lo))+.5f); }
    return r;
}
Parsed parseText(const char* s) { char b[90];strncpy(b,s,sizeof(b));b[sizeof(b)-1]='\0';return parse(b); }
int main() {
    Controller locked(CALIBRATION);
    Raw mid=rawFor(home(S));
    check(!locked.configOk()&&!locked.arm(mid,true,0),"factory calibration lock");
    check(validAxis(S.axis[2]) && pulse(S.axis[2],15)==1700 && pulse(S.axis[2],65)==1350 &&
          absf(decode(S.axis[2],265)-40)<.01,"reversed endpoint mapping");
    Controller c(S);
    check(!c.arm(mid,false,0) && c.state==DISARMED,"no arm with stop loop open");
    check(!c.arm({{0,260,265}},true,0),"no arm with invalid feedback");
    check(c.arm(mid,true,0)&&near(c.commanded,home(S),.1)&&near(c.target,c.commanded,.01),"arm at sensed pose without deliberate movement");
    check(!c.request({{36,75,40}}) && !c.request({{0,54,40}}) && !c.request({{0,75,66}}),"all joint limits enforced");
    check(c.request({{25,90,55}}),"valid target accepted");
    Pose before=c.commanded;c.tick(mid,true,500);
    check(absf(c.commanded.q[0]-before.q[0]-.30f)<.01,"late loop step cannot jump");
    c.tick(mid,true,501);
    check(absf(c.commanded.q[0]-before.q[0]-.30f)<.01,"minimum tick period");
    c.tick(mid,false,502);
    check(c.state==FAULT&&c.reason==STOP_LOOP&&!c.arm(mid,true,503)&&!c.clear(false),"open loop latches fault");
    check(c.clear(true)&&c.state==DISARMED&&c.arm(mid,true,600),"clear requires disarm and explicit rearm");
    c.tick({{1023,260,265}},true,621);
    check(c.state==FAULT&&c.reason==SENSOR_RANGE,"feedback rail fault");
    check(c.clear(true)&&c.arm(mid,true,1000),"rearm after invalid sensor corrected");
    c.request({{35,95,65}});
    for(uint32_t t=1020;t<5000;t+=20) c.tick(mid,true,t);
    check(c.state==FAULT&&c.reason==TRACKING,"persistent tracking mismatch faults");
    Controller follow(S);follow.arm(mid,true,0);follow.request({{-25,65,20}});
    for(uint32_t t=20;t<5000;t+=20) follow.tick(rawFor(follow.commanded),true,t);
    check(follow.state==ARMED&&follow.settled(),"synthetic good tracking settles");
    follow.trip(USER_STOP);check(follow.state==FAULT&&!follow.request(home(S)),"software stop inhibits motion");
    Controller wrap(S);wrap.arm(mid,true,0xfffffffaU);wrap.request({{25,75,40}});
    wrap.tick(mid,true,20U);check(wrap.commanded.q[0]>.29f&&wrap.commanded.q[0]<.31f,"millis wraparound");
    check(parseText("MOVE -10 75 40").cmd==MOVE && parseText("ARM").cmd==ARM &&
          parseText("MOVE 0 75 40 extra").cmd==INVALID && parseText("MOVE nan 70 30").cmd==INVALID &&
          parseText("STOP garbage").cmd==INVALID && parseText("MOVE 0 75").cmd==INVALID,"strict parser");
    std::puts("18 host logic checks passed.");
}
