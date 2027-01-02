#pragma once
#include "field.hpp"
void Scene::backdrop(){
  Rng rnd{185971};
  float t=time;
  auto plant=[&](V p,float size,int n){
   if(!visible(p,size*1.9f))return;
   Rng g{(unsigned)(p.x*812+p.z*463+97142)};
   for(int j=0;j<n;j++){
    float a=g()*TAU;
    V d=dir(a),e=d.cross(Y),l=p+d*g(0,.64)*size;
    V tip=l+(Y*g(.52f,1.34f)+d*g(.1f,.78f))*size;
    V mid=mix(l,tip,.47f)+Y*(size*.12f);
    V w=e*size*g(.044f,.135f);
    M c(mix(rgb(0x49782a),rgb(0x9dbb34),g()),FOLIAGE);
    face(l-w*.34f,l+w*.34f,mid+w,mid-w,c*.68f);
    triangle(mid-w,mid+w,tip,c);
   }
  };
  auto palm=[&](V p,float ht,float lean){
   if(!visible(p+Y*ht*.64,ht*1.04f))return;
   auto trunk=[&](float f){return p+Y*ht*f+X*lean*f*(2-f)+Z*.35f*f;};
   for(int j=0;j<30;j++){
     float u=j/30.f;float rr=(.17f-.089f*u+.053f*expf(-17*u))*ht*.17f;
     V b=trunk((j+1)/30.f);
     pipe(trunk(u),b,rr,rr*.97f,M(mix(rgb(0x755433),rgb(0xbaa078),rnd()),WOOD),9,false);
     pipe(b-Y*.022f,b,rr*1.031f,rr*1.06f,M(0x745031,WOOD),9,false);
   }
   V top=trunk(1.f);
   for(int j=0;j<13;j++){
    float a=j*2.39f;V u=dir(a),v=Y.cross(u);
    float len=ht*rnd(.30f,.51f),hang=j*.12f-.42f;
    V tip=top+u*len+Y*(.48f-hang)*len+X*(.065f*sinf(t*1.55f+j));
    V ctrl=top+u*len*.45f+Y*len*(.95f-.4f*hang);
    int n=19;
    for(int h=0;h<n;h++){
      float k=h/float(n);
      V m=bez(top,ctrl,tip,k),b=bez(top,ctrl,tip,(h+1)/float(n));
      V off=(b-m).unit();
      face(m-v*.018f,m+v*.018f,b+v*.016f,b-v*.016f,M(0x778532,FOLIAGE));
      for(float sign:{-1.f,1.f}){
       float w=len*(.11f+.123f*sinf(k*PI))*ramp(1.05f,.78f,k);
       V e=m+(v*sign*.78f+off*.63f-Y*rnd(.52f,.91f))*w*rnd(.82f,1.07f);
       V mid=mix(m,e,.53f)+Y*.108f;
       M c(mix(rgb(0x1c5927),rgb(0x93a839),rnd()*.8f),FOLIAGE);
       face(m,b,mid+off*.043f,mid-off*.046f,c);
       triangle(mid-off*.046f,mid+off*.043f,e,c*.83f);
      }
    }
   }
   for(int j=0;j<9;j++)ell(top+dir(j*2.41f)*.229f-Y*rnd(.12f,.42f),{.122f,.167f,.123f},M(0x809332,FOLIAGE));
  };
  // Hazy ridges, water meadows and the path behind the bund.
  for(int j=0;j<3;j++)for(int i=0;i<89;i++){
    auto hill=[&](float a){return V{a*1.2f-54,-.22f+float(j)*.98f+noise(a*.089f,j*7.7f)*4.4f+noise(a*.513f,j*4.1f)*.49f,-21.f-6*j};};
    V a=hill(i),b=hill(i+1);
    face(a,b,b-Y*8,a-Y*8,M(mix(rgb(0x558449),rgb(0x8cabb0),.41f*j),SKYHILL));
  }
  for(int j=0;j<4;j++){
    float zz=-5.6f-j*5.f;
    face({-26,.17f,zz},{26,.17f,zz},{26,.17f,zz-5.05f},{-26,.17f,zz-5.05f},M(j==0?0xb8ae59:0x87a53f,GRASS));
  }
  box({0,.18f,-7.14f},{28,.047f,1.14f},M(0xcb985b,STONE));
  palm({-4.66f,.15f,-9.4f},5.83f,-.71f);palm({4.65f,.17f,-11.2f},6.52f,.84f);
  palm({-5.9f,.19f,-10.45f},4.7f,-.38f);palm({2.61f,.19f,-11.67f},5.25f,.53f);
  palm({7.74f,.18f,-8.7f},6.98f,-.43f);palm({-9.5f,.18f,-8.2f},6.8f,1.4f);
  for(int i=0;i<9;i++){
    V p{rnd(-16,16),.18f,rnd(-17,-12)};
    float ht=rnd(2.1,3.7);
    pipe(p,p+Y*ht,.132,.082,M(0x49351c,WOOD),7);
    for(int j=0;j<15;j++){
      V c=p+dir(j*2.39f)*rnd(.38f,1.69f)+Y*(ht+rnd(-.51,.81));
      ell(c,{.994f,.87f,.881f},M(mix(rgb(0x1d541f),rgb(0x6c9725),rnd()),FOLIAGE),6,4);
    }
  }
  // Plastered Telugu farmhouse. Rounded clay pan tiles, stepped stone base, shutters, veranda.
  auto home=[&](V p,float b){
    if(!visible(p+Y*1.45f,4*b))return;
    auto P=[&](float x,float y,float z){return p+V{x,y,z}*b;};
    auto B=[&](float x,float y,float z,float a,float h,float d,M m){box(P(x,y,z),V{a,h,d}*b,m);};
    M plaster(0xffedca,WALL),color(0x177579,WOOD),brick(0xbb542d,STONE),wood(0x693b23,WOOD);
    B(0,.14f,0,5.48f,.28f,3.99f,M(0xb08159,STONE));B(0,.228f,.05f,5.55f,.139f,4.02f,M(0xefce98,WALL));
    B(0,1.42f,-.5f,5.23f,2.34f,2.92f,plaster);B(0,.39f,-.49f,5.26f,.27f,2.94f,brick);
    for(int j=0;j<3;j++) B(.29f,.05f+j*.078f,2.39f-.203f*j,1.45f,.107f,.243f,M(0xbe9775,STONE));
    B(.25f,1.265f,.99f,1.06f,1.95f,.16f,wood);B(.25f,1.25f,1.08f,.883f,1.85f,.084f,M(0x112831,WALL));
    for(int j:{-1,1}){
      float x=1.71f*j;
      B(x,1.46f,1.021f,.978f,1.141f,.111f,color);B(x,1.45,1.087,.81f,.92f,.04f,M(0x24302d));
      for(int n=-2;n<=2;n++)B(x+n*.153f,1.46f,1.123f,.028f,.967f,.04f,wood);
      B(x,1.413f,1.131f,.847f,.055f,.05f,wood);B(x,.881f,1.129f,1.15f,.084f,.317f,M(0xedb471));
      for(int k:{-1,1})B(x+k*.637f,1.467f,1.103f,.29f,1.09f,.12f,color);
      B(.25f+j*.31f,1.27f,1.13f,.258f,1.844f,.071f,color);
    }
    for(int j:{-2,-1,1,2}){
      float x=j*1.24f;
      B(x,1.424f,1.87f,.13f,2.28f,.13f,wood);B(x,.53f,1.87f,.204f,.502f,.21f,brick);
      B(x,2.33f,1.87f,.24f,.22f,.21f,plaster);
    }
    B(0,2.46f,1.91f,5.55f,.156f,.193f,wood);
    for(int j:{-1,1}){
     V a=P(-2.984f,3.43f,-.12f),d=V{0,-.997f,2.34f*j}*b,e=X*5.97f*b;
     face(a,a+e,a+e+d,a+d,M(0x973614,ROOF));
     triangle(P(2.616f*j,2.49f,-1.98f),P(2.616f*j,2.49f,1.0f),P(2.616f*j,3.4f,-.12f),plaster);
     for(int i=0;i<39;i++){
       V aa=a+X*(i*.157f*b);
       M m(mix(rgb(0xcd4f24),rgb(0xf0904a),rnd()),ROOF);
       pipe(aa,aa+d,.071f*b,.082f*b,m,7);
     }
     for(int i=1;i<=7;i++){
       V aa=a+d*(i*.136f)+Y*.063f*b;
       rod(aa,aa+e,.020f*b,M(0xc55129,ROOF),5);
     }
    }
    rod(P(-3.04,3.445,-.115),P(3.04,3.445,-.115),.118*b,brick,11);
    for(int k=0;k<3;k++){
     V a=P(-2.1+k*.384f,.52,1.584f);
     M m(k==2?0xf19a49:0xb75123,STONE);
     ell(a,V{.186,.214,.186}*b,m);
     rod(a+Y*.148f*b,a+Y*.23f*b,.089*b,m);rod(a+Y*.211f*b,a+Y*.24f*b,.116*b,m);
    }
  };
  home({-.74f,.203f,-10.3f},1);home({-9.34f,.17f,-13.f},.803f);
  for(int j=0;j<185;j++){
    float x=rnd(-11.5f,11.5f);plant({x,.208f,rnd(-8.1f,-7.71f)},abs(x+.52f)<3.04f?.119f:rnd(.15f,.72f),11);
  }
  for(int j=0;j<2;j++){
    float sign=2*j-1;
    for(int k=0;k<6;k++){
      float x=sign*(3.69f+k*.83f);
      rod({x,.19f,-7.96f},{x+.025f,.979f,-7.96f},.041f,M(0x8a582d,WOOD),7);
    }
    for(int k=0;k<2;k++)rod({3.69f*sign,.51f+k*.298f,-7.98f},{7.96f*sign,.558f+k*.29f,-7.98f},.032f,M(0xc49a60,WOOD),6);
  }
  for(int j=0;j<4;j++){
   V p={3.46f+j*.45f,.18f,-8.25f+j*.249f};
   for(int k=0;k<10;k++){
    V f=dir(k*2.4f+j),e=f.cross(Y);
    float h=rnd(1.1f,2.31f);
    V a=p+Y*h*.64f,b=a+Y*h*.55f+f*.45f,c=p+f*rnd(.58f,1.46f)+Y*h*.8f;
    pipe(p,a,.069f,.025f,M(0x73962a,FOLIAGE),5);
    for(int h=0;h<10;h++){
     float u=h*.1f;
     V r=bez(a,b,c,u),v=bez(a,b,c,u+.1f);
     for(int side:{-1,1}){
      V off=e*(.186f*side)-Y*.049f+f*.035f;
      face(r,r+off*sinf(u*PI),v+off*sinf((u+.1f)*PI),v,M(side==1?0x6b9c2b:0x3d8426,FOLIAGE)*rnd(.85f,1.08f));
     }
    }
   }
  }
  for(int i=0;i<240;i++)plant({rnd(-10,10),.185f,rnd(-6.64,-6.11)},rnd(.07f,.21f),7);
}
