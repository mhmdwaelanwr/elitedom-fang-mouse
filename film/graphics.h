#pragma once
#include "scene.h"
// Opaque public libcairo drawing API. The build only needs the runtime on Linux.
extern "C" {
struct cairo_t; struct cairo_surface_t; struct cairo_font_face_t;
cairo_surface_t* cairo_image_surface_create_for_data(unsigned char*,int,int,int,int);
void cairo_surface_destroy(cairo_surface_t*);
void cairo_surface_flush(cairo_surface_t*);
cairo_t* cairo_create(cairo_surface_t*);
void cairo_destroy(cairo_t*);
void cairo_save(cairo_t*);void cairo_restore(cairo_t*);
void cairo_set_source_rgba(cairo_t*,double,double,double,double);
void cairo_scale(cairo_t*,double,double);
void cairo_rotate(cairo_t*,double);
void cairo_translate(cairo_t*,double,double);
void cairo_move_to(cairo_t*,double,double);
void cairo_line_to(cairo_t*,double,double);
void cairo_curve_to(cairo_t*,double,double,double,double,double,double);
void cairo_close_path(cairo_t*);void cairo_new_path(cairo_t*);
void cairo_rectangle(cairo_t*,double,double,double,double);
void cairo_arc(cairo_t*,double,double,double,double,double);
void cairo_set_line_width(cairo_t*,double);
void cairo_stroke(cairo_t*);void cairo_fill(cairo_t*);
void cairo_select_font_face(cairo_t*,const char*,int,int);
void cairo_set_font_size(cairo_t*,double);
void cairo_text_extents(cairo_t*,const char*,double*);
void cairo_show_text(cairo_t*,const char*);
void cairo_clip(cairo_t*);
}
struct Canvas{
    int w,h;vector<unsigned> data;
    cairo_surface_t* surf;cairo_t* c;
    Canvas(int W,int H):w(W),h(H),data(w*h,0){
        surf=cairo_image_surface_create_for_data((unsigned char*)data.data(),0,w,h,4*w);
        c=cairo_create(surf);
    }
    ~Canvas(){cairo_destroy(c);cairo_surface_destroy(surf);}
    void color(V col,F alpha=1){cairo_set_source_rgba(c,col.x,col.y,col.z,alpha);}
    void line(F x,F y,F a,F b,F width=1.3){
        cairo_set_line_width(c,width);cairo_move_to(c,x,y);cairo_line_to(c,a,b);cairo_stroke(c);
    }
    void rect(F x,F y,F a,F b){cairo_rectangle(c,x,y,a,b);cairo_fill(c);}
    void circle(F x,F y,F r,F width=0){
        cairo_new_path(c);cairo_arc(c,x,y,r,0,2*PI);if(width>0){cairo_set_line_width(c,width);cairo_stroke(c);}else cairo_fill(c);
    }
    void shield(F x,F y,F size){

        cairo_save(c);cairo_translate(c,x-size*.5,y-size*.565);cairo_scale(c,size/70,size/70);
        cairo_move_to(c,4,14);
        cairo_curve_to(c,18,12,26,7,36,1);
        cairo_curve_to(c,46,8,57,12,70,14);
        cairo_curve_to(c,72,44,59,69,36,79);
        cairo_curve_to(c,31,77,26,75,22,72);
        cairo_curve_to(c,35,70,48,60,55,49);
        cairo_curve_to(c,42,60,29,64,16,64);
        cairo_line_to(c,9,57);
        cairo_curve_to(c,22,58,44,47,57,30);
        cairo_curve_to(c,40,43,25,50,8,50);
        cairo_line_to(c,0,41);
        cairo_curve_to(c,15,42,31,34,43,19);
        cairo_curve_to(c,29,29,15,33,4,32);
        cairo_close_path(c);cairo_fill(c);cairo_restore(c);
    }
};
