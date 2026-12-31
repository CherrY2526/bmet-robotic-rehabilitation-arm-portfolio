// Host-only fictional plant uses the actual controller core.
// It is not a servo dynamic model validated against hardware.
#include "../firmware/RehabArm/control.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <cmath>
using namespace rehab;
constexpr Settings S={{{-35,35,0,1300,1700,180,320},{55,95,75,1400,1700,220,300},{15,65,40,1700,1350,315,215}},true};
Raw sample(Pose p) {
    Raw r{};
    for(int i=0;i<N;i++){const Axis& a=S.axis[i];r.a[i]=int(lerp(a.adcLo,a.adcHi,(p.q[i]-a.lo)/(a.hi-a.lo))+.5f);}
    return r;
}
const Pose points[]={{{0,75,40}},{{-25,65,20}},{{0,90,55}},{{25,75,35}},{{0,75,40}}};
void run(const char* filename,bool blocked) {
    Controller c(S);Pose plant=home(S);c.arm(sample(plant),true,0);
    c.request(points[0]);int segment=0;uint32_t since=0;bool hold=false;bool done=false;
    std::ofstream f(filename);
    f<<"time_s,state,fault,yaw_cmd,shoulder_cmd,elbow_cmd,yaw_est,shoulder_est,elbow_est\n";
    f<<std::fixed<<std::setprecision(3);
    uint32_t faultTime=0,doneTime=0;float maxError=0;
    for(uint32_t t=20;t<=30000;t+=20){
        // First order response with an arbitrary 0.15s time constant.
        if(c.state==ARMED) for(int i=0;i<N;i++) if(!(blocked&&i==0&&t>=1200))
            plant.q[i]+=(c.commanded.q[i]-plant.q[i])*.02f/.15f;
        c.tick(sample(plant),true,t);
        for(int i=0;i<N;i++) maxError=std::max(maxError,absf(c.commanded.q[i]-c.measured.q[i]));
        if(c.state==FAULT && !faultTime){faultTime=t;}
        if(c.settled() && !done){
            if(!hold){since=t;hold=true;}
            else if(t-since>=1000){
                hold=false;
                if(++segment==5){done=true;doneTime=t;}else c.request(points[segment]);
            }
        } else if(!done) hold=false;
        if(t%100==0||faultTime==t||doneTime==t) {
            f<<t/1000.f<<','<<int(c.state)<<','<<int(c.reason);
            for(float q:c.commanded.q)f<<','<<q;
            for(float q:c.measured.q)f<<','<<q;
            f<<'\n';
        }
        if(faultTime||done)break;
    }
    std::cout<<filename<<" completion_ms="<<doneTime<<" tracking_fault_ms="<<faultTime<<" max_command_estimate_difference_deg="<<std::fixed<<std::setprecision(2)<<maxError<<'\n';
}
int main(int argc,char** argv){
    if(argc!=3){std::cerr<<"Usage: simulate normal.csv blocked.csv\n";return 1;}
    run(argv[1],false);run(argv[2],true);
}
