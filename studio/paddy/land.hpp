#pragma once
#include "field.hpp"
float ropez(float q){
 if(q<3)return -4.92f+3.66f*q/3;
 if(q>=22&&q<25)return -5.05f+4.54f*(q-22)/3;
 return 10.f;
}
float ropey(float x){return .757f+.561f*sq(x/3.625f);}
float bank(float q){return .396f+.247f*(1-ramp(7,7.9f,q)+ramp(14,14.89f,q));}
float growth(float q){
 if(q<8)return .924f*(1-ramp(7.05f,7.94f,q));
 if(q<13)return .285f*ramp(9.3f,10,q)*(1-ramp(12,12.9f,q));
 return .29f*ramp(15.8f,16.76f,q)+.64f*ramp(18.9f,20.24f,q)+.292f*ramp(30.84f,31.83f,q);
}
float bed(float x,float deep){
 const float points[]={-3.42,-3.29,1.01,1.29,1.77,2.63,3.04,3.25};
 float y[]={.025f,.019f,-.053f,-.072f-.44f*deep,-.078f-1.11f*deep,-.081f-1.13f*deep,-.085f-.55f*deep,-.09f};
 for(int j=0;j<7;j++)if(x<points[j+1])return mix(y[j],y[j+1],(x-points[j])/(points[j+1]-points[j]));
 return -.09f;
}
void setField(Scene&sc){
 float q=sc.q;
 sc.maturity=ramp(30.61f,31.85f,q);sc.storm=ramp(24.88f,25.82f,q)*(1-ramp(29.88f,31.42f,q));
 sc.heat=ramp(9.8f,10.45f,q)*(1-ramp(10.71f,11.08f,q));
 sc.depth=(1-ramp(7.22f,7.94f,q))+ramp(13.21f,13.89f,q);
 float w=.275f;
 if(q>=7&&q<9)w=mix(w,-1.46f,ramp(7.14f,7.91f,q));
 if(q>=9&&q<13)w=-.15f+.233f*ramp(9.06f,9.85f,q)+.288f*ramp(11.08f,11.8f,q)-.54f*ramp(12.24f,12.89f,q);
 if(q>=13&&q<15)w=-1.55f;
 if(q>=15&&q<20)w=-1.24f+1.39f*ramp(15.02f,15.94f,q)+.128f*ramp(19,19.94f,q);
 if(q>=25)w=.275f+.21f*ramp(25.3f,26.56f,q)+.08f*ramp(26.56f,27.22f,q)-.29f*ramp(30.31f,31.2f,q);
 if(q>=35)w=.275f-.42f*ramp(35.04f,36.18f,q)-.188f*ramp(36.18f,36.94f,q);
 sc.water=w;
}
void Scene::field(){
  float xk[]={-35,-4.5f,-4.24f,-3.56f,-3.42f,-3.29f,1.01f,1.29f,1.77f,2.63f,3.04f,3.25f,3.48f,4.18f,4.44f,35};
  float bh=bank(q);
  float yk[]={.184f,.184f,bh,bh,.025f,.019f,-.053f,-.072f-.44f*depth,-.078f-1.11f*depth,-.081f-1.13f*depth,-.085f-.55f*depth,-.09f,bh,bh,.184f,.184f};
  auto ground=[&](float x){for(int j=0;j<15;j++)if(x<xk[j+1])return mix(yk[j],yk[j+1],(x-xk[j])/(xk[j+1]-xk[j]));return .2f;};
  for(int i=0;i<15;i++){
   float slice=q>=27&&q<28.4f?-.836f:0;
   cut=slice;
   V p{xk[i],yk[i],slice},e{xk[i+1],yk[i+1],slice};
   M side(i<1||i>=14?0x7e983a:0xad7849,i<1||i>=14?GRASS:SOIL);
   face(p,e,{e.x,e.y,-5.63f},{p.x,p.y,-5.63f},side);
   face(p,e,{e.x,-65,slice},{p.x,-65,slice},M(0xa55b2b,CUT));
   face({p.x,p.y,-5.62f},{e.x,e.y,-5.62f},{e.x,bh,-5.83f},{p.x,bh,-5.83f},M(0x83552a,SOIL));
  }
  face({-5,bh,-5.82f},{5,bh,-5.82f},{5,bh,-6.12f},{-5,bh,-6.12f},M(0x92ac2a,GRASS));
  face({-5,bh,-6.12f},{5,bh,-6.12f},{5,.18f,-6.42f},{-5,.18f,-6.42f},M(0x7c9828,GRASS));
  // Sparse stones, exposed roots, wild grasses on both bunds.
  Rng rnd{845391};
  for(int i=0;i<1550;i++){
   float side=i%2==0?-1:1;
   float x=side*(rnd(3.38f,6.14f)+(side<0?.16f:0)),z=rnd(-5.6f,0.f);
   float g=ground(x);
   V p{x,g,z};
   if(x>3.36f&&x<4.26f&&z<-.59f&&z>-1.15f)continue;
   if(z>cut-.015f)continue;
   if(!visible(p,.323f))continue;
   Rng h{unsigned(84191+i*1743)};
   if(i%5==0){ell(p,{h(.02,.10),h(.02,.06),h(.025,.08)},M(mix(rgb(0x8d6e53),rgb(0xe4cc90),h()),STONE),6,4);continue;}
   if(abs(x)>3.64f&&abs(x)<4.07f&&i%3!=0)continue;
   float size=h(.035f,.215f);
   for(int j=0;j<6;j++){
    V d=dir(h()*TAU),e=d.cross(Y);
    V a=p+d*size*h(0,.4),b=a+(Y*h(.41f,1.04f)+d*h(.19f,.61f))*size;
    V wd=e*size*.111f;
    triangle(a-wd,a+wd,b,M(mix(rgb(0x456219),rgb(0xb8be38),h()),FOLIAGE));
   }
  }
  float ht=growth(q);
  for(int i=0;i<155;i++){
   float x=rnd(-4.35,4.27);
   if((x>1.02&&x<3.25)||(x<1.01&&x>-3.42&&ht<.035)) continue;
   V a{x,ground(x)-.003f,.005f};
   if(cut<0||!visible(a,.4f)) continue;
   Rng r{unsigned(467*i+1)};
   for(int j=0;j<4;j++){
     V b=a+V{r(-.042,.044),-r(.026,.165),.0001f};
     V c=b+V{r(-.053,.07),-r(.032,.146),.0001f};
     V e=c+V{r(-.075,.082),-r(.032,.189),.0001f};
     float w=r(.0018,.0045);M cm(mix(rgb(0x472611),rgb(0xc68648),r()),ROOT);
     face(a-X*w,a+X*w,b+X*w,b-X*w,cm);face(b-X*w,b+X*w,c+X*w,c-X*w,cm);triangle(c-X*w,c+X*w,e,cm);
   }
  }
  if(ht>.008f){
   for(int i=0;i<12;i++)for(int j=0;j<14;j++){
    Rng h{unsigned(294881+i*344+j*53)};
    float x=-3.19f+i*.36f+h(-.028f,.028f),z=-.195f-.399f*j+h(-.03f,.03f);
    if(((q>=3&&q<6)||(q>=21&&q<22)||(q>=24&&q<25))&&j<=1)z-=.314f;
    if((q>=27&&q<28.4f)&&z>-.836f)continue;
    float y=ground(x);
    V p{x,y,z};float r=ht*h(.85f,1.082f);
    if(!visible(p+Y*r*.5f,.76f*r))continue;
    int count=span<2.4f?26:20;
    float wind=(sinf(time*2.54f-x*1.65f+z*1.48f)*.046f+.07f*storm)*(1+.68f*storm);
    float rope=ropez(q);
    float hit=rope==10?0.f:ramp(.42f,.0f,abs(z-rope-.06f))*ramp(.13f,-.11f,ropey(x)-r);
    float fw=.244f*hit;
    float gold=maturity*h(.82f,1);
    for(int l=0;l<count;l++){
      V d=dir(h()*TAU),e=Y.cross(d);
      V a=p+d*h(0,.066f);
      float rh=h(.62f,1.05f),g=h(.08,.38),droop=h(.01,.26);
      V b=a+(Y*rh*.78f+d*g*.15f+X*(wind*.36f)+Z*fw*.36f)*r;
      V c=a+(Y*(rh-droop-hit*.207f)+d*g+X*wind+Z*fw)*r;
      float w=h(.011,.024)*min(1.f,ht*2.4f);
      if(span<1.6)w*=.72f;
      V base=mix(rgb(0x28631d),rgb(0xa1c92d),h());
      M col(mix(base,mix(rgb(0x968024),rgb(0xf4bd36),h()),gold),LEAF);
      int steps=span<2.64?7:4;
      Vert la{},lb{};
      for(int k=0;k<=steps;k++){
        float u=float(k)/steps;V cen=bez(a,b,c,u);
        V v=e*cosf(.766f*u)+d*sinf(.766f*u);
        V n=(mix(b-a,c-b,u)).cross(v).unit();
        V wt=v*w*(k==steps?0.f:.44f+.56f*sinf(PI*powf(u,1.32f)));
        M cm=col*(.45f+.64f*ramp(0,.87f,u));
        Vert aa=vert(cen-wt,n,cm),bb=vert(cen+wt,n,cm);
        if(k)quad(la,lb,bb,aa,LEAF);
        la=aa;lb=bb;
      }
    }
    if(gold>.06f)for(int k=0;k<5;k++){
      V d=dir(k*2.41f+i*2.2f+j*.54f);V top=p+(Y*h(.81f,1.03f)+X*wind+d*.083f)*r;
      float size=gold*h(.15,.285);V b=top+d*.11f+Y*.099f,c=top+d*size-Y*size*.56f;
      pipe(p,top,.009f,.004f,M(0xcc9d24,FOLIAGE),4,false);
      V a=top;
      for(int n=1;n<=8;n++){
        V u=bez(top,b,c,n/8.f),v=u+Y.cross(d)*.012f*(n%2?1:-1);
        float w=h(.013f,.024f)*gold;
        M col(mix(rgb(0xd98e1d),rgb(0xffdc60),h()),LEAF);
        if(span<3.f)oval(v,X*w,Y*(w*1.6f),Z*w,col,5,3);
        else pipe(a,v,w,w*.8f,col,4,false);
        a=v;
      }
    }
   }
  }
  // The overflow tube is cut open along its length on the near side.
  if(q>=26.93f || q<7){
    float reveal=q<7?1.f:ramp(26.94f,27.64f,q);
    float z=-.83f;
    V l{3.117f,.374f,z},c{4.63f,.355f,z};V e=mix(l,c,reveal);
    M pvc(0xa7c3c7,METAL),frame(0x36494b,METAL);
    for(int j=0;j<24;j++){
      float a=TAU*j/24,b=TAU*(j+1)/24;
      V off=(Y*cosf(a)+Z*sinf(a)),eoff=(Y*cosf(b)+Z*sinf(b));
      if(q>=27.f&&q<28.4f&&j>0&&j<11)continue;
      face(l+off*.163f,l+eoff*.163f,e+eoff*.163f,e+off*.163f,pvc);
    }
    for(V p:{l,e})ring(p,Y*.164f,Z*.164f,.023f,pvc,24);
    // View into the water-facing end of the mesh.
    if(q>=27&&q<28.4f){
       V v=l+Z*.02f;V b=e+Z*.02f;
       face(v-Y*.144f,b-Y*.144f,b+Y*.145f,v+Y*.145f,M(0x395268,GLOW));
       for(int j:{-1,1})rod(v+Y*(.15f*j),b+Y*(.15f*j),.024f,M(0xc2d0cc,METAL),8);
    }
    if(q<7||q>=29){
     float rise=q<7?0.f:1-ramp(29.02f,29.47f,q);
     V a=l-X*.029f+Y*(rise*.58f);
     ring(a,Y*.164f,Z*.164f,.012f,frame,30);
     for(int k=-6;k<=6;k++){
       float u=k*.024f,v=sqrtf(sq(.163f)-sq(u));
       rod(a+Y*u-Z*v,a+Y*u+Z*v,.0039f,frame,5);
       rod(a+Z*u-Y*v,a+Z*u+Y*v,.0039f,frame,5);
     }
    }
    if(q>=27.5f&&q<=30.99f){
      float flow=ramp(27.5f,27.9f,q)*(1-ramp(30.64f,31,q));
      for(int i=-5;i<=5;i++){
       V a=l+Z*i*.021f-Y*.086f;
       M m(mix(rgb(0x1e9dc3),rgb(0x65cdee),hashf(i)),STREAM);
       rod(a,e+Z*i*.021f-Y*.078f,.041f*flow,m,6);
       V last=e+Z*i*.021f-Y*.078f;
       for(int j=1;j<=10;j++){
        float u=j*.1f;
        V b=e+X*(u*.66f)+Z*(i*.021f+sin(time*12+j)*.008f)-Y*(.08f+u*u*.33f);
        pipe(last,b,.034f*flow,.034f*flow,m,5,false);last=b;
       }
      }
      for(int j=0;j<37;j++){
       float u=fr(j*.788f+time*.98f);V p=l+X*(u*2.01f)-Y*(.021f+.23f*sq(ramp(.75f,1,u)))+Z*(hashf(j)-.5f)*.21f;
       ell(p,{.034f,.009f,.008f},M(0xdafaff,GLOW),5,3);
      }
    }
  }
  if(storm>.02f){
    for(int i=0;i<19;i++){
     float age=fr(time*1.66f+hashf(i));
     int id=273*i+int(time*1.66f+hashf(i));
     rings.push_back({-3.24f+hashf(id)*6.32f,-3.4f*hashf(id+2),age*.153f,storm*.87f*(1-age)});
    }
  }
}
