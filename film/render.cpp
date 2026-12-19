#include "titles.h"
#include <chrono>
#include <string>
struct Vertex{V p,n;};
struct Face{int a,b,c;};
struct Item{int mat,g;vector<Vertex> verts;vector<Face> faces;};
struct Pixel{F z;int id;V n,p;};
struct Proj{F x,y,z;V n,p;};
vector<Item> items;
Canvas shield(512,512);
Titles chip(1080,1080,0);
void load(){
    FILE* f=fopen("build/fang.bin","rb");
    if(!f){perror("Build mechanical/assembly.py first");exit(1);}
    int n;fread(&n,4,1,f);
    items.resize(n);
    for(auto& item:items){
        int h[4];fread(h,4,4,f);
        item.mat=h[0];item.g=h[1];
        item.verts.resize(h[2]);item.faces.resize(h[3]);
        fread(item.verts.data(),sizeof(Vertex),h[2],f);
        fread(item.faces.data(),sizeof(Face),h[3],f);
    }
    fclose(f);shield.color(white);shield.shield(256,256,431);
    cairo_surface_flush(shield.surf);
    chip.type("RP2040",540,530,149,white,1,5,MONO);
    chip.type("FANG  /  A01",540,710,82,white,.78,4,MONO,.5,false);
    cairo_surface_flush(chip.surf);
    readDrawing();
}
struct Frame{
    int W,H;
    F zoom;
    Scene s;
    vector<Pixel> buf;
    vector<V> rgb;
    Frame(int w,F t):W(w),H(w*16/9),zoom(W/1080.f),s(t),buf(W*H),rgb(W*H){}
    void raster(){
        vector<Proj> pts;
        int id=0;
        for(auto const& ob:items){
            ++id;
            if(s.hidden[ob.g])continue;
            auto tr=s.m[ob.g];
            pts.resize(ob.verts.size());
            int i=0;
            F xmin=W,ymin=H,xmax=0,ymax=0;
            for(auto const& v:ob.verts){
                V p=tr.point(v.p)-s.target;
                F z=s.dist-s.eye.dot(p),k=s.dist*W/(s.width*z);
                F x=W*.5f+k*s.right.dot(p), y=H*s.cy-k*s.up.dot(p);
                pts[i++]={x,y,1/z,tr.vector(v.n),v.p};
                xmin=min(x,xmin);ymin=min(y,ymin);xmax=max(x,xmax);ymax=max(y,ymax);
            }
            if(xmin>W||ymin>H||xmax<0||ymax<0)continue;
            for(auto face:ob.faces){
                auto &a=pts[face.a],&b=pts[face.b],&c=pts[face.c];
                F bx=b.x-a.x,by=b.y-a.y,cx=c.x-a.x,cy=c.y-a.y;
                F d=bx*cy-cx*by;
                if(d>-.00001f)continue;
                int x0=max(0,int(min({a.x,b.x,c.x}))),y0=max(0,int(min({a.y,b.y,c.y})));
                int x1=min(W-1,int(max({a.x,b.x,c.x}))),y1=min(H-1,int(max({a.y,b.y,c.y})));
                F ix=cy/d,iy=-cx/d,jx=-by/d,jy=bx/d;
                for(int y=y0;y<=y1;y++){
                    F yb=(y+.5f-a.y)*iy,yc=(y+.5f-a.y)*jy;
                    Pixel* row=buf.data()+y*W;
                    for(int x=x0;x<=x1;x++){
                        F i=yb+(x+.5f-a.x)*ix,j=yc+(x+.5f-a.x)*jx;
                        if(i<-.000005f||j<-.000005f||i+j>1.000005f)continue;
                        F l=(1-i-j)*a.z,m=i*b.z,n=j*c.z,z=l+m+n;
                        if(z<=row[x].z)continue;
                        m/=z;n/=z;l=1-m-n;
                        row[x]={z,id,a.n*l+b.n*m+c.n*n,a.p*l+b.p*m+c.p*n};
                    }
                }
            }
        }
    }
    F occlusion(int x,int y,Pixel p,V normal,F z)const{
        static constexpr int dirs[12][2]={{4,0},{0,4},{-4,0},{0,-4},{9,9},{-9,9},{9,-9},{-9,-9},{26,-7},{7,26},{-26,7},{-7,-26}};
        F sum=0;
        F mm=s.width*z/(s.dist*W);
        for(auto &d:dirs){
            int i=roundf(d[0]*zoom),j=roundf(d[1]*zoom);
            if(x+i<0||x+i>=W||y+j<0||y+j>=H)continue;
            auto &q=buf[(y+j)*W+x+i];
            if(!q.id)continue;
            F dz=z-1/q.z;
            V l={i*mm,-j*mm,dz};
            F r2=l.dot(l);
            sum+=sat(normal.dot(l)/sqrtf(.0001f+r2)-.075f)*sat(1-r2/65.f);
        }
        return 1-.108f*sum;
    }
    static F noise(int x,int y){
        unsigned a=(unsigned)x*0x199bad13u+(unsigned)y*0x5ffdb633u;
        a^=a>>16;a*=0x7feb352du;a^=a>>15;
        return (a&65535)/65535.f-.5f;
    }
    static F logo(V p){
        int x=int(256+p.x*32),y=int(256-(p.y+35)*32);
        return x>=0&&x<512&&y>=0&&y<512?(shield.data[y*512+x]>>24)/255.f:0.f;
    }
    V stage(F x,F y)const{
        F line=.14f+.2f*sinf(s.phase);
        F glow=fall((y-line+.23f*x)/.37f)*fall((x-.22f)/.69f);
        F blue=fall((x+.43f)/.44f)*fall((y+.22f)/.46f);
        F fog=.038f*fall((y-.35f)/.13f)*fall(x/.38f);
        return V{.011f,.016f,.025f}+V{.075f,.127f,.16f}*glow+V{0,.066f,.098f}*blue+V{.26,.75,1}*fog;
    }
    V surface(int x,int y,Pixel p,F u,F v)const{
        auto const& ob=items[p.id-1];
        int mat=ob.mat;
        F z=1/p.z;
        V n={s.right.dot(p.n),s.up.dot(p.n),s.eye.dot(p.n)};n=n.unit();
        V view=V{-u*s.width/s.dist,(v+1.777778f*(.5f-s.cy))*s.width/s.dist,1}.unit();
        F f=sat(n.dot(view));
        F rim=sq(1-f);
        V ref=n*(2*f)-view;
        F ao=occlusion(x,y,p,n,z);
        F bevel=0;
        bool edge=false;
        int r=max(1,int(zoom));
        if(x>=r&&x<W-r&&y>=r&&y<H-r){
            for(int offset:{r,-r,W*r,-W*r}){
                auto& adj=buf[y*W+x+offset];
                if(adj.id!=p.id||fabsf(adj.z-p.z)>sq(p.z)*1.5){
                    edge=true;
                    if(adj.z<p.z)bevel=1;
                }else if(adj.n.dot(p.n)<.8f){edge=true;bevel=.65;}
            }
        }
        V base={.128,.143,.166};
        F shine=.64,rough=.32,tex=.065;
        F glow=0;
        switch(mat){
        case 0:base={.155,.171,.194};rough=.29;shine=.58;break;
        case 1:base={.072,.082,.095};shine=.39;rough=.32;tex=.095;break;
        case 2:case 10:base={.034,.04,.052};shine=.31;rough=.39;tex=.082;break;
        case 3:base={.149,.168,.193};shine=.48;rough=.265;break;
        case 4:glow=1;break;
        case 5:case 14:base={.51,.57,.63};shine=1.4;rough=.16;tex=.026;break;
        case 6:base={.036,.093,.094};shine=.27;rough=.28;tex=.021;break;
        case 7:base={.92,.598,.253};shine=1.34;rough=.16;tex=.018;break;
        case 8:base={.61,.66,.69};shine=.26;rough=.47;tex=.03;break;
        case 9:base={.018,.155,.225};shine=1.38;rough=.105;tex=0;break;
        case 11:base={.13,.122,.117};shine=.41;rough=.27;break;
        case 12:base={.08,.13,.12};break;
        case 13:base={.68,.53,.33};rough=.22;break;
        case 15:base={.195,.216,.247};shine=.93;rough=.16;tex=.04;break;
        }
        if(ob.g==1&&mat==0&&p.n.z>.45) glow=logo(p.p)*.92;
        if((ob.g==4||ob.g==5)&&p.p.z<13.6f&&fabsf(p.p.y-4)<24){
            F d=fabsf(p.p.y-4);
            F pattern=cosf((p.p.y+.48f*p.p.z)*5.7f);
            F fade=curve(24,18,d)*curve(13.6f,11,p.p.z)*curve(5,6,p.p.z);
            base=base*(1+.25f*pattern*fade);shine*=1+.31f*pattern*fade;
        }
        if(mat==6&&p.n.z>.9){
            F a=fabsf(p.p.x),b=p.p.y;
            F trace=fabsf(remainderf(a+.97f*min(max(b+8.f,0.f),7.f),1.12f));
            if(trace<.102f&&a>2&&a<18&&b>-31&&b<37) base=base+V{.034,.064,.066};
            F dx=remainderf(a-1.35f,3.25f),dy=remainderf(b-1.f,4.7f);
            F rr=sq(dx)+sq(dy);
            if(rr<.103f&&a<20&&b<37){
                base=rr<.035f?V{.01,.013,.014}:V{.55,.384,.142};rough=.2;
            }
            if((fabsf(a-5)<.1&&fabsf(b+16.5f)<5)||(fabsf(fabsf(b+16.5f)-5)<.1&&a<5))base=white*.71;
        }
        if(mat==10&&ob.g==11&&p.p.z>8.9){
            if(sq(p.p.x-3)+sq(p.p.y+13.5f)<.072f)base=white*.58;
            int cx=540+p.p.x*134,cy=540-(p.p.y+16.5f)*134;
            if(cx>=0&&cx<1080&&cy>=0&&cy<1080)
                base=base+white*(.44f*((chip.data[cy*1080+cx]>>24)/255.f));
        }
        if(ob.g==19){
            F r=sqrtf(sq(p.p.x)+sq(p.p.y));
            if(mat==4){
                glow=.21f+.65f*fall((r-.97f)/.13f)+.86f*fall(r/.43f);
                base=V{.013,.037,.04};
            }
            if(mat==9){
                shine=.21; base=V{.01,.12,.19}*(.43f+.24f*cosf(16*r)+.71f*fall((r-3.31f)/.14f));
            }
        }
        F key=sat(n.dot({-.51,.77,.37}));
        F fill=sat(n.dot({.5,-.5,.54}));
        F lit=.225f+.77f*key+.35f*fill;
        V result=base*lit;
        // Softbox lobes and two moving strip lights in camera space.
        F shift=.23f*sinf(2.5f*s.phase);
        F keybox=fall((ref.x+.46f+shift)/(.13f+rough))*fall((ref.y-.68f)/(.12f+rough*.55f))*curve(-.85,.12,ref.z);
        F strip=fall((ref.x-.71f+.35f*ref.y-shift)/(.018f+rough*.35f))*fall((ref.y-.27f)/.79f)*curve(.48,-.21,ref.z);
        F back=fall((ref.y-.47f-shift+.14f*ref.x)/(.02f+rough*.6f))*curve(.13,-.73,ref.z);
        F line=fall((ref.x+.81f-.21f*ref.y)/(.018f+rough*.29f))*curve(.32,-.21,ref.z);
        F glint=fall((ref.y+.52f-.26f*ref.x)/(.03f+.27f*rough))*fall((ref.x-.22f)/.56f)*curve(-.54,.44,ref.z);
        V spec=V{.89,.934,1}*(keybox*.47f+glint*.25f+back*.98f)+V{.22,.921,1.05}*(strip*1.14f)+V{.54,.72,.94}*line;
        if(mat==7)spec=spec*V{1,.78,.41};
        result=result+spec*(shine*(.71f+rim*1.12f));
        result=result+V{.47,.70,.86}*(rim*(.095f+.19f*key)+bevel*shine*(.24f+.52f*key));
        F grain=noise(int(43*p.p.x+21*p.p.z+93),int(46*p.p.y-31*p.p.z));
        result=result*(1+tex*grain*2.6f)+white*(tex*.29f*grain);
        result=result*(ao*s.lit);
        if(glow>0)result=lerp(result,V{.29f,1.08f,1.24f}*(.82f+.18f*s.lit),glow);
        if(s.cad>0){
            V tech=edge?V{.63,.97,1}:V{.031,.093,.145}*(.65f+.82f*lit)+V{.04,.36,.46}*rim;
            F wipe=curve(6.48f,5.64f,s.t);
            F factor=curve(-.14,.14,wipe*1.3f-.15f-(.53f-v*.57f));
            result=lerp(result,tech,factor)+cyan*(.55f*fall((wipe*1.3f-.15f-(.53f-v*.57f))/.018f));
        }
        return result;
    }
    void paint(){
        #pragma omp parallel for schedule(dynamic,12)
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){
            int i=y*W+x;F u=(x-W*.5f)/W,v=(y-H*.5f)/W;
            V col=buf[i].id?surface(x,y,buf[i],u,v):stage(u,v);
            if(!buf[i].id&&s.ex>0&&(s.t<10.5f||s.t>=15.5f)){
                F dx=fabsf(u);
                F axis=(dx<.00085f&&fabsf(v)<.6f&&fmodf(fabsf(v)*100,1.6f)>.7f)?.23f:0.f;
                col=col+cyan*(s.ex*(axis+.034f*fall(dx/.05f)*fall(v/.5f)));
            }
            rgb[i]=col+white*(.017f*noise(x,y)+s.flash);
        }
    }
    void finish(){
        // Downsample highlights, diffuse them, composite behind the graphics.
        int w=(W+5)/6,h=(H+5)/6;
        vector<V> bloom(w*h),tmp(w*h);
        #pragma omp parallel for
        for(int j=0;j<h;j++)for(int i=0;i<w;i++){
            V b;
            for(int y=6*j;y<min(H,6*j+6);y++)for(int x=6*i;x<min(W,6*i+6);x++){
                V a=rgb[y*W+x];
                F l=sat((a.y-.68f)*3.14f)*(.11f+.79f*sat((a.z-a.x)*1.5f));
                b=b+a*l;
            }
            bloom[j*w+i]=b/36;
        }
        for(int pass=0;pass<3;pass++){
            int r=int(2.9f*zoom+.6);
            #pragma omp parallel for
            for(int j=0;j<h;j++)for(int i=0;i<w;i++){
                V a;
                for(int dx=-r;dx<=r;dx++)a=a+bloom[j*w+clamp(i+dx,0,w-1)];
                tmp[j*w+i]=a/(2*r+1);
            }
            #pragma omp parallel for
            for(int j=0;j<h;j++)for(int i=0;i<w;i++){
                V a;
                for(int dy=-r;dy<=r;dy++)a=a+tmp[clamp(j+dy,0,h-1)*w+i];
                bloom[j*w+i]=a/(2*r+1);
            }
        }
        Titles overlay(W,H,s.t);overlay.film();
        F fade=1-curve(21.68,22,s.t);
        #pragma omp parallel for
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){
            int i=y*W+x;
            V a=rgb[i]+bloom[(y/6)*w+x/6]*.82f;
            unsigned p=overlay.data[i];
            V o={(p>>16&255)/255.f,(p>>8&255)/255.f,(p&255)/255.f};
            rgb[i]=(a*(1-(p>>24)/255.f)+o)*fade;
        }
    }
    vector<unsigned char> bytes(){
        vector<unsigned char> out(W*H*3);
        #pragma omp parallel for
        for(int i=0;i<W*H;i++){
            V c=rgb[i];out[i*3]=255*sat(c.x);out[i*3+1]=255*sat(c.y);out[i*3+2]=255*sat(c.z);
        }
        return out;
    }
};
int main(int argc,char** argv){
    load();
    int w=atoi(argv[1]);
    bool movie=argc>2&&string(argv[2])=="movie";
    auto start=chrono::steady_clock::now();
    for(int i=0;i<(movie?660:argc-2);i++){
        F t=movie?i/30.f:atof(argv[i+2]);
        int samples=movie&&((t>=6.6f&&t<8.9f)||(t>=16.1f&&t<18.3f)||(t>=10.5&&t<11.6f))?2:1;
        vector<unsigned char> bytes;
        for(int j=0;j<samples;j++){
            Frame f(w,t+j*.009f);
            if(t<2.5||t>=5)f.raster();
            f.paint();f.finish();
            if(!j)bytes=f.bytes();
            else{
                auto extra=f.bytes();
                #pragma omp parallel for
                for(int k=0;k<int(bytes.size());k++)bytes[k]=(int(bytes[k])+extra[k])/2;
            }
        }
        fwrite(bytes.data(),1,bytes.size(),stdout);
        if(movie&&i%60==0)fprintf(stderr,"%d / 660 in %.2fs\n",i,chrono::duration<double>(chrono::steady_clock::now()-start).count());
    }
}
