#include "farmer.hpp"
#include "carp.hpp"
void Scene::cast(){people(*this);shoal(*this);}
bool macro(float q){return (q>=3&&q<6)||(q>=21&&q<22)||(q>=24&&q<25);}
float dropping(float q){
 if(q<6)return ramp(4.19f,4.936f,q);
 if(q>24)return ramp(24.064f,24.40f,q);
 return 0;
}
float bite(float q){return q<6?ramp(5.25f,5.54f,q):ramp(24.45f,24.703f,q);}
V insectAt(float q,float t){
 float k=dropping(q);
 float a=q<6?ramp(3.f,4.23f,q):0;
 return {-.712f+.033f*a+.12f*k,.857f+.005f*sinf(t*4.144f)-k*k*.578f,-.141f+.083f*ramp(0,.19f,k)};
}
void Scene::detail(){
 float t=time;
 // Wet clods fly out of the refuge as the earth is cut away.
 if(q>=13&&q<14){
   for(int i=0;i<69;i++){
     Rng rnd{unsigned(i*29+21)};
     float v=fr(q*2.84f+rnd());
     V p{rnd(1.34f,2.76f),-.04f,rnd(-5.5f,-.1f)};
     p=mix(p,{rnd(3.41f,4.18f),.48f,p.z},v)+Y*(v*(1-v)*4.2f);
     ball(p,rnd(.012,.061)*ramp(13.08f,13.42f,q)*(1-ramp(13.7f,14,q)),M(0xaa6534,STONE),5);
   }
 }
 if(q>15&&q<16.f){
    // A temporary fill chute above the rear of the trench.
    V a={3.5f,.84f,-3.21f},b={2.61f,.786f,-3.21f};
    pipe(a+X*.3f,b,.092f,.092f,M(0xb8cbce,METAL),16,false);
    ring(b,Y*.093f,Z*.093f,.016f,M(0x627883,METAL),16);
    float on=ramp(15,15.17f,q)*(1-ramp(15.96f,16.15f,q));
    for(int h=-3;h<=3;h++){
      V prev=b+Z*.019f*h;
      for(int j=1;j<=14;j++){
        float u=j/14.f;
        V p=V{b.x-.355f*u,b.y-(b.y-water)*sq(u),b.z+.019f*h+.011f*sinf(21*t+j+h)};
        pipe(prev,p,.032f*on,.032f*on,M(h%2==0?0x61d3e1:0xabe6ef,STREAM),6,false);prev=p;
      }
    }
    for(int j=0;j<46;j++){
      float u=fr(t*2.4f+hashf(j)*1.223f);
      V pt{2.258f,water,-3.21f};
      pt=pt+dir(14*j)*(.26f*u)+Y*(u*(1-u)*.49f);
      ball(pt,on*hashf(245+j)*.032f,M(0xdffcff,STREAM),6);
    }
    for(int j=0;j<3;j++)rings.push_back({2.27f,-3.21f,fr(t*.901f+j*.3333f)*.7f,on});
 }
 if(q>=19.34f&&q<19.986f){
  for(int j=0;j<39;j++){
     float u=fr(t*1.9f+hashf(j)*1.382f);
     V pt{2.451f,water,-1.701f};
     pt=pt+dir(14*j)*(.268f*u)+Y*(u*(1-u)*.735f);
     ball(pt,hashf(245+j)*.025f,M(0xdffcff,STREAM),6);
  }
 }
 if(heat>.04f){
   for(int i=-1;i<2;i++){
     float px=-.54f+i*.467f,h=.56f+.079f*sinf(t*5+i*1.17f);
     V end={px,.396f+.036f*sin(t*4+i),-.049f};
     V offset={-.287f,h,0};
     pipe(end+offset*heat,end+offset*.15f,.014f*heat,.014f*heat,M(0xffc52d,GLOW),7,false);
     pipe(end+offset*.21f,end,.052f*heat,0,M(0xffab19,GLOW),12);
   }
 }
 if(q>=16.05f&&q<17.38f){
    float k=ramp(16.05f,16.39f,q)*(1-ramp(17.09f,17.38f,q));
    for(int j=0;j<29;j++){
     V p{-.24f+(j-13)*.217f,water+.02f,.018f};
     rod(p,p+X*.142f,max(.00001f,.018f*k),M(0xffffdd,GLOW),6);
    }
 }
 if(q>=27.6f&&q<28.39f){
   float xx=fr(t*.813f)*.415f;
   for(int i=0;i<4;i++){
     V p={3.167f+xx+i*.415f,.342f,-.64f};
     for(int j:{-1,1})rod(p,p-X*.076f+Y*(j*.057f),.014f,M(0xfffde6,GLOW),5);
   }
 }
 if(q>35.035f&&q<35.86f){
   float g=ramp(35.035f,35.21f,q)*(1-ramp(35.65f,35.86f,q));
   for(int j=0;j<3;j++){
     V p{-.59f+fr(t*.588f)*.54f+j*.59f,-.253f,.04f};
     for(int z:{-1,1})rod(p,p-X*.17f+Y*.128f*z,.034f*g,M(0xffeca9,GLOW),6);
   }
 }
 if(!macro(q))return;
 float fall=dropping(q);
 float strike=q<6?ramp(3.947f,4.275f,q):q>=24?ramp(24,24.13f,q):0;
 float shake=sin(strike*PI);
 V a{-.982f,.034f,-.24f},b{-.96f,1.08f,-.13f},c{-.512f,.764f,-.131f};
 auto leaf=[&](float u){
   V p=bez(a,b,c,u);
   p.y+=.005f*sinf(t*4.144f)*u-.075f*shake*u;
   return p;
 };
 for(int side:{-1,1}){
   for(int j=0;j<29;j++){
     float u=j/29.f,v=(j+1)/29.f;
     auto edge=[&](float t){return leaf(t)+(Z*side-Y*.194f)*(.066f*ramp(0,.45f,t)*ramp(1.005f,.71f,t));};
     face(leaf(u),edge(u),edge(v),leaf(v),M(side==1?0x74be23:0xa5dc32,FOLIAGE));
     rod(leaf(u),leaf(v),.0017f,M(0xc4eb56,FOLIAGE),5);
     for(int k=1;k<=3;k++)pipe(mix(leaf(u),edge(u),k*.24f)+Y*.0009f,mix(leaf(v),edge(v),k*.24f)+Y*.0009f,.00049f,.00049f,M(0x8cc231,LEAF),4,false);
   }
 }
 if(strike<.673f&&((q>3.927f&&q<5.01f)||(q>=24&&q<24.33f))){
   float v=strike;
   for(int i=0;i<90;i++){
     auto rope=[&](float k){
       return V{-.72f+k*.009f,.83f+k*.00037f-.085f*v,-.63f+.748f*v-.0014f*k};
     };
     V aa=rope(i-45),bb=rope(i-44);
     pipe(aa,bb,.018f,.018f,M(0xe6982a,CLOTH),9,false);
     for(int k=0;k<3;k++){
       auto twist=[&](int j){return (Y*sinf(j*.97f+TAU*k/3)+Z*cosf(j*.97f+TAU*k/3))*.012f;};
       pipe(aa+twist(i),bb+twist(i+1),.0074f,.0074f,M(k==0?0xffce61:0xd8881c,CLOTH),6,false);
     }
   }
 }
 auto bug=[&](V p,float big,float angle){
    V d{cosf(angle),sinf(angle),0},e{-sinf(angle),cosf(angle),0};
    auto P=[&](float a,float b,float c=0){return p+(d*a+e*b+Z*c)*big;};
    auto E=[&](V p,float a,float b,float c,M m){oval(p,d*a*big,e*b*big,Z*c*big,m,14,7);};
    M black(0x352013),leg(0x724422,SKIN);
    E(p,.029f,.014f,.012f,M(0xc46a13,SKIN));
    E(P(.023f,.001f),.013f,.014f,.015f,M(0xda861d,SKIN));
    for(int h:{-1,1}){
      E(P(.028f,.005f,.011f*h),.0068,.0067,.0067,black);
      E(P(.03f,.0075f,h*.0172f),.0018,.0018,.0018,M(0xffffff,GLOW));
      V m=P(.041f,.025f+.004f*sin(t*4.7f+h),.012*h);
      rod(P(.029f,.008f,.008*h),m,.0009*big,leg,5);
      rod(m,P(.058f,.027f+.006f*sin(t*4.7f+h),.023*h),.00076*big,leg,5);
      for(int j=-1;j<=1;j++){
        V knee=P(.02f*j,.001f+.005f*(j==-1),h*.023f);
        rod(P(.013*j,-.004f,.005*h),knee,.0021f*big,leg,6);
        rod(knee,P(.029f*j+.0025f*sin(t*14.7f+j+h),-.019f,.026f*h),.00134f*big,black,6);
      }
      E(P(-.01,.009f,.005f*h),.028,.008,.008,M(h==1?0xe2a341:0xc67b2b,SKIN));
      rod(P(.012f,.014f,.011f*h),P(-.036f,.0082f,.0103f*h),.00092f*big,leg,5);
    }
 };
 float attack=bite(q),exit=q<6?ramp(5.55f,5.993f,q):ramp(24.72f,24.995f,q);
 V pos=insectAt(q,t);
 if(attack<.989f)bug(pos-Y*.051f*shake,1-ramp(.74f,1,attack),fall*TAU*1.45f);
 if(q>=24)for(int i=0;i<3;i++){
   float k=ramp(24.04f+i*.031f,24.48f+i*.05f,q);
   bug({-.78f+i*.249f,.65f-k*k*.375f,-.497f-i*.243f},.52f,i*1.32f+k*TAU);
 }
 if(fall>.98f){
   float impact=q<6?ramp(4.91f,5.28f,q):ramp(24.39f,24.53f,q);
   rings.push_back({pos.x,pos.z,.025f+.162f*impact,1-impact});
   for(int i=0;i<12;i++){
     V p=pos+dir(7.224f*i)*impact*.115f+Y*(impact*(1-impact)*.22f);
     ball(p,.005f*(1-impact),M(0xddeffe,STREAM),5);
   }
 }
 float L=.365f;
 float pitch=.18f+.55f*attack-.997f*exit;
 V look=X*cosf(pitch)+Y*sinf(pitch);
 V mouth={pos.x-.268f*(1-attack)+.432f*exit,.102f+.174f*attack-.165f*exit,-.078f};
 V center=mouth-look*L*.424f;
 if(q>=21&&q<22)center={-.67f+.41f*(q-21.7f),.138f,-.089f};
 Carp{*this,center,look,L,.72f,.49f,ramp(.28f,.83f,attack)*(1-ramp(.96f,1,attack))}.draw();
 if(attack>.85f&&exit<.81f){
   float k=clamp1(((attack-.85f)+exit)/.96f);
   rings.push_back({pos.x,pos.z,k*.39f,1.3f*(1-k)});
   for(int i=0;i<20;i++){
     V p=pos+dir(7.224f*i)*k*.342f+Y*(k*(1-k)*hashf(i)*.47f);
     ell(p,V{.004f,.009f,.004f}*(1-k),M(0xc6f7ff,STREAM),5,3);
   }
 }
}
