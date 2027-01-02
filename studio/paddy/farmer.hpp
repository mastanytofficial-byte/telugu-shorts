#pragma once
#include "field.hpp"
struct Farmer{
 Scene &r;
 V pos;float ang,walk,phase,lean;
 int who;
 V fwd,side;
 V pal[2];
 V pt(float x,float y,float z=0){return pos+side*x+Y*y+fwd*z;}
 V upper(float x,float y,float z=0){return pt(x,.894f+(y-.894f)*cosf(lean)-z*sinf(lean),z*cosf(lean)+(y-.894f)*sinf(lean));}
 void make(){
   fwd=dir(ang);side=Y.cross(fwd);float time=r.time;
   if(!r.visible(pos+Y*.96f,1.36f))return;
   float bob=walk*.041f*abs(cosf(phase))+.004f*sinf(time*2.2f);
   M skin(who?0x94481f:0xa9592e,SKIN),hair(0x201912),shirt(who?0xe27a21:0x1697a2,CLOTH),lungi(who?0x244b75:0xf6e4bd,CLOTH);
   M edge(who?0xf0c265:0x9b3622,CLOTH);
   float hips=.896f+bob;
   auto ringmesh=[&](initializer_list<V> shape,M c,float fold,bool body){
     Vert last[29];
     int k=0;
     for(V sh:shape){
       Vert pre{},old{};
       for(int j=0;j<=28;j++){
         float a=TAU*j/28;
         float wrinkle=fold*(.6f+.4f*cosf(11*a+sh.y*.98f));
         float x=(sh.x+wrinkle)*cosf(a),z=(sh.z+wrinkle)*sinf(a);
         V u=body?upper(x,sh.y+bob,z):pt(x,sh.y+bob,z);
         V n=(side*cosf(a)+fwd*sinf(a)+Y*(body&&sh.y>1.37f?.68f:0.f)).unit();
         Vert p=r.vert(u,n,c*(.97f+.05f*sinf(11*a)));
         if(k&&j)r.quad(old,last[j],p,pre,c.type);
         if(k)old=last[j];pre=p;last[j]=p;
       } k++;
     }
   };
   for(int i:{-1,1}){
    float sgn=float(i);
    float step=walk*.279f*sinf(phase)*i,lift=walk*.123f*max(0.f,cosf(phase)*i);
    V hip=pt(.088f*i,hips),ankle=pt(i*.121f,.081f+lift,step),toe=pt(i*.121f,.055f+lift,step+.07f);
    V knee=mix(hip,ankle,.51f)+fwd*(.052f+lift*.86f)+side*.022f*sgn;
    r.pipe(hip,knee,.101f,.078f,lungi,12);
    r.pipe(knee,ankle,.072f,.036f,skin,12);r.ball(knee,.072f,skin,11);
    r.oval(toe,side*.067f,Y*.047f,fwd*.129f,skin,10,6);
    r.oval(toe-Y*.035f,side*.072f,Y*.019f,fwd*.148f,M(0x352218),10,4);
    r.rod(toe+side*.048f+fwd*.048f,toe-side*.043f+fwd*.048f,.023f,M(0x583522),7);
   }
   ringmesh({{.197f,.965f,.161f},{.202f,.789f,.152f},{.219f,.549f,.17f},{.222f,.461f,.188f}},lungi,.015f,false);
   ringmesh({{.223f,.484f,.189f},{.225f,.462f,.19f}},edge,.015f,false);
   ringmesh({{.214f,.857f,.151f},{.178f,1.031f,.143f},{.215f,1.31f,.146f},{.226f,1.393f,.121f},{.101f,1.463f,.083f},{.076f,1.47f,.073f}},shirt,.006f,true);
   for(int i=0;i<4;i++)r.ball(upper(0,1.369f-.113f*i+bob,.15f),.009f,M(0xeff0db),6);
   r.rod(upper(0,1.42f+bob),upper(0,1.56f+bob),.072f,skin,13);
   for(int i:{-1,1}){
     V sh=upper(.211f*i,1.375f+bob);
     V hand=pal[(i+1)/2];
     if(hand.len2()<.001)hand=pt(i*.264f,.836f+bob,.045f-.23f*walk*sinf(phase)*i);
     V d=(hand-sh).unit();
     V off=side*i*.32f-Y*.9f-fwd*.36f;
     off=(off-d*off.dot(d)).unit();
     V elbow=mix(sh,hand,.485f)+off*sqrtf(max(.001f,.1024f-.25f*(sh-hand).len2()));
     V cuff=mix(sh,elbow,.766f);
     r.ball(sh,.092f,shirt,12);r.pipe(sh,cuff,.101f,.081f,shirt,12);
     r.pipe(mix(sh,cuff,.83f),cuff,.087f,.09f,shirt*.81f,12);
     r.pipe(cuff,elbow,.068f,.052f,skin,12);r.ball(elbow,.052f,skin,12);
     r.pipe(elbow,hand,.057f,.033f,skin,12);
     r.oval(hand,side*.058f,Y*.064f,fwd*.058f,skin,11,6);
     r.ball(hand+fwd*.036f+Y*.026f,.027f,skin,8);
     for(int n=0;n<3;n++)r.oval(hand-Y*(n*.021f)+side*i*.029f,side*.028f,Y*.014f,fwd*.048f,skin,7,5);
   }
   V head=upper(0,1.635f+bob,.036f);
   float pitch=.128f+.077f*sinf(time*1.7f)+.35f*lean;
   V A=side,B=Y*cosf(pitch)+fwd*sinf(pitch),C=fwd*cosf(pitch)-Y*sinf(pitch);
   auto ell=[&](V p,float x,float y,float z,M col){r.oval(p,A*x,B*y,C*z,col,14,9);};
   ell(head,.134f,.174f,.138f,skin);ell(head-B*.074f+C*.024f,.111f,.104f,.113f,skin);
   ell(head+B*.062f-C*.038f,.144f,.128f,.135f,hair);
   for(int i:{1,-1}){
     ell(head+A*i*.129f,.026f,.04f,.026f,skin);
     ell(head+A*i*.049f+C*.123f,.026f,.012f,.014f,M(0xfff7ea));
     ell(head+A*i*.046f+C*.135f,.0102f,.011f,.005f,hair);
     r.rod(head+A*i*.022f+C*.138f+B*.031f,head+A*i*.079f+C*.121f+B*.038f,.009f,hair,8);
     r.rod(head+C*.145f-B*.07f,head+A*i*.055f+C*.124f-B*.081f,.014f,hair);
   }
   ell(head+C*.134f-B*.039f,.024f,.034f,.029f,skin);
   ell(head+C*.124f-B*.104f,.041f,.007f,.009f,M(0x692a1e));
   // Cotton head wrap and the short ends of the towel.
   M fabric(who?0xe64e2b:0xffedcc,CLOTH);
   ell(head+B*.126f,.172f,.101f,.18f,fabric);
   for(int i=0;i<3;i++){
     V mid=head+B*(.077f+i*.041f);
     r.oval(mid,A*.177f+B*(i==0?.019f:-.026f),B*.04f,C*.182f,fabric*(.81f+.097f*i),17,7);
   }
   ell(head-A*.164f+B*.085f,.042f,.048f,.067f,fabric);
   r.pipe(head-A*.16f+B*.071f,head-A*.17f-B*.119f-C*(.056f+sin(time*3)*.013f),.036f,.047f,fabric,8);
   for(int j=0;j<2;j++)r.rod(upper(-.114f+j*.028f,1.47f+bob,.053f),upper(-.128f+j*.028f,1.124f+bob,.126f),.029f,edge,6);
 }
};
void people(Scene &r){
 float q=r.q,t=r.time,bh=bank(q);
 float rz=ropez(q);
 if(rz<1){
   V ends[2];
   for(int i=0;i<2;i++){
    int sign=i*2-1;
    float x=i?3.69f:-3.78f;
    V p=V{x,bh,rz-.31f};
    Farmer f{r,p,PI*.5f+sign*.39f,1,t*4.25f+i*1.09f,.18f,i};
    V h={sign*3.545f,ropey(3.545f)+.025f*sinf(t*4.25f+i),rz};
    f.pal[1-i]=h;ends[i]=h;f.make();
   }
   V last=ends[0];
   for(int i=1;i<=128;i++){
    float u=i/128.f;V b=mix(ends[0],ends[1],u);
    b.y-=.535f*4*u*(1-u);
    b.z+=.06f*sinf(u*PI)*sinf(t*3.1f);
    r.pipe(last,b,.0245f,.0245f,M(i%2?0xffc847:0xee8b20,GLOW),8,false);
    last=b;
   }
 }else if(q>=13&&q<15){
   float k=t*3.59f;
   float dug=ramp(13.1,13.73,q);
   V p={3.69f,bh,-1.67f-.92f*dug};
   float angle=PI-.21f;
   Farmer f{r,p,angle,0,t,.39f+.275f*cosf(k),0};
   V a=p+V{-.52f,.954f-.31f*cosf(k),-.14f};
   V b=p+V{-.924f-.31f*sinf(k),-.15f+.419f*(1-cosf(k)),.28f};
   f.pal[0]=mix(a,b,.34f);f.pal[1]=a;f.make();
   r.rod(a+(a-b)*.26f,b,.032f,M(0xb77433,WOOD),10);
   r.block(b,Z*.14f,(b-a).unit()*.176f,(b-a).cross(Z).unit()*.011f,M(0x697781,METAL));
   for(int j=0;j<25;j++){
     float v=fr(t*.568f+j*.049f);
     V pos=mix(V{1.86f+hashf(j)*.72f,0,-2.4f},V{3.78f,bh,-2.8f+hashf(j*138)*2.4f},v)+Y*(v*(1-v)*5.f);
     r.ball(pos,.019f+.069f*hashf(j+14),M(0x994920,STONE),5);
   }
 }else if(q>6&&q<13){
    Farmer f{r,{-2.85f,bh,-5.965f},1.107f,0,t,.12f,0};f.make();
 }else if(q>=15&&q<22){
    V p{3.691f,bh,-1.775f};
    float lean=ramp(19,19.48f,q)*(1-ramp(19.89f,20.13f,q));
    Farmer f{r,p,PI-.212f,0,t,.055f+lean*.655f,0};
    if(q>18.72f&&q<20.18f){
     V c=p+V{-.64f-.35f*lean,.685f-.29f*lean,.08f};
     float a=lean*1.983f; V up=Y*cosf(a)-X*sinf(a),d=Y.cross(Z)*cosf(a)+Y*sinf(a);
     V base=c-up*.186f,top=c+up*.186f;
     r.pipe(base,top,.171f,.22f,M(0x137eb5,METAL),22,false);
     r.rod(base,base+up*.019f,.174f,M(0x13689d),18);
     r.ring(top,Z*.219f,d*.219f,.017f,M(0x78dbef,METAL),24);
     f.pal[0]=c-Z*.201f;f.pal[1]=c+Z*.201f;
    }
    f.make();
 }else if(q>=31&&q<38){
   Farmer f{r,{-3.905f,bh,-2.48f},.41f,0,t,.114f,1};f.make();
 }else if(q>=38){
    float lift=ramp(38.3f,38.93f,q);
    V p={3.691f,bh,-1.072f};
    V hand=p+V{-.666f,.667f+.292f*lift,.081f};
    V c={2.238f,-.47f+.985f*lift+.038f*sin(t*3.0f),-.799f};
    Farmer f{r,p,PI-.245f,0,t,.678f-.42f*lift,0};
    f.pal[0]=hand;f.pal[1]=mix(hand,c,.201f)+Z*.049f;f.make();
    r.rod(hand+(hand-c)*.344f,c+X*.397f,.026f,M(0x925419,WOOD),9);
    r.ring(c,X*.41f,Z*.32f,.019f,M(0xa9b7ac,METAL),42);
    M twine(0xeee1b9,CLOTH);
    for(int j=0;j<24;j++){
      float u=j*TAU/24;
      V offset=X*(cosf(u)*.402f)+Z*(sinf(u)*.314f);
      r.rod(c+offset,c+offset*.54f-Y*.296f,.004f,twine,4);
      r.rod(c+offset*.54f-Y*.296f,c-Y*.326f,.004f,twine,4);
    }
    for(int j=1;j<=6;j++){
      float k=1-j*.076f;
      r.ring(c-Y*(j*.049f),X*.401f*k,Z*.319f*k,.003f,twine,24);
    }
    if(lift>.35f)for(int i=0;i<29;i++){
      float u=fr(t*1.6f+i*.268f);
      V a=c+dir(i*2.43f)*.182f-Y*(.29f+sq(u)*.79f);
      if(a.y>r.water)r.ell(a,{.007f,.019f,.007f},M(0xbffaff,STREAM),5,3);
    }
 }
}
