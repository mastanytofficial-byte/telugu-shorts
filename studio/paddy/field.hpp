#pragma once
#include <cmath>
#include <array>
#include <algorithm>
#include <vector>
#include <string>
#include <iostream>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <fstream>
using namespace std;
const float PI=3.1415926536f, TAU=2*PI;
float clamp1(float x){return min(1.f,max(0.f,x));}
float s(float x){x=clamp1(x);return x*x*(3-2*x);}
float ramp(float a,float b,float x){return s((x-a)/(b-a));}
float fr(float x){return x-floorf(x);}
float sq(float x){return x*x;}
float hashf(unsigned v){v^=v>>16; v*=0x7feb352du; v^=v>>15; v*=0x846ca68bu; v^=v>>16;return v*2.328306436538696e-10f;}
struct Rng {unsigned i; float operator()(){return hashf(i++);}float operator()(float a,float b){return a+(b-a)*(*this)();}};
struct V{
 float x=0,y=0,z=0;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator-()const{return {-x,-y,-z};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 V operator/(float b)const{return *this*(1.f/b);}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 float len2()const{return dot(*this);}
 float len()const{return sqrtf(len2());}
 V unit()const{return *this*(1/sqrtf(dot(*this)+1.e-17f));}
};
const V X{1,0,0},Y{0,1,0},Z{0,0,1},W{1,1,1},white=W*255;
V rgb(unsigned k){return V{float(k>>16&255),float(k>>8&255),float(k&255)};}
float mix(float a,float b,float t){return a+(b-a)*t;}
V mix(V a,V b,float t){return a+(b-a)*t;}
V dir(float a){return X*cosf(a)+Z*sinf(a);}
V bez(V a,V b,V c,float u){return mix(mix(a,b,u),mix(b,c,u),u);}
float tex[512][512];
void init(){for(int i=0;i<512;i++)for(int j=0;j<512;j++)tex[i][j]=hashf(i*512+j+10572);}
inline float noise(float x,float y){
 int i=floorf(x),j=floorf(y);x-=i;y-=j;
 int a=i&511,b=(i+1)&511,c=j&511,d=(j+1)&511;
 x=x*x*(3-2*x);y=y*y*(3-2*y);
 return mix(mix(tex[a][c],tex[b][c],x),mix(tex[a][d],tex[b][d],x),y);
}
struct Cam {V at;float span,yaw,tilt,zoom=1.52f;};
struct PV{float x,y;};
struct Vert {V p,c;float inv,lit;PV a,b;float z;};
struct Pixel {V color;float lit;int mat;};
enum {NORM,SOIL,CUT,GRASS,STONE,FOLIAGE,WOOD,WALL,SCALES,METAL,CLOTH,GLOW,ROOT,LEAF,STREAM,ROOF,SKYHILL,SKIN};
struct M{
 V c;
 int type;
 M(V c_,int t=NORM):c(c_),type(t){}
 M(int c_,int t=NORM):c(rgb(c_)),type(t){}
 M operator*(float f)const{return M(c*f,type);}
};
struct Ring{float x,z,r,amp;};
struct Scene{
 int w,h,S;
 V eye,right,up,fw,focus,sun,Sx,Sy,lightCenter;
 float focal,span,shadowScale,distance;
 float time,q,water=.26f,cut=0,storm=0,maturity=0,heat=0,depth=1,waterMin=-3.42f,waterMax=3.25f,waterBack=-5.84f;
 float contrast=1.05f,fstop=0;
 bool shadows=true;
 vector<float> zmap,shadow;
 vector<Pixel> buf;
 vector<V> colors;
 vector<uint8_t> out;
 vector<Ring> rings;
 Scene(int w_,int S_):w(w_),h((w*16)/9),S(S_),zmap(w*h),shadow(S*S),buf(w*h),colors(w*h),out(w*h*3){}
 void start(Cam cam){
  focus=cam.at;span=cam.span;
  fw={-sinf(cam.yaw)*cosf(cam.tilt),-sinf(cam.tilt),-cosf(cam.yaw)*cosf(cam.tilt)};
  distance=span*cam.zoom;eye=focus-fw*distance;
  right=fw.cross(Y).unit();up=right.cross(fw);
  focal=w*cam.zoom;
  sun=V{-.68f,.96f,.56f}.unit(); Sx=Y.cross(sun).unit(); Sy=sun.cross(Sx);
  shadowScale=S/max(.76f,span*1.84f);lightCenter=focus;
  fill(zmap.begin(),zmap.end(),0);fill(shadow.begin(),shadow.end(),-5000.f);rings.clear();
 }
 bool visible(V p,float r=0){
  V a=p-eye;float k=a.dot(fw);
  if(k < -r || r*focal<.22f*(k-r))return false;
  return abs(a.dot(right))<.5f*k*w/focal+1.55f*r&&abs(a.dot(up))<.5f*k*h/focal+1.6f*r;
 }
 PV shadowUV(V p)const{V a=p-lightCenter;return {.5f*S+shadowScale*a.dot(Sx),.5f*S+shadowScale*a.dot(Sy)};}
 Vert vert(V p,V n,M m){
  V delta=p-eye;
  float dist=delta.dot(fw),iz=1.f/max(dist,.00001f);
  PV xy{w*.5f+focal*iz*delta.dot(right),h*.5f-focal*iz*delta.dot(up)};
  float ny=n.y;
  if(n.dot(delta)>0)n=-n;
  float k=n.dot(sun);
  bool leaf=m.type==FOLIAGE||m.type==LEAF;
  float lit=leaf?.10f+.86f*abs(k):max(0.f,k);
  float ao=.87f+.14f*n.y;
  V c=m.c*mix(V{.94f,.866f,.819f},V{.94f,.98f,1.024f},clamp1(n.y*.55f+.5f))*ao;
  if(leaf)c=m.c*(.87f+.099f*ny);
  if(m.type==GLOW||m.type==CUT||m.type==SKYHILL||m.type==STREAM)c=m.c;
  if(m.type==METAL||m.type==SCALES||m.type==SKIN||m.type==STREAM){
    V v=(-delta).unit();float nd=clamp1(n.dot(v));V ref=n*(2*nd)-v;
    float spec=clamp1(ref.dot(sun));spec*=spec;spec*=spec;spec*=spec;spec*=spec;
    float rim=sq(1-nd);
    float met=m.type==METAL?1.f:m.type==SCALES?.52f:m.type==STREAM?.72f:.18f;
    c=c*(1+.22f*met*ref.y)+V{215,225,245}*(met*(.26f*rim+.54f*spec+.71f*spec*spec*spec));
  }
  return {p,c,dist>.006f?iz:-1,lit,xy,shadowUV(p),sun.dot(p-lightCenter)*shadowScale};
 }
 template<bool shadowPass>
 inline void raster(const Vert&a,const Vert&b,const Vert&c,int mat){
   PV A=shadowPass?a.b:a.a,B=shadowPass?b.b:b.a,C=shadowPass?c.b:c.a;
   const int width=shadowPass?S:w,height=shadowPass?S:h;
   if(!shadowPass&&(a.inv<0||b.inv<0||c.inv<0))return;
   int y0=max(0,(int)ceilf(min(A.y,min(B.y,C.y)))),y1=min(height-1,(int)floorf(max(A.y,max(B.y,C.y))));
   if(y1<y0)return;
   float x0=max(0.f,min(A.x,min(B.x,C.x))),x1=min(float(width-1),max(A.x,max(B.x,C.x)));
   if(x0>x1)return;
   float u=B.x-A.x,v=B.y-A.y,m=C.x-A.x,n=C.y-A.y,D=u*n-v*m;
   if(abs(D)<1e-7f)return;
   float bx=n/D,by=-m/D,cx=-v/D,cy=u/D;
   float ia=shadowPass?a.z:a.inv,ib=shadowPass?b.z:b.inv,ic=shadowPass?c.z:c.inv;
   for(int y=y0;y<=y1;y++){
    float dy=y-A.y,bb=dy*by,cc=dy*cy;
    float l=x0,r=x1;
    auto restrictLine=[&](float slope,float t){
      float cut=A.x-(t+.00003f)/slope;
      if(slope>1.e-10)l=max(l,cut);
      else if(slope< -1.e-10)r=min(r,cut);
      else if(t<-.00003f)r=-1;
    };
    restrictLine(bx,bb);restrictLine(cx,cc);restrictLine(-bx-cx,1-bb-cc);
    for(int x=int(ceilf(l));x<=int(floorf(r));x++){
     int i=y*width+x;
     float f=(x-A.x)*bx+bb,g=(x-A.x)*cx+cc,d=ia+(ib-ia)*f+(ic-ia)*g;
     if constexpr(shadowPass) {shadow[i]=max(shadow[i],d);}
     else if(d>zmap[i]){
        zmap[i]=d;
        float inv=1.f/d;
        f*=ib*inv;g*=ic*inv;
        buf[i]={a.c+(b.c-a.c)*f+(c.c-a.c)*g,a.lit+(b.lit-a.lit)*f+(c.lit-a.lit)*g,mat};
     }
    }
   }
 }
 void tri(const Vert&a,const Vert&b,const Vert&c,int mat){
   if(shadows&&mat!=SKYHILL&&mat!=GLOW&&mat!=STREAM)raster<true>(a,b,c,mat);
   raster<false>(a,b,c,mat);
 }
 void quad(const Vert&a,const Vert&b,const Vert&c,const Vert&d,int mat){
   tri(a,b,c,mat);tri(a,c,d,mat);
 }
 void triangle(V a,V b,V c,M m){
   V n=(b-a).cross(c-a).unit();
   tri(vert(a,n,m),vert(b,n,m),vert(c,n,m),m.type);
 }
 void face(V a,V b,V c,V d,M m){
   V n=(b-a).cross(d-a).unit();
   quad(vert(a,n,m),vert(b,n,m),vert(c,n,m),vert(d,n,m),m.type);
 }
 void block(V p,V u,V v,V j,M m){
    if(!visible(p,u.len()+v.len()+j.len()))return;
    for(int k:{-1,1}){
      V a=p+u*k,b=p+v*k,c=p+j*k;
      face(a-v-j,a+v-j,a+v+j,a-v+j,m);
      face(b-u-j,b+u-j,b+u+j,b-u+j,m);
      face(c-v-u,c+v-u,c+v+u,c-v+u,m);
    }
 }
 void box(V p,V whd,M m){block(p,X*(whd.x*.5f),Y*(whd.y*.5f),Z*(whd.z*.5f),m);}
 void pipe(V a,V b,float r,float rr,M m,int N=9,bool ends=true){
    float rad=max(r,rr);
    V n=(b-a).unit(),u=(abs(n.z)<.92f?n.cross(Z):n.cross(X)).unit(),v=n.cross(u);
    if(!visible((a+b)*.5f,rad+(b-a).len()*.5f))return;
    Vert ca{},cb{},la{},lb{},fa{},fb{};
    if(ends){ca=vert(a,-n,m);cb=vert(b,n,m);}
    float slope=(r-rr)/max(.00001f,(b-a).len());
    for(int i=0;i<=N;i++){
      float f=TAU*i/N;V e=u*cosf(f)+v*sinf(f);
      V nn=(e+n*slope).unit(),p=a+e*r,q=b+e*rr;
      Vert aa=vert(p,nn,m),bb=vert(q,nn,m);
      if(i)quad(la,aa,bb,lb,m.type);la=aa;lb=bb;
      if(ends){
        aa=vert(p,-n,m);bb=vert(q,n,m);
        if(i){tri(fa,aa,ca,m.type);tri(fb,bb,cb,m.type);} fa=aa;fb=bb;
      }
    }
 }
 void rod(V a,V b,float r,M m,int N=9){pipe(a,b,r,r,m,N);}
 void oval(V p,V a,V b,V c,M m,int n=10,int l=6){
    if(!visible(p,max({a.len(),b.len(),c.len()})))return;
    Vert row[65];V da=a/max(.00000001f,a.len2()),db=b/max(.00000001f,b.len2()),dc=c/max(.00000001f,c.len2());
    for(int j=0;j<=l;j++){
      float ang=PI*(j/float(l)-.5f),ri=cosf(ang),y=sinf(ang);
      Vert last{},prev{};
      for(int i=0;i<=n;i++){
        float u=TAU*i/n,x=cosf(u)*ri,z=sinf(u)*ri;
        Vert v=vert(p+a*x+b*y+c*z,(da*x+db*y+dc*z).unit(),m);
        if(i&&j)quad(prev,row[i],v,last,m.type);
        last=v;if(j)prev=row[i];row[i]=v;
      }
    }
 }
 void ell(V p,V r,M m,int n=10,int l=6){oval(p,X*r.x,Y*r.y,Z*r.z,m,n,l);}
 void ball(V p,float r,M m,int n=8){ell(p,W*r,m,n,max(4,n/2));}
 void ring(V p,V a,V b,float thick,M col,int n=18){
   V last=p+a;
   for(int i=1;i<=n;i++){
     V e=p+a*cosf(TAU*i/n)+b*sinf(TAU*i/n);
     pipe(last,e,thick,thick,col,6,false);last=e;
   }
 }
 float shadowAt(V p,float lit){
   PV uv=shadowUV(p);
   int u=uv.x,v=uv.y;
   if(u<1||u>=S-2||v<1||v>=S-2)return 1;
   float bias=1.05f+2.3f*(1-lit);
   float ref=(p-lightCenter).dot(sun)*shadowScale+bias;
   float *a=&shadow[v*S+u];
   float dx=uv.x-u,dy=uv.y-v;
   float k=mix(mix(float(a[0]<ref),float(a[1]<ref),dx),mix(float(a[S]<ref),float(a[S+1]<ref),dx),dy);
   if(S<900)return k;
   return k*.76f+.06f*((a[-1]<ref)+(a[2]<ref)+(a[-S]<ref)+(a[2*S]<ref));
 }
 V grade(V c,float dark){
   float g=c.dot(V{.22f,.66f,.12f});
   c=mix(W*g,c,1.12f-.21f*storm);
   c=(c-W*112)*contrast+W*112;
   return (c*V{1.031f,1.01f,.982f}+V{.5f,.7f,2.1f})*dark;
 }
 V sky(V v);
 V soil(V p,bool wall);
 V reflectWater(V p,V in,float len,V c,float shade);
 void finish();
 void backdrop();
 void field();
 void cast();
 void detail();
 void setup(float q_,float tm);
 void render(float qq,float t){
    setup(qq,t);backdrop();field();cast();detail();finish();
 }
};
