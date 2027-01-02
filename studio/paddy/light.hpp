#pragma once
#include "field.hpp"
V Scene::sky(V v){
  v=v.unit();
  V base=mix(rgb(0xfff6da),rgb(0x52afe7),s((v.y+.05f)*2.58f));
  float d=1/max(.09f,v.y+.12f),x=v.x*d*2.64f+time*.012f,y=v.z*d*1.9f;
  float cloud=noise(x,y)*.59f+noise(x*2.6f,y*2.6f)*.26f+noise(x*5,y*5)*.15f;
  base=mix(base,rgb(0xfffffb),.8f*ramp(.52f,.8f,cloud));
  return mix(base,mix(rgb(0x738697),rgb(0xd1dde0),cloud),storm*.98f);
}
V Scene::soil(V p,bool wall){
  float x=p.x+(wall?0:p.y*.51f),y=wall?p.y:p.z+p.y*.73f;
  float coarse=noise(2.4f*x,2.9f*y),n=noise(17*x,19*y),sand=noise(91*x,96*y),grit=noise(235*x,232*y);
  float mottle=(coarse-.5f)*.27f+(n-.5f)*.22f+(sand-.5f)*.26f+(grit-.5f)*.19f;
  V c=mix(rgb(0x99522d),rgb(0xc58149),ramp(-2.3f,.21f,p.y+coarse*.24f));
  if(!wall)c=mix(rgb(0x845033),rgb(0xb98d56),.25f+.7f*ramp(-.08f,.29f,p.y));
  if(wall){
    c=mix(c,rgb(0x935330),.61f*ramp(-.65f,-.11f,p.y+.12f*coarse));
    c=mix(c,rgb(0x764124),.53f*ramp(-2.45f,-3.12f,p.y+noise(.6f*x,y)*.7f));
    float a=sq(1-fr(coarse*12+n*2));
    c=c*(.99f+.046f*a);
    for(int k=0;k<2;k++){
      float f=k?14.7f:5.2f,u=x*f,v=y*f*1.22f;
      int i=floorf(u),j=floorf(v);float z=tex[i&511][j&511];
      if(z<.46f)continue;
      float sz=.078f+z*.172f;
      float dx=fr(u)-(.23f+.53f*fr(z*23)),dy=fr(v)-(.26f+.49f*fr(z*53))+dx*(fr(z*91)-.5f);
      float rr=(sq(dx)+sq(dy)*1.49f)/(sz*sz);
      if(rr<1.24f){
        if(rr>1)c=c*.66f;
        else c=mix(c*.78f,rgb(0xf0c796),fr(z*49)*.85f)*(1+.37f*(dy-dx)/sz-.31f*rr);
      }
    }
  }
  return c*(1+mottle);
}
V Scene::reflectWater(V p,V in,float len,V c,float shade){
  float t=time,x=p.x,z=p.z;
  float n1=noise(x*5.4f+t*.49f,z*15.6f-t*.28f),n2=noise(x*11-t*.86f,z*35+t*.87f),n3=noise(x*20+t*.93f,z*65-t*.66f);
  float wax=n1*.45f+n2*.36f+n3*.19f;
  float r=0;
  for(auto &e:rings){
    float dx=x-e.x,dz=z-e.z;
    if(abs(dx)+abs(dz)>1.65f*e.r+.12f)continue;
    float d=sqrtf(dx*dx+dz*dz)-e.r;
    r+=e.amp*(s(1-abs(d)*85)-.55f*s(1-abs(d+.014f)*100)+.41f*s(1-abs(d+.052f)*80));
  }
  float fres=1-clamp1(-in.y);
  fres=sq(sq(fres));
  float glint=s((wax-.677f)*9)*(.2f+.8f*n3);
  float fac=.15f+.38f*fres+.16f*(wax-.2f);
  float ridges=.5f+.5f*sinf(z*51.f+n1*4+n3*2+t*1.8f);
  V skyc=mix(rgb(0x87dee8),rgb(0xe1faf7),wax)*shade;
  V surface=mix(c,skyc,fac)+W*(glint*92*shade+8*ridges+clamp1(r)*96+min(0.f,r)*45);
  return mix(surface,V{143,196,207}*(.5f+.45f*wax),storm*.22f);
}
inline uint8_t toByte(float a){return (uint8_t)max(0.f,min(255.f,a+.5f));}
void Scene::finish(){
  float invf=1.f/focal;
  const V deep=mix(rgb(0x087990),rgb(0x0c6877),storm);
  V rX=right*invf,rY=up*invf;
  for(int y=0;y<h;y++){
   V start=fw+rY*(h*.5f-y)-rX*(w*.5f);
   for(int x=0;x<w;x++){
    int i=y*w+x;
    V ray=start+rX*x;
    float iz=zmap[i];
    if(iz==0){colors[i]=sky(ray);continue;}
    float d=1.f/iz;
    V p=eye+ray*d;
    Pixel src=buf[i];
    int k=src.mat;V c=src.color;
    if(k==SOIL||k==CUT)c=soil(p,k==CUT);
    if(k==WALL||k==STONE||k==GRASS||k==ROOF||k==WOOD){
      float u=p.x+p.z*.659f,v=p.y+p.z*.74f;
      float t=noise(u*9.1f,v*8.3f)*.48f+noise(u*56,v*58)*.52f;
      c=c*(1+(t-.5f)*(k==WALL?.16f:k==GRASS?.68f:.35f));
    }
    float sunlit=1;
    if(k!=CUT&&k!=GLOW&&k!=STREAM&&k!=SKYHILL){
      sunlit=shadowAt(p,src.lit);
      float sunAmount=(1-.81f*storm)*src.lit*sunlit;
      float ao=1;
      if(x>=7&&x<w-7&&y>=7&&y<h-7){
         int near=0;
         for(int l:{w*3,-w*3,3,-3,5+5*w,5-5*w,-5-5*w,-5+5*w}){
          float e=(zmap[i+l]-iz)*d;near+=e>.0045f&&e<.075f;
         }
         ao-=near*.031f;
      }
      V light=mix(V{.656f,.69f,.76f},V{.68f,.745f,.83f},storm)+V{.62f,.545f,.406f}*sunAmount;
      c=c*light*ao;
    }
    if(k==CUT)c=c*(1-.19f*storm);
    if(k==SCALES&&p.y<water)c=c*1.07f;
    if(k!=ROOT&&k!=CUT&&k!=GLOW&&k!=STREAM &&water>-2 &&p.y<water+.002f &&p.x>=waterMin-.04f&&p.x<=waterMax+.04f&&p.z>=waterBack &&p.z<.005f){
       float tf=ray.z<-.00001f?max(0.f,(cut-eye.z)/ray.z):0.f;
       float ts=ray.y<-.00001f?max(0.f,(water-eye.y)/ray.y):0.f;
       bool top=ts>tf;
       float td=max(ts,tf);
       if(td<=d+.0005f){
         V a=eye+ray*td;
         if((a.x>=waterMin-.02f&&a.x<=waterMax+.02f&&a.z>=waterBack)||k==SCALES){
           float len=max(0.f,(d-td));
           float ca=noise(12*p.x+time*.69f,p.y*17+p.z*11+time*.3f);
           float wa=.81f+.19f*sunlit;
           float underwater=clamp1((water-p.y)/1.1f);
           V tint=mix(rgb(0x33c7cc),deep,.29f+.71f*underwater);
           float dens=min(.96f,len*(top?1.16f:.72f)+.10f);
           if(k==SOIL||k==GRASS)dens=min(.99f,dens+.29f);
           if(k==SCALES){
               dens=min(.422f,dens*.49f);
               c=c*1.155f+V{16,18,15};
           }
           c=mix(c*V{.81f,.99f,1.066f},tint*wa,dens);
           c=c+V{.75f,1,1}*(s(1-abs(ca-.54f)*14)*23*(1-dens)*sunlit);
           if(top)c=reflectWater(a,ray,len,c,.76f+.24f*sunlit);
           else {
             float y0=water-a.y;
             c=c+V{80,66,50}*ramp(.013f,0.f,y0);
             float n=noise(p.x*5+time*.29f,y0*8-time*.7f);
             c=c*(.96f+.11f*n);
           }
         }
       }
    }
    if(q>=28.4f&&q<31.f&&p.z<.01f&&p.z>=-6.f){
       float tint=ramp(water+.012f,water-.025f,p.y);
       if(p.x>3.15f&&k==SOIL){
         c=mix(c,V{28,121,132}+c*.241f,.94f*tint);
       }
       if(k==METAL)c=mix(src.color*.84f+V{8,29,31},c,.41f);
       if(k==SCALES)c=mix(src.color*V{.9f,1.02f,1.08f},c,.51f);
    }
    float fog=ramp(5,32,d-distance)*.82f;
    if(k==SKYHILL)fog=.32f;
    if(heat>0&&k!=CUT&&p.y<water&&p.x>-3.4f&&p.x<3.26f&&p.z>-5.68f)c=mix(c,V{248,154,39},heat*.55f);
    c=mix(c,mix(rgb(0xf6f9e9),rgb(0xadc3cb),storm),fog);
    colors[i]=c;
   }
  }
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    int i=y*w+x;
    float vignette=1-.114f*(sq((x-w*.5f)*2.f/w)+sq((y-h*.46f)*1.7f/h));
    V c=colors[i];
    float blur=clamp1((1-distance*zmap[i]-.05f)*fstop);
    if(blur>.075f){
      float rad=w*.0104f*blur;
      V sum=c;float count=1;
      for(int j=0;j<13;j++){
        float a=j*2.4f,r=rad*sqrtf((j+1)*.076923f);
        int u=clamp(x+int(roundf(cosf(a)*r)),0,w-1),v=clamp(y+int(roundf(sinf(a)*r)),0,h-1);
        if(zmap[u+v*w]*distance<.99f){sum=sum+colors[u+v*w];count++;}
      }
      c=sum/count;
    }
    c=grade(c,vignette);
    out[3*i]=toByte(c.x);out[3*i+1]=toByte(c.y);out[3*i+2]=toByte(c.z);
  }
  if(storm>.06f){
    Rng rr{8745};
    for(int j=0;j<687*storm;j++){
     float speed=rr(.71f,1.71f),depth=rr(.2f,1.f);
     float ym=fr(rr()+speed*time);
     int y=int(ym*h),x=int(fr(rr()-ym*.125f)*w);
     for(int b=0;b<int(w*.064f*depth);b++){
       int u=x-b/6,v=y+b;
       if(u>=0&&v>=0&&u<w&&v<h){
         int i=v*w+u;
         for(int k=0;k<3;k++)out[3*i+k]=toByte(mix(float(out[3*i+k]),244.f,.47f*depth*storm*(1-b/(w*.065f*depth))));
       }
     }
    }
  }
}
