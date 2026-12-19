#pragma once
#include "graphics.h"
#include <string>
constexpr const char *SANS="Space Grotesk",*MONO="DejaVu Sans Mono",*COND="Barlow Condensed";
struct Segment{int v,l;F x,y,a,b;};
vector<Segment> paths;
void readDrawing(){
    FILE* f=fopen("build/drawing.txt","r");
    if(!f){perror("Run mechanical/drawing.py");exit(1);}
    Segment e;
    while(fscanf(f,"%d %d %f %f %f %f",&e.v,&e.l,&e.x,&e.y,&e.a,&e.b)==6)paths.push_back(e);
    fclose(f);
}
struct Titles:Canvas{
    F t,scale;
    Titles(int w,int h,F time):Canvas(w,h),t(time),scale(w/1080.f){cairo_scale(c,scale,scale);}
    void type(string word,F x,F y,F size,V col=white,F alpha=1,F spacing=0,const char*font=SANS,F align=.5f,bool bold=true,F slant=0){
        if(alpha<=.001)return;
        cairo_save(c);color(col,sat(alpha));
        cairo_translate(c,x,y);
        if(slant)cairo_rotate(c,slant*D);
        cairo_select_font_face(c,font,0,bold?1:0);cairo_set_font_size(c,size);
        double e[6];F tw=0;
        for(char ch:word){
            char s[]={ch,0};cairo_text_extents(c,s,e);tw+=e[4]+spacing;
        }
        x=-(tw-spacing)*align;
        for(char ch:word){
            char s[]={ch,0};cairo_move_to(c,x,0);cairo_show_text(c,s);
            cairo_text_extents(c,s,e);x+=e[4]+spacing;
        }
        cairo_restore(c);
    }
    void lockup(F x,F y,F z,F alpha){
        color(white,alpha);shield(x-126*z,y-3*z,55*z);
        type("Elitedom",x-85*z,y+17*z,55*z,white,alpha,-1.9*z,SANS,0);
    }
    void model(F y,F alpha,F z){
        if(alpha<=0)return;
        cairo_save(c);cairo_translate(c,540,y);cairo_scale(c,z,z);
        type("FANG",-62,0,191,white,alpha,-5,SANS);
        type("V1",253,-58,70,cyan,alpha,0,SANS);
        cairo_restore(c);
    }
    void tick(F x,F y,F size,F alpha){
        color(cyan,alpha);line(x-size,y,x+size,y,1.3);line(x,y-size,x,y+size,1.3);
    }
    void grid(F alpha,F shift){
        for(int i=-14;i<=14;i++){
            F x=540+44*i+shift;
            color({.144,.63,.81},(i%4?.087f:.16f)*alpha);
            line(x,0,x,1920,1.2);
        }
        for(int i=-23;i<=23;i++){
            F y=960+44*i;
            color({.144,.63,.81},(i%4?.087f:.16f)*alpha);
            line(0,y,1080,y,1.2);
        }
        for(int x:{100,980})for(int y:{256,1664})tick(x+shift,y,9,alpha*.8);
    }
    void dim(F x,F y,F end,string val,F alpha,bool vertical=false){
        cairo_save(c);cairo_translate(c,x,y);
        if(vertical)cairo_rotate(c,-PI/2);
        color(cyan,alpha*.91f);
        F mid=end*.5;
        F gap=val.size()*10.5;
        line(0,0,mid-gap,0,1.6);line(mid+gap,0,end,0,1.6);
        for(F p:{0.f,end}){
            line(p,-10,p,10,1.7);line(p-6,6,p+6,-6,2.3);
        }
        type(val,mid,10,29,cyan,alpha,1.25,MONO,.5,false);
        cairo_restore(c);
    }
    void dxf(F t){
        F focus=curve(4.22,5,t);
        F alpha=1-curve(4.4,4.94,t);
        F k=mix(7.55,10.94,focus)+4*sq(1-curve(2.46,3.27,t));
        F y=mix(934,940,focus);
        F x=mix(397,540,focus);
        F profileX=714+400*focus;
        F draw=curve(2.4,3.27,t);
        grid(1,-17*(1-focus));
        for(auto e:paths){
            if(e.v==2)continue;
            F a=e.v?alpha:1;
            F xx=e.v?profileX:x;
            F progress=curve(-.12,.1,draw-(59-(e.y+e.b)/2)/118);
            F opacity=e.l==1?1:e.l==2?.90:e.l==3?.44:.36;
            color(e.l==1?V{.84,.985,1}:V{.15,.87,1},progress*opacity*a);
            line(xx+k*e.x,y-k*e.y,xx+k*e.a,y-k*e.b,e.l==1?3.25f:e.l==2?2.1f:1.32f);
        }
        F dims=curve(2.93,3.35,t)*alpha;
        dim(100,y+59*k,118*k,"118",dims,true);
        dim(x-k*31,y+k*59+65,62*k,"62",dims);
        dim(profileX,y+k*59+65,38*k,"38",dims);
        color(cyan,.4*dims);
        for(F h:{y+59*k,y-59*k})line(100,h,x-4*k,h);
        for(F q:{x-31*k,x+31*k})line(q,y+26*k,q,y+k*59+70);
        line(profileX+38*k,y+19*k,profileX+38*k,y+59*k+70);
        line(profileX,y+46*k,profileX,y+59*k+70);
        type("FANG   /   A01",92,235,26,cyan,alpha,2.9,MONO,0,false);
        type("01    FORM",90,338,85,white,alpha,-4,SANS,0);
        type("MM   /   DXF",975,331,23,cyan,alpha,2,MONO,1,false);
        type("PLAN",x,1580,24,white,dims,5,MONO,.5,false);
        type("PROFILE",profileX+k*19,1580,24,white,dims,5,MONO,.5,false);
        F cursor=mix(372,1490,draw);
        color(cyan,.68*(1-curve(3.06,3.48,t)));
        line(78,cursor,1002,cursor,2.5);
    }
    void title(F y,string line1,string line2,F alpha,bool center=true){
        F px=center?540:86,anchor=center?.5f:0.f;
        type(line1,px,y,mix(95,101,center),white,alpha,-3.5,SANS,anchor);
        type(line2,px,y+64,27,cyan,alpha,3.6,MONO,anchor,false);
    }
    void film(){
        if(t<2.5){
            F intro=curve(-.1,.31,t),out=1-curve(2.28,2.5,t);
            lockup(540,227,1.1f,out);
            model(1450+45*(1-intro),intro*out,.98+.03*intro);
            type("WIRED GAMING MOUSE",540,1531,27,cyan,intro*out,5.6,MONO,.5,false);
            type("DESIGN CONCEPT",540,1611,22,white,.74f*out,4.1,MONO,.5,false);
        }else if(t<5)dxf(t);
        else if(t<10.5){
            if(t<6.68)grid(1-curve(5.58,6.68,t),0);
            F a=curve(6.48,7.58,t)*(1-curve(10.1,10.49,t));
            type("02    ASSEMBLY",89,246,62,white,a,-1.9,SANS,0);
            type("EXPLODED VIEW",90,302,24,cyan,a,3.8,MONO,0,false);
            if(t>7.3){
                type("FANG   /   V1",540,1657,24,white,a*.84,4,MONO,.5,false);
            }
        }else if(t<12.5){
            F k=(t-10.5f)*.5f;
            F a=curve(10.5,10.76,t)*(1-curve(12.32,12.5,t));
            F r=416+53*k;
            for(int i=0;i<96;i++){
                F angle=i*PI/48+.74f*k;
                F width=(i%4?9:23);
                color(cyan,a*(i%4?.34f:.85f));
                line(540+r*cosf(angle),931+r*sinf(angle),540+(r+width)*cosf(angle),931+(r+width)*sinf(angle),i%4?1.25f:2.1f);
            }
            type("03    SCROLL",90,270,61,white,a,-2,SANS,0);
            type("22.5 MM",540,1530+24*(1-a),82,white,a,-3);
            type("WHEEL DIAMETER",540,1592,25,cyan,a,4,MONO,.5,false);
        }else if(t<14.5){
            F a=curve(12.5,12.76,t)*(1-curve(14.31,14.5,t));
            for(int i=0;i<500;i++){
                color({.008,.018,.027},a*.87f*(1-curve(205,490,i)));
                rect(0,i,1080,1.4);
            }
            title(291+32*(1-a),"RP2040","USB CONTROLLER",a,false);
        }else if(t<15.5){
            F a=curve(14.5,14.64,t)*(1-curve(15.34,15.5,t));
            title(1500+32*(1-a),"PMW3360","OPTICAL SENSOR",a);
            color(cyan,a*.68);circle(540,960,55+86*(t-14.5),1.5);
        }else if(t<19){
            F a=curve(15.5,15.8,t)*(1-curve(16.85,17.5,t));
            type("04    REASSEMBLY",90,250,62,white,a,-2,SANS,0);
        }else{
            F a=curve(19,19.48,t);
            lockup(540,233,1.19,1);
            model(1450+33*(1-a),a,1.10f);
            type("WIRED MOUSE CONCEPT",540,1541,27,cyan,a,5,MONO,.5,false);
        }
        cairo_surface_flush(surf);
    }
};
