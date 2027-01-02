#pragma once
#include "field.hpp"
struct Carp{
 Scene &r;
 V o,forward;
 float L,phase,tone,open=0;
 void draw(){
   if(!r.visible(o,L*.71f))return;
   V A=forward.unit(),C=A.cross(Y).unit(),B=C.cross(A);
   const float t=r.time;
   float wave=t*8.72f+phase*4.36f;
   auto point=[&](float x,float y,float z)->V{
     float bend=.158f*sq(.53f-x)*sinf(wave+x*5.91f);
     return o+(A*x+B*y+C*(z+bend))*L;
   };
   V brown=mix(rgb(0x324440),rgb(0x86602e),tone);
   V silver=mix(rgb(0xb1c7bc),rgb(0xf3ba54),tone);
   V cream=mix(rgb(0xfff1cb),rgb(0xffe391),tone);
   V amber=mix(rgb(0xc46c36),rgb(0xe6681d),tone);
   // Rings describe the cyprinid shoulder, narrow peduncle and mouth.
   struct Section{float x,h,w,y;};
   const Section S[]={{-.315f,.032f,.022f,0},{-.248f,.044f,.031f,.0f},{-.153f,.078f,.053f,.006f},{-.045f,.117f,.072f,.015f},{.075f,.141f,.086f,.018f},{.191f,.135f,.086f,.015f},{.266f,.112f,.077f,.012f},{.327f,.087f,.065f,.008f},{.39f,.049f,.04f,-.008f},{.426f,.017f+.024f*open,.024f,-.020f+.009f*open}};
   const bool close=L/r.span>.123f;
   int n=close?24:12;
   Vert table[10][25];
   for(int i=0;i<10;i++)for(int j=0;j<=n;j++){
     auto [x,h,w,y]=S[i];
     float a=j*TAU/n,v=cosf(a),d=sinf(a);
     V p=point(x,y+h*v,w*d);
     V N=((C*d*.99f+B*v*.688f)+A*(i==9?1.11f:i==8?.55f:i==7?.37f:i==6?.15f:i<4?-.23f:0.f)).unit();
     V c=mix(mix(cream,silver,s(v+.88f)),brown,ramp(.14f,1.f,v));
     if(i>=7)c=mix(c,rgb(0xd79d47),.14f);
     M m(c*(.915f+.102f*hashf(i*n+j)),SCALES);
     table[i][j]=r.vert(p,N,m);
     if(i&&j)r.quad(table[i-1][j-1],table[i][j-1],table[i][j],table[i-1][j],SCALES);
   }
   // Forked, independently flexing fins with radiating bony rays.
   V fin=mix(amber,rgb(0x785132),.23f);
   auto finblade=[&](V a,V b,V c,V d){
    r.face(a,b,c,d,M(fin,SCALES));
    if(close)for(int i=0;i<=6;i++){
      float u=i/6.f;
      r.pipe(mix(a,d,u),mix(b,c,u),L*.005f,L*.0018f,M(mix(fin,cream,.22f),SCALES),4,false);
    }
   };
   for(int i:{-1,1}){
     finblade(point(-.252f,0,0),point(-.467f,.008f*i,0),point(-.584f,.147f*i,0),point(-.284f,.039f*i,0));
     finblade(point(.165f,-.019f,i*.079f),point(.014f,-.052f,i*(.15f+.031f*sinf(wave))),point(.047f,-.101f,i*.122f),point(.173f,-.046f,i*.068f));
     finblade(point(-.018f,-.074f,.035f*i),point(-.124f,-.144f,.069f*i),point(-.064f,-.128f,.067f*i),point(.023f,-.086f,.04f*i));
     V eye=point(.316f,.038f,.065f*i);
     auto lens=[&](float dz,float size,M m){
       float a=size*L;
       r.oval(eye+C*(dz*i*L),A*a,B*a,C*(a*.59f),m,close?16:8,close?9:5);
     };
     lens(0,.031f,M(0x2e271e,SCALES));lens(.011f,.026f,M(0xffc84b,SCALES));lens(.018f,.019f,M(0x161f25));
     r.ball(eye+(C*(i*.031f)+B*.008f+A*.005f)*L,.006f*L,M(0xffffff,GLOW),7);
     if(close){
       for(int j=1;j<6;j++){
         float q=(j-1)*.2f;
         auto gill=[&](float a){return point(.259f-.046f*sinf(a*PI),.081f-.153f*a,i*(.058f+.032f*sinf(a*PI)));};
         r.rod(gill(q),gill(q+.2f),.0032f*L,M(0x986238),5);
       }
       for(int j=0;j<6;j++)for(int k=0;k<10;k++){
         float u=.086f*k+.009f+.042f*(j%2);
         float x=.179f-.32f*u;
         float h=.135f+.01f*sinf(4.7f*u)-.04f*u;
         float d=(j-2.7f)*.231f,rr=(.087f-.031f*u+.007f*sinf(4.7f*u))*sqrtf(1-d*d);
         V mid=point(x,h*d+.013f,i*rr);
         r.oval(mid,A*.0178f*L,B*.0125f*L,C*.0022f*L,M(mix(silver,brown,ramp(.16f,.84f,d))*(.911f+.27f*hashf(j*87+k)),SCALES),6,3);
       }
     }
   }
   finblade(point(.145f,.139f,0),point(.067f,.237f,.015f),point(-.137f,.126f,.018f),point(-.144f,.065f,0));
   V lips=point(.431f,-.02f+.009f*open,0);float radius=L*(.018f+.025f*open);
   r.oval(lips,A*.008f*L,B*radius,C*L*.024f,M(0x4d2b1b),9,5);
   if(close)r.ring(lips+A*.004f*L,B*radius,C*.024f*L,.006f*L,M(0xffae5a,SCALES),14);
 }
};
void shoal(Scene&r){
 const float q=r.q,t=r.time;
 if(q>=7&&q<19.28f)return;
 float release=ramp(19.24f,19.96f,q);
 bool start=q>19&&q<21;
 float grown=q<19?.67f:ramp(19.6f,33,q);
 for(int i=0;i<16;i++){
   Rng g{unsigned(i*238+18297)};
   float phase=i*2.405f;
   float a=t*(.54f+.23f*g())+phase;
   float w=g(.42,.68);
   float x=2.114f+w*sinf(a),y=mix(-.94f,min(r.water-.11f,-.012f),.11f+.79f*g())+.038f*sinf(a*1.48f);
   float z=-.113f-.72f*(i%4)-.25f*(1-cosf(a));
   V dir={w*cosf(a),.063f*cosf(a*1.48f),-.256f*sinf(a)};
   float size=g(.29,.51)*(.61f+grown*.49f);
   if(q>38.2f&&i<4)continue;
   if(q>=27&&q<28.4f&&z>-.88f)z-=.94f;
   if(start){
      float u=ramp(19.26f+i*.026f,19.566f+i*.027f,q);
      if(u<.01f)continue;
      V p=bez({2.584f,1.01f,-1.696f},{2.301f,.387f,-1.62f},{x,y,z},u);
      x=p.x;y=p.y;z=p.z;dir=mix(V{-.32f,-1,.116f},dir,ramp(.65f,1,u));
      if(u>.45f&&u<1.f)r.rings.push_back({x,z,(u-.45f)*.548f,1.25f*(1-u)});
      size*=.79f;
   }
   if((q<7||q>=20)&&(i%3==0 || i==7)){
      float l=1-ramp(35.09f+i*.04f,35.34f+.047f*i,q);
      float en=q<7?1:ramp(20.f,20.76f+i*.06f,q);
      float slide=en*l;
      float zz=-.078f-(i%4)*.403f;
      float px=-.824f+1.677f*sinf(.421f*t+phase),py=.105f+.037f*sinf(2*t+i);
      if(q>=34&&q<35){
         px=mix(px,-2.85f+.218f*i,ramp(34,34.92f,q));
      }
      if(q>=35&&q<36.6f){
         float u=ramp(35.035f,35.56f+.023f*i,q);
         px=mix(-2.85f+.218f*i,1.72f,u);l=1-ramp(35.49f+.014f*i,35.67f+.026f*i,q);
         slide=l;
         py=min(py,r.water-.058f);
      }
      if(q<35&&en<1.f){
         float u=ramp(20.f+i*.018f,20.83f+i*.045f,q);
         px=mix(1.804f,-2.4f+.182f*i,u);py=mix(-.218f,.106f,ramp(0,.178f,u));
         slide=ramp(20,20.21f,q);
      }
      x=mix(x,px,slide);z=mix(z,zz+.019f*sinf(t+i),slide);
      y=mix(y,py,slide);
      if(x<1.08f)y=max(y,bed(x,r.depth)+.056f);
      dir=mix(dir,V{q>=35?1.f:q<21.6f&&q>=20?-1.f:cosf(.421f*t+phase),.036f*cosf(2*t+i),.11f*sinf(.421f*t+phase)},slide);
      if((q>3&&q<6.1)||(q>21&&q<22)||(q>24&&q<25))continue;
   }
   if(i==1&&q>=27&&q<31){
     float v=ramp(27.86f,28.77f,q)*(1-ramp(30.44f,30.96f,q));
     float turn=PI*ramp(30.37f,30.66f,q);
     x=mix(1.75f,2.846f+.031f*sinf(t*3),v);
     z=(q<28.4f?-1.01f:-.743f)-.039f*sin(t*2);y=mix(-.112f,.342f+.025f*sinf(t*3.14f),v);
     dir={cosf(turn),.13f*cosf(t*3),sinf(turn)};size=.409f;
   }
   if(i==4&&q>=27&&q<31){
     x=2.338f+.219f*sin(t*1.19f);z=q>28.39f?-.35f:-1.22f;y=.119f+.058f*sinf(t);dir={cosf(t*1.19f),.15f,-.337f*sinf(t*1.19f)};
   }
   if(q>35.38&&y>r.water-.077f)y=r.water-.077f;
   Carp{r,{x,y,z},dir,size,phase,g(.016f,.945f)}.draw();
 }
 if(q>20.07f&&q<21){
    float u=ramp(20.02f,21,q);
    Carp{r,{(q<20.42f?mix(2.03f,1.19f,ramp(20.06f,20.42f,q)):mix(1.19f,-1.21f,ramp(20.42f,21.f,q))),.129f+.024f*sinf(t*5),-.076f},{-1,.058f*sinf(t*3),.051f},.356f,.5f,.76f}.draw();
 }
 if(q>=33&&q<34){
    float u=ramp(33,34,q);
    Carp{r,{mix(-1.61f,-.265f,u),.14f+.017f*sinf(t*5),-.076f},{1,.094f*sinf(t*3),.049f},.447f,.5f,.646f}.draw();
    Carp{r,{mix(-.829f,-1.455f,u),.088f+.019f*sinf(t*4),-.185f},{-1,.036f*sinf(t*3),.05f},.318f,.85f,.08f}.draw();
 }
 if(q>=38.2f){
    float lift=ramp(38.3f,38.93f,q);
    V c={2.238f,-.47f+.985f*lift+.038f*sin(t*3.0f),-.799f};
    for(int i=0;i<4;i++){
     V p=c+V{.041f*cosf(t*7.11f+i),-.209f+.072f*i+.019f*sinf(t*18+i),.114f*cosf(i*3.f)};
     Carp{r,p,{i%2?1.f:-1.f,.253f*sinf(t*11.4f+i),.211f},.401f+i*.031f,t+i,i*.291f}.draw();
    }
    if(lift<.73f)r.rings.push_back({c.x,c.z,.432f+lift*.56f,.79f});
 }
}
