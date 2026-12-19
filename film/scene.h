#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
using F=float;
constexpr F PI=3.141592654f, D=PI/180;
inline F sq(F a){return a*a;}
inline F sat(F a){return clamp(a,0.f,1.f);}
inline F mix(F a,F b,F t){return a+(b-a)*t;}
inline F curve(F a,F b,F x){
    F t=sat((x-a)/(b-a));return t*t*(3-2*t);
}
inline F ease(F x){x=sat(x);return x<.5f?8*x*x*x*x:1-8*sq(sq(1-x));}
inline F fall(F x){return 1/(1+x*x);}
struct V {
    F x=0,y=0,z=0;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
    V operator*(F b)const{return {x*b,y*b,z*b};}
    V operator/(F b)const{return (*this)*(1/b);}
    V rx(F d)const{F c=cosf(d*D),s=sinf(d*D);return {x,c*y-s*z,s*y+c*z};}
    V ry(F d)const{F c=cosf(d*D),s=sinf(d*D);return {x*c+z*s,y,-x*s+z*c};}
    V rz(F d)const{F c=cosf(d*D),s=sinf(d*D);return {x*c-y*s,x*s+y*c,z};}
    F dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    V unit()const{return *this/sqrtf(max(1e-12f,dot(*this)));}
};
V lerp(V a,V b,F t){return a+(b-a)*t;}
const V cyan={.04,.88,1},white={1,1,1};
struct Transform{
    V pivot,delta,rot;
    V vector(V n) const {return n.rx(rot.x).ry(rot.y).rz(rot.z);}
    V point(V p) const {return vector(p-pivot)+pivot+delta;}
};
struct Scene{
    F t,az=-146,el=41,roll=0,width=105,dist=305,cy=.506,ex=0,spin=0,lit=1,cad=0,flash=0,phase=0;
    V target={0,0,18};
    V right,up,eye;
    array<Transform,21> m{};
    bool hidden[21]={};
    Scene(F tm):t(tm){
        if(t<2.5){
            F k=t/2.5;
            az=-104-45*k;el=16+25*k;roll=12-24*k;
            width=73+55*(1-sq(1-k));dist=221+69*k;
            cy=.435;target={0,-15*(1-k),20};
            lit=.22+.78*curve(.05,.78,t);
            phase=-1.6+2.55*k;
        }else if(t<5){
            cad=1;
        }else if(t<10.5){
            F k=(t-5)/5.5;
            az=-180+77*k+8*curve(5,6.5,t);
            el=87-53*curve(5,7.45,t)-11*k;
            roll=-8*sinf(k*PI);
            width=99+14*k+34*curve(5.9,7.6,t)+47*curve(6.67,8.22,t);
            dist=375+90*k;cy=.49;
            ex=curve(6.4,9.1,t);
            target={0,4*ex,mix(17,14,ex)};
            cad=1-curve(5.64,6.46,t);
            spin=ex*172;phase=k;
        }else if(t<12.5){
            F k=(t-10.5)/2;
            az=-40-54*k;el=31-18*k;roll=-18+26*k;
            ex=1;width=41-7*k;dist=120;cy=.485;
            spin=172+210*(1-sq(1-k));phase=1.25*k;
            for(int g=1;g<=20;g++)hidden[g]=g!=20;
        }else if(t<14.5){
            F k=(t-12.5)/2;
            az=-127+50*k;el=65-29*k;roll=5-20*k;
            ex=1;width=44+30*k;dist=160;cy=.545;
            target=lerp({2,-18,9},{0,-5,7},k);
            phase=-.55+1.8*k;
            for(int g:{1,2,3,4,5,8,9,10,12,13,14,15,16,17,18,20})hidden[g]=true;
        }else if(t<15.5){
            F k=t-14.5;
            az=-80+86*k;el=-59-16*k;roll=13;
            ex=1;width=36-10*k;dist=115;cy=.5;
            for(int g=1;g<=20;g++)hidden[g]=g!=19;
        }else if(t<19){
            F k=(t-15.5)/3.5;
            ex=1-curve(15.95,18.48,t);
            az=-49-95*k;el=31+20*k;roll=-5+12*k;
            width=202-14*k-62*curve(16.85,18.35,t);
            target={0,4*ex,mix(18,14,ex)};
            dist=300+155*ex;cy=.49;
            spin=135*ex;phase=k;
        }else{
            F k=sat((t-19)/3);
            az=-158+27*(1-sq(1-k));el=57-19*k;
            roll=-7+7*k;cy=.407+.025*k;width=122+17*k;
            dist=322+24*k;phase=.45+1.12*k;
        }
        for(float cut:{2.5f,5.f,10.5f,12.5f,14.5f,15.5f,19.f}){
            flash+=.25f*fall((t-cut)/.038);
        }
        F a=az*D,b=el*D,c=roll*D;
        eye={sinf(a)*cosf(b),cosf(a)*cosf(b),sinf(b)};
        V h={-cosf(a),sinf(a),0},v=eye.cross(h);
        right=h*cosf(c)+v*sinf(c);up=v*cosf(c)-h*sinf(c);
        auto slot=[&](int g,F delay,V p,V d,V rot){
            F q=curve(delay,delay+.65,ex);
            m[g]={p,d*q,rot*q};
        };
        slot(1,0,{0,-29,24},{1,-12,67},{-10,3,-6});
        for(int i=0;i<2;i++){
            F s=i?1.f:-1.f;
            slot(2+i,.025+.048*i,{s*14,30,22},{s*10,9,71+7*s},{6,s*14,-s*9});
            slot(4+i,.08,{s*26,0,12},{s*25,-3,40.f+13*(1-i)},{0,11*s,0});
            slot(8+i,.0,{-28,5.f+13*i,16},{-39,4.f*i-2,56.f+3*i},{-5,8,-8});
            slot(16+i,.31,{15*s,40,11},{s*10,9,19},{0,s*8,s*9});
        }
        slot(6,.065,{0,0,2},{0,0,-56},{0,0,0});
        slot(7,0,{0,0,0},{0,0,-88},{0,0,0});
        slot(10,.12,{0,9,30},{0,-4,43},{11,0,0});
        slot(18,.275,{-8,32,17},{-7,-4,14},{0,-7,0});
        slot(19,.18,{0,0,4},{0,0,-27},{0,0,0});
        slot(20,.17,{0,32,20.5},{0,8,34},{0,-5,0});
        m[20].rot.x=spin;
        for(int i=0;i<4;i++){
            F s=i%2?1:-1;
            slot(12+i,.13+i*.04,{(i<2?16:21)*s,i<2?-34.f:28.f,7},{s*5,i<2?-2.f:-8.f,29+i*3.f},{0,0,590});
        }
        if(t>=10.5 && t<12.5)target=m[20].point({0,32,20.5});
        if(t>=14.5 && t<15.5)target=m[19].point({0,0,3});
    }
};
