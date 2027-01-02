// Portable perspective rasterizer. All meshes and lighting are generated at the shot clock.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <string>
#include <vector>
#include <stdexcept>
using std::string;
using std::vector;
using std::min;
using std::max;
constexpr float PI=3.14159265f, TAU=2*PI;
float sat(float a){return std::clamp(a,0.f,1.f);}
float curve(float a){a=sat(a);return a*a*(3-2*a);}
float frac(float a){return a-floorf(a);}
float hash1(int n){unsigned x=static_cast<unsigned>(n)*747796405u+2891336453u;
 x=((x>>((x>>28)+4))^x)*277803737u;return ((x>>22)^x)*2.3283064e-10f;}
struct V{
 float x=0,y=0,z=0;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 float len()const{return sqrtf(dot(*this));}
 V norm()const{return *this*(1/max(.000001f,len()));}
};
const V X{1,0,0},Y{0,1,0},Z{0,0,1},W{255,255,255},sun=V{-.56f,.86f,.47f}.norm();
V rgb(int c){return V{float(c>>16),float(c>>8&255),float(c&255)};}
V mix(V a,V b,float w){return a+(b-a)*w;}
float mix(float a,float b,float w){return a+(b-a)*w;}
struct Mat{
 V color;
 float gloss=0,lit=1;
 Mat(int col=0,float g=0,float l=1):color(rgb(col)),gloss(g),lit(l){}
 Mat(V col,float g=0,float l=1):color(col),gloss(g),lit(l){}
};
Mat ink(0x10283a,.3),cream(0xf6f2df,.1),silver(0x9caeae,.89),gold(0xd38a31,.85),
    orange(0xff6517,.48),coal(0x202530,.1),tile(0xefe6cb),red(0xbd3a24,.33),blue(0x155173,.42),
    dark(0x153549,.33),light(0x89faff,0,0),yellow(0xffdb50,0,0),aqua(0x11acd3,.3);
struct P{float x,y,d; V c;float shadow;};
struct Tri{P a,b,c;};
struct Camera{V at;float width,az=0,el=.09f,dolly=2.4f;};
struct Render{
 int w,h;
 float t;
 vector<V> pixels;
 vector<float> depth;
 V eye,right,up,forward;
 float focal;
 vector<unsigned char> image;
 Render(int width,int height):w(width),h(height),pixels(w*h),depth(w*h),image(w*h*3){}
 void start(Camera cam,float clock){
    t=clock;
    float ce=cosf(cam.el);
    forward=V{-sinf(cam.az)*ce,-sinf(cam.el),-cosf(cam.az)*ce};
    eye=cam.at-forward*(cam.width*cam.dolly);
    right=forward.cross(Y).norm(); up=right.cross(forward);
    focal=cam.dolly*w;
    std::fill(depth.begin(),depth.end(),0);
    for(int y=0;y<h;y++){
        float elev=forward.y+(h*.5f-y)*up.y/focal;
        auto c=mix(rgb(0xffefcc),rgb(0x67c9f3),curve((elev+.025f)*2.7f));
        std::fill_n(pixels.data()+y*w,w,c);
    }
 }
 P vertex(V p,V n,Mat m)const{
    V v=p-eye;float d=forward.dot(v);
    if(d<=.015f)return {-100,-100,-1,{0,0,0},0};
    float inv=1/d;
    float sx=w*.5f+v.dot(right)*focal*inv,sy=h*.5f-v.dot(up)*focal*inv;
    V c=m.color;
    if(m.lit>0){
        V e=(eye-p).norm();
        float nd=n.dot(e);if(nd<0){n=n*(-1);nd=-nd;}
        float lambert=sat(n.dot(sun)*.74f+.26f);
        float wrap=sat((n.y+1)*.5f);
        V sky=mix(V{.51f,.42f,.39f},V{.76f,.86f,.96f},wrap);
        V diffuse=c*(sky*.81f+V{.54f,.49f,.39f}*lambert);
        float f=1-sat(nd);f=f*f*f;
        float k=m.gloss;
        V bounce=diffuse;
        if(k>.01f){
            V r=n*(2*nd)-e;
            float a=sat(r.dot(sun)); a*=a;a*=a;a*=a;
            float b=sat(r.dot(V{.84f,.42f,-.34f}));b*=b;b*=b;b*=b;
            float spec=(a*a*a*.42f+a*a*a*a*a*a*a*a*1.2f+b*b*b*.4f);
            float stripe=curve((r.y+.09f)*11)-curve((r.y-.16f)*7);
            bounce=diffuse*(1+k*(.22f*r.y-.25f*stripe))+
                   mix(c,W,.56f)*((spec+sat(r.y)*.27f+f*.48f)*k);
        }
        c=mix(c,bounce,m.lit);
    }
    float fog=curve((-p.z-4)*.019f)*.91f;
    if(fog>0)c=mix(c,rgb(0xfff4d9),fog);
    return {sx,sy,inv,c,0};
 }
 void tri(const P&a,const P&b,const P&c){
    if(a.d<=0||b.d<=0||c.d<=0)return;
    int xa=max(0,int(ceilf(min({a.x,b.x,c.x})))),xb=min(w-1,int(floorf(max({a.x,b.x,c.x}))));
    int ya=max(0,int(ceilf(min({a.y,b.y,c.y})))),yb=min(h-1,int(floorf(max({a.y,b.y,c.y}))));
    if(xb<xa||yb<ya)return;
    float bx=b.x-a.x,by=b.y-a.y,cx=c.x-a.x,cy=c.y-a.y;
    float det=bx*cy-by*cx;
    if(fabsf(det)<.0001f)return;
    float ux=cy/det,uy=-cx/det,vx=-by/det,vy=bx/det;
    for(int y=ya;y<=yb;y++){
        int offset=y*w;
        float u0=(y-a.y)*uy,v0=(y-a.y)*vy;
        float l=xa,r=xb;
        auto clip=[&](float m,float n){
            if(m>1.e-10f)l=max(l,a.x-(n+.00008f)/m);
            else if(m< -1.e-10f)r=min(r,a.x-(n+.00008f)/m);
            else if(n<-.00008f)r=-1;
        };
        clip(ux,u0);clip(vx,v0);clip(-ux-vx,1-u0-v0);
        for(int x=int(ceilf(l));x<=int(floorf(r));x++){
            float u=(x-a.x)*ux+u0,v=(x-a.x)*vx+v0;
            float d=a.d+(b.d-a.d)*u+(c.d-a.d)*v;
            if(depth[offset+x]>=d)continue;
            depth[offset+x]=d;
            pixels[offset+x]=a.c+(b.c-a.c)*u+(c.c-a.c)*v;
        }
    }
 }
 void quad(P a,P b,P c,P d){tri(a,b,c);tri(a,c,d);}
 void face(V a,V b,V c,V d,Mat m){
    V n=(b-a).cross(c-a).norm();
    quad(vertex(a,n,m),vertex(b,n,m),vertex(c,n,m),vertex(d,n,m));
 }
 void box(V p,V half,Mat m){
    V a=X*half.x,b=Y*half.y,c=Z*half.z;
    for(float k:{-1.f,1.f}){
        V s=p+a*k;face(s-b-c,s+b-c,s+b+c,s-b+c,m);
        s=p+b*k;face(s-a-c,s+a-c,s+a+c,s-a+c,m);
        s=p+c*k;face(s-a-b,s+a-b,s+a+b,s-a+b,m);
    }
 }
 // Open lathe with independently selectable radii and end caps.
 void tube(V a,V b,float r,float s,Mat m,int seg=36,bool cap=true,float sweep=TAU,float angle=0){
    V axis=(b-a).norm();
    if(axis.len()<.5f||max(r,s)<.0001f)return;
    V u=(fabsf(axis.y)>.8f?Z:Y).cross(axis).norm(),v=axis.cross(u);
    P ac=vertex(a,axis,m),bc=vertex(b,axis,m);
    if(ac.d<0&&bc.d<0)return;
    P l{},h{},ca{},cb{};
    V bevel=axis*((r-s)/(b-a).len());
    for(int i=0;i<=seg;i++){
        float t=angle+sweep*i/seg;V n=u*cosf(t)+v*sinf(t),nn=(n+bevel).norm();
        V A=a+n*r,B=b+n*s;
        auto L=vertex(A,nn,m),H=vertex(B,nn,m);
        if(i)quad(l,L,H,h);
        l=L;h=H;
        if(cap){
            auto A1=vertex(A,axis,m),B1=vertex(B,axis,m);
            if(i){tri(ac,ca,A1);tri(bc,cb,B1);}
            ca=A1;cb=B1;
        }
    }
 }
 void rod(V a,V b,float r,Mat m,int n=32){tube(a,b,r,r,m,n);}
 void ring(V p,float y,float r,float half,Mat m,int seg=64){rod(p+Y*(y-half),p+Y*(y+half),r,m,seg);}
 void ell(V p,V s,Mat m,int n=24){
    if(s.x<=0||s.y<=0||s.z<=0)return;
    V dv=p-eye;float dist=dv.dot(forward),rad=max({s.x,s.y,s.z});
    if(dist< -rad||fabsf(dv.dot(right))>dist*w*.5f/focal+rad*1.2f||
        fabsf(dv.dot(up))>dist*h*.5f/focal+rad*1.2f)return;
    n=std::clamp(n,6,100);
    P prev[102],last{},corner{};
    for(int j=0;j<=n/2;j++){
        float a=PI*(float(j)/(n/2)-.5f),ca=cosf(a);
        for(int i=0;i<=n;i++){
            float b=TAU*i/n;V N{ca*cosf(b),sinf(a),ca*sinf(b)};
            P q=vertex(p+N*s,V{N.x/s.x,N.y/s.y,N.z/s.z}.norm(),m);
            if(i&&j)quad(corner,prev[i],q,last);
            if(j)corner=prev[i];
            prev[i]=last=q;
        }
    }
 }
 void ball(V p,float r,Mat m,int n=24){ell(p,{r,r,r},m,n);}
 void arrow(V a,V b,float r,Mat m){
    V v=(b-a).norm();V tip=b-v*min(.45f*(b-a).len(),4*r);
    rod(a,tip,r,m,10);tube(tip,b,r*2.6f,.001f,m,16);
 }
 void finish(){
    // Screen-space contact shade. Respect depth discontinuities and grazing surfaces.
    int r=max(2,w/95);
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int i=y*w+x;float d=depth[i],shade=1;
        if(d>0&&x>2*r&&x<w-2*r&&y>2*r&&y<h-2*r){
            for(int j:{r,w*r,2*r,2*w*r,r*w+r,r*w-r}){
                float a=depth[i-j]-d,b=depth[i+j]-d;
                shade-=.057f*sat((a+b)*90/d)*sat(1-4*max(a,b)/d);
            }
        }
        float u=float(x)/w-.5f,v=float(y)/h-.5f;
        V c=pixels[i]*(shade*(1-.13f*(u*u+v*v)));
        auto byte=[](float a){return (unsigned char)std::clamp(a,0.f,255.f);};
        image[3*i]=byte(c.x);image[3*i+1]=byte(c.y);image[3*i+2]=byte(c.z);
    }
 }
};
