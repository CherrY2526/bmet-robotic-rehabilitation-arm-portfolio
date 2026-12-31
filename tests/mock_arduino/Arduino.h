#pragma once
// Minimal host-only interface stub. Not an AVR core; never use on hardware.
#include <stdint.h>
#include <string>
#include <sstream>
#include <deque>
#include <iomanip>
constexpr uint8_t A0=14,A1=15,A2=16,LED_BUILTIN=13,INPUT_PULLUP=2,OUTPUT=1,HIGH=1,LOW=0;
#define F(x) x
namespace mock { extern uint32_t clock; extern bool closed; extern int adc[3]; extern int attached; }
inline uint32_t millis(){return mock::clock;}
inline void pinMode(uint8_t,uint8_t){}
inline int digitalRead(uint8_t){return mock::closed?LOW:HIGH;}
inline void digitalWrite(uint8_t,uint8_t){}
inline int analogRead(uint8_t p){return mock::adc[p-A0];}
class SerialMock {
public:
    void begin(long){}
    int available(){return int(queue.size());}
    int availableForWrite(){return 64;}
    int read(){int c=queue.front();queue.pop_front();return c;}
    void push(const char* s){while(*s)queue.push_back(*s++);}
    template<class T> void print(T x){out<<x;}
    void print(float x,int n){out<<std::fixed<<std::setprecision(n)<<x;}
    void println(){out<<'\n';}
    template<class T> void println(T x){print(x);println();}
    std::ostringstream out;
    std::deque<char> queue;
};
extern SerialMock Serial;
