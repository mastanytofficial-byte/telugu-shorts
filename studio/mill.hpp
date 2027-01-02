#pragma once
#include "terrace.hpp"

// A small mill in cutaway. A continuous clock drives rotors, belts, steam and
// the spin basket. Within a cut, u controls only the camera and the reveal.
struct Mill : Set {
 using Set::Set;
 Mat enamel{0x057972,.37f}, brass{0xf4aa37,.62f}, porcelain{0xfff6d7,.25f},
     steel{0x7895a2,.59f}, jetblack{0x103346,.27f}, lemon{0xffe56d,.12f,.34f},
     pale{0xedffff,0,.05f}, vapor{0x5ce8fc,.54f,.18f},glow{0xffb02a,0,0};
 int shot;float u;
 void rim(V p,float h,float r,float s,Mat m){
    V a=p+Y*h;
    tube(a-Y*s,a+Y*s,r,r,m,53,false);
    tube(a-Y*s,a+Y*s,r-s,r-s,m,53,false);
    tube(a+Y*(s-.001f),a+Y*s,r-s,r,m,53,false);
 }
 void plant(){
    box({0,-1.52f,-1},{10,.11f,5},0x547685);
    box({0,1,-5},{16,7,.09f},0x214554);
    for(int j=-6;j<=6;j++){
        float x=j*2.f;
        box({x,2.3f,-4.7f},{.051f,4,.12f},dark);
        for(int h=0;h<3;h++)for(int k=0;k<3;k++)
            box({x+.39f+k*.602f,2.27f+h*.94f,-4.86f},{.281f,.445f,.021f},Mat(0xb1e4e7,0,.49f));
        for(int k=0;k<2;k++)
            box({x,.02f+k*.29f,-3.08f},{.024f,.5f,.023f},brass);
        box({x,-.23f,-3.4f},{.99f,.067f,.42f},jetblack);
        box({x,-1.409f,-1},{.007f,.003f,4.8f},0x365662);
    }
    for(int j=0;j<3;j++){
        float y=.22f+.245f*j;
        rod({-14,y,-3.08f},{14,y,-3.08f},.024f,brass,9);
        box({0,-1.408f,j*2.f-3.f},{11,.004f,.007f},0x365662);
        float h=1.07f+j*.37f;
        rod({-12,h,-4.3f},{12,h,-4.3f},.12f,j==0?0x50727d:0x36606c,12);
        for(int k=-3;k<=3;k++)rod({k*2.f-.04f,h,-4.3f},{k*2.f+.04f,h,-4.3f},.15f,steel,12);
    }
 }
 void feet(float x,float y,float z,float length){
    V a{x,y,z},b{x,y-length,z};
    box(mix(a,b,.5f),{.096f,length*.5f,.103f},jetblack);
    box(b,{.176f,.063f,.18f},enamel);
    box(a,{.168f,.094f,.17f},brass);
 }
 void site(float y){
    plant();
    ell({0,-1.397f,0},{2.39f,.009f,1.09f},0x314f5c);
    for(float x:{-.94f,.94f})for(float z:{-.47f,.47f})feet(x,y,z,1.345f+y);
    box({0,y+.045f,0},{1.68f,.086f,.76f},enamel);
    box({0,y+.134f,0},{1.69f,.032f,.767f},brass);
 }
 void host(V foot,float s,bool flies=false,bool cheer=false){
    if(flies)foot.y+=.046f*sinf(4*t);
    else{
        ring(foot,-.035f,s*.54f,.045f,brass);
        rod(foot-Y*.1f,{foot.x,-1.4f,foot.z},.062f,jetblack,14);
    }
    chitti(foot,s,flies?1.f:0.f,foot.x>0?-.68f:.67f,-.32f,.023f*sinf(t*9)+talk*.032f,cheer);
 }
 void pipe(V a,V b,float r,Mat m,bool on=true,Mat c=0xe0ffff){
    V dif=b-a,axis=dif.norm();
    rod(a,b,r,m,24);ball(a,r,m,18);ball(b,r,m,18);
    float length=dif.len();
    if(length<r*3)return;
    for(float f:{.12f,.88f}){
        V p=mix(a,b,f);
        rod(p-axis*r*.2f,p+axis*r*.2f,r*1.19f,jetblack,20);
        rod(p,p+axis*r*.11f,r*1.22f,steel,20);
    }
    if(!on)return;
    int n=max(1,int(length/(5*r)));
    V offset=axis.cross(Z.cross(axis)).norm()*(r*1.09f);
    for(int j=0;j<n;j++){
       float v=(j+frac(t*.97f))/n;
       V p=mix(a,b,.15f+.70f*v)+offset;
       arrow(p-axis*r*.86f,p+axis*r*.86f,r*.195f,c);
    }
 }
 // Fluted cane with raised nodes and fresh, pale cut ends.
 void cane(V a,V b,float r,int seed){
    Mat skin[4]={0x97ae3b,0xc2ce4a,0x799b37,0xcc9857};
    V dir=(b-a).norm();int count=max(1,int((b-a).len()/(r*4.8f)));
    rod(a,b,r,skin[seed%4],12);
    for(int j=0;j<count;j++){
        V q=mix(a,b,(j+.25f)/count);
        rod(q-dir*(r*.16f),q,r*1.076f,0x637738,12);
        rod(q,q+dir*r*.19f,r*1.09f,0xffdf8c,12);
    }
    for(V x:{a-dir*.005f,b+dir*.005f})rod(x-dir*.003f,x+dir*.003f,r*.795f,0xffedb8,12);
 }
 void straw(V p,float r,int k){
    V a=V{hash1(k+5)-.47f,(hash1(k)-.49f)*.46f,hash1(k+13)-.5f}.norm()*r;
    tube(p-a,p+a,r*.097f,r*.16f,k%4==0?0xc5843d:k%3==0?0xffe8a7:0xeabe66,5);
 }
 void heap(V p,float size,int n){
    ell(p,{.92f*size,.43f*size,.59f*size},0xdca652,18);
    for(int j=0;j<n;j++){
        float h=hash1(j),x=sqrtf(1-h*h);
        V v{.94f*cosf(j*2.4f)*x,h*.43f,.61f*sinf(j*2.4f)*x};
        straw(p+v*size,(.09f+.074f*hash1(j+67))*size,j);
    }
 }
 void sweet(V p,float r,float yaw){
    V a{cosf(yaw)*r,0,sinf(yaw)*r},b{a.z,0,-a.x},c{0,r*.89f,0};
    for(float k:{1.f,-1.f}){
        V x=p+a*k;face(x+b+c,x-b+c,x-b-c,x+b-c,0xf9eee1);
        x=p+b*k;face(x+a+c,x-a+c,x-a-c,x+a-c,0xfffefb);
        x=p+c*k;face(x+a+b,x-a+b,x-a-b,x+a-b,Mat(0xffffff,.17f,.13f));
    }
 }
 void bulb(V p,float size,float v){
    auto q=[&](float y){return p+Y*(y*size);};
    rod(q(.24f),q(9),.025f*size,coal,10);
    rod(q(.365f),q(.66f),.178f*size,jetblack);
    for(int i=0;i<4;i++)ring(p,(.315f+i*.054f)*size,.183f*size,.017f*size,i==3?gold:silver,32);
    Mat glass(mix(rgb(0xabbfbe),rgb(0xfff4a2),v),.34f,1-.92f*v);
    tube(q(.32f),q(.06f),.14f*size,.295f*size,glass);
    ball(q(-.058f),.318f*size,glass,44);
    if(v>.3f)for(int j=0;j<12;j++){
        float a=j*TAU/12+t*.18f; if(sinf(a)>.76f)continue;
        V d{cosf(a)*size,sinf(a)*size,0.f};
        rod(q(-.06f)+d*.39f,q(-.06f)+d*(.51f+.034f*sinf(t*5+j)),size*.016f*v,yellow,9);
    }
    ell(q(.004f)+V{-.11f,.078f,.251f}*size,V{.052f,.089f,.022f}*size,pale,16);
 }
 void tea(){
    float zoom=shot==34?curve(u):1-curve(u);
    start({{-.02f,-.12f,0},3.38f+.45f*zoom,.081f*sinf(t*.63f),.147f+.046f*zoom,2.12f},t);
    background(-1.34f);
    for(int k=-3;k<=3;k++){
       box({k*.77f,-.76f,.11f},{.381f,.11f,1.35f},k%2?0xaf603b:0xc87946);
    }
    box({0,-.885f,.22f},{2.67f,.06f,1.15f},0x633529);
    for(int j=0;j<5;j++)cane({-2,-.51f+.085f*(j%2),-.42f-j*.165f},{1.75f,-.51f+.085f*(j%2),-.45f-j*.14f},.079f,j);
    V cup{-.543f,-.633f,.341f};
    ell(cup,{.77f,.019f,.703f},0x733524);
    ring(cup,.062f,.708f,.038f,enamel);
    ring(cup,.10f,.633f,.012f,lemon);
    tube(cup+Y*.10f,cup+Y*.842f,.293f,.482f,porcelain,60);
    ring(cup,.246f,.344f,.018f,enamel);
    ring(cup,.773f,.474f,.032f,enamel);
    ring(cup,.842f,.494f,.022f,porcelain);
    ring(cup,.869f,.44f,.009f,0xcd7b32);
    ring(cup,.881f,.384f,.004f,0x96451e);
    for(int k=0;k<28;k++){
        float a=k*2.4f;
        ball(cup+V{.41f*sinf(a),.884f,.41f*cosf(a)},.011f+.022f*hash1(k),0xffd8a3,8);
    }
    V old=cup;
    for(int j=0;j<=20;j++){
        float a=j*PI/20;
        V p=cup+V{-.365f-.28f*sinf(a),.49f+.215f*cosf(a),0};
        if(j)rod(old,p,.06f,porcelain,12);
        old=p;
    }
    float s=shot==33?curve(u):0;
    V ladle=cup+V{.025f,.887f+.42f*s,0};
    rod(ladle,ladle+V{-.296f+.03f*sinf(5*t),.598f,.08f},.028f,silver);
    ell(ladle,{.169f,.032f,.132f},silver);
    if(shot==33)for(int j=0;j<16;j++)sweet(ladle+V{.108f*cosf(2.4f*j),.056f+.042f*hash1(j),.07f*sinf(2.4f*j)},.033f,j);
    for(int k=0;k<26;k++){
        float a=frac(k*.37f+t*.69f);
        float x=.20f+.064f*sinf(a*9+k*.12f+t*3);
        ball(cup+V{x,.92f+.51f*a,-.11f},.022f*(1-a)+.006f,pale,8);
    }
    bulb({-.926f,1.453f,-.395f},1.13f,shot==0?curve((u-.34f)*5):1);
    chitti({.72f,-.624f,.36f},.876f,0,-.65f,.23f,.03f*sinf(6*t),shot==34&&u>.5f);
    for(int k=0;k<5;k++)sweet({.068f+.14f*k,-.565f,.941f-.085f*(k%2)},.077f,k*.6f);
 }
 void factory(){
    start({{0,.10f,0},mix(6.7f,4.68f,curve(u)),-.27f+.33f*u,.234f,2.40f},t);
    garden();
    box({.07f,.13f,-.58f},{2.30f,1.29f,1.01f},0xf4d7a9);
    for(int j=-2;j<3;j++){
       V p{.93f*j,1.44f,-.53f};
       face(p+V{-.47f,0,1},p+V{-.10f,.49f,1},p+V{-.10f,.49f,-1.06f},p+V{-.47f,0,-1.06f},enamel);
       face(p+V{-.10f,.49f,1},p+V{.47f,0,1},p+V{.47f,0,-1.06f},p+V{-.10f,.49f,-1.06f},0x0a5358);
       face(p+V{-.47f,0,.98f},p+V{-.1f,.49f,.98f},p+V{.47f,0,.98f},p+V{0,0,.98f},cream);
       box(p+V{0,-.38f,.985f},{.35f,.225f,.038f},jetblack);
       for(int h=-1;h<=1;h++)box(p+V{h*.21f,-.38f,1.03f},{.015f,.23f,.02f},porcelain);
       box(p+V{.456f,-1.3f,1.f},{.042f,1.28f,.077f},0xd69962);
       box(p+V{0,-1.78f,1.f},{.375f,.727f,.04f},j==0?ink:enamel);
       for(int j1=0;j1<7&&j!=0;j1++)box(p+V{0,-1.27f-j1*.19f,1.051f},{.36f,.013f,.017f},0x1c5257);
    }
    box({.02f,.54f,.51f},{2.435f,.09f,.26f},0xc5582f);
    for(int k=0;k<2;k++){
       V c{-1.65f+2.78f*k,0,-1.8f};
       for(int j=0;j<8;j++)tube(c+Y*(.17f+.431f*j),c+Y*(.604f+.431f*j),.231f-j*.013f,.218f-j*.013f,j%2?cream:0xc65536,22);
       ring(c,3.65f,.17f,.044f,ink);
       for(int j=0;j<8;j++){
          float s=frac(j*.125f+t*.32f);
          ball(c+V{.7f*s*s,3.7f+1.35f*s,0},.09f+.17f*s,Mat(0xfff8ea,0,.23f),10);
       }
    }
    V cart{-2.71f+u*3.57f,-.71f,1.57f};
    for(float x:{-.62f,.62f}){
       rod(cart+V{x,0,.44f},cart+V{x,0,-.44f},.38f,coal);
       rod(cart+V{x,0,.45f},cart+V{x,0,.47f},.22f,brass);
       for(int k=0;k<5;k++){
         float a=k*1.25664f-u*9.39f;
         ball(cart+V{x+.132f*cosf(a),.132f*sinf(a),.47f},.035f,ink,8);
       }
    }
    box(cart+Y*.325f,{1.19f,.078f,.462f},red);
    for(int i=0;i<22;i++){
        V c=cart+V{0,.487f+i/6*.147f,.366f-(i%6)*.146f};
        cane(c-X*(1.2f+hash1(i)*.21f),c+X*(1.07f+hash1(i+5)*.21f),.074f,i);
    }
    for(float x:{-.81f,.81f})box(cart+V{x,.643f,.441f},{.042f,.42f,.033f},0x923f23);
    host({1.06f+.21f*cosf(t),1.10f,.91f},.56f,true);
 }
 void garden(){
    box({0,-1.235f,-4},{24,.125f,12},0x94af4c);
    box({0,-1.125f,1.31f},{15,.02f,.872f},0xe0ac67);
    for(int i=0;i<8;i++){
       float x=(i%2?1:-1)*(2.83f+hash1(i+10)*5.2f);
       palm({x,-1.14f,-.91f-i*.91f},3.7f+hash1(i)*2.46f);
    }
    for(int i=-4;i<=4;i++) ell({i*4.f+1,-1.34f,-14.f},{4.3f,2.55f+hash1(i)*1.68f,3},0x83b89c,16);
    for(int i=-3;i<=3;i++)for(int j=-1;j<=1;j++)
       ell({i*5.f+j*1.f+.15f*t-int(t*.15f/5)*5,6.7f+hash1(i+7)*3.2f,-12},
           {1.32f,.98f-abs(j)*.293f,1.65f},Mat(0xfffcf2,0,.16f),12);
 }
 void driving(V p,float r,float a,float depth){
    rod(p-Z*depth,p+Z*depth,r,steel);
    V center=p+Z*depth;
    for(int k=0;k<18;k++){
        float f=k*TAU/18+a;
        V d=V{cosf(f),sinf(f),0};
        rod(center+d*r-Z*(depth*2),center+d*r,.041f*r/.4f,jetblack,7);
    }
    rod(center,center+Z*.046f,.978f*r,enamel,40);
    rod(center+Z*.046f,center+Z*.061f,.773f*r,jetblack,40);
    for(int j=0;j<6;j++){
        float f=j*TAU/6+a;
        V x=center+Z*.071f,y=x+V{cosf(f),sinf(f),0}*(.694f*r);
        rod(x,y,r*.097f,brass,10);
        ball(y,r*.089f,cream,8);
    }
    rod(center+Z*.06f,center+Z*.153f,.316f*r,steel,8);
    rod(center+Z*.153f,center+Z*.163f,.178f*r,brass,6);
 }
 void press(){
    bool back=shot==20;
    float x=shot==2?-.54f+.34f*u:shot==4?.72f+.28f*u:back?-.40f:.0f;
    start({{x,shot==3?.119f:.236f,0},shot==4?3.75f:back?2.89f:shot==2?3.72f:4.5f,
           -.14f+.19f*sinf(t*.65f),.213f+.051f*curve(u),2.31f},t);
    site(-1.32f);
    for(int k=0;k<2;k++){
        float d=k?1:-1;
        V p{-.39f,.729f+d*.50f,0};
        driving(p,.411f,d*t*2.f,.413f);
        feet(-.39f,p.y,-.626f,.926f+p.y);
    }
    box({-1.84f,.582f,0},{1.055f,.052f,.51f},steel);
    for(int j=0;j<3;j++)for(int k=0;k<3;k++){
        float end=-.421f-1.546f*(frac(-t*.57f)+j);
        V a{end,.722f,(k-1)*.19f};
        cane(a-X*1.53f,a,.082f,k+j);
        if(j==0&&end<-.452f)cane(a+X*.008f,{-.414f,a.y,a.z},.082f,k+j);
    }
    box({1.51f,.613f,0},{1.41f,.11f,.41f},jetblack);
    for(int j=0;j<8;j++){
        driving({.207f+j*.381f,.619f,0},.084f,-t*8,.411f);
        box({.149f+.381f*(j+frac(t*1.63f)),.746f,0},{.028f,.024f,.416f},steel);
    }
    for(int i=0;i<157;i++){
        float f=frac(t*.211f+hash1(i*2));
        straw({-.28f+3.16f*f,.808f+.14f*hash1(i+12),.35f-.71f*hash1(i*7)},.087f+.082f*hash1(i+28),i);
    }
    V q{-.403f,-1.153f,.11f};
    ring(q,.066f,.62f,.08f,enamel);
    tube(q+Y*.11f,q+Y*.428f,.56f,.718f,brass,36);
    ring(q,.43f,.747f,.036f,enamel);
    ring(q,.479f,.67f,.015f,Mat(0xe1b525,.21f));
    for(int j=-1;j<=1;j++){
        V a{-.40f+j*.124f,-.044f,.283f};
        rod(a,a-Y*.635f,.055f,Mat(0xf2be23,.37f));
        for(int k=0;k<9;k++){
            float f=frac(k*.111f+2.21f*t);
            ball(a+V{.087f*sinf(j*2+k)*f,-.622f+.237f*f-.29f*f*f,f*.12f},.021f,lemon,8);
        }
    }
    pipe(q+V{-.45f,.18f,0},q+V{-4,.18f,0},.098f,brass,true,lemon);
    activity=.71f;
    if(shot==3||back){
        arrow({.513f,-.156f,.694f},{.122f,-.431f,.694f},.027f,yellow);
        if(!back)arrow({.731f,1.30f,.285f},{1.457f,1.30f,.285f},.034f,yellow);
    }
    if(shot==4)host({1.052f+.33f*u,1.15f,.448f},.682f,true);
 }
 void scale(){
    float v=curve(u), tilt=.185f+.084f*v;
    bool demo=shot==8;
    start({{0,-.04f,0},shot==6?3.276f:3.964f,.131f*sinf(t*.67f),tilt,2.5f},t);
    site(-1.04f);
    box({-.255f,-.63f,0},{1.16f,.217f,.81f},0xce4826);
    box({-.255f,-.411f,0},{1.235f,.057f,.90f},steel);
    for(int k=-1;k<2;k++)ball({-.33f+.17f*k,-.62f,.81f},.052f,k==0?yellow:pale,12);
    if(shot==5){
        for(int i=0;i<39;i++){
            V p{-.255f,-.225f+(i/8)*.208f,.669f-(i%8)*.19f};
            cane(p-X*(.94f+.23f*hash1(i+17)),p+X*(.97f+.18f*hash1(61+i)),.105f,i);
        }
    }else if(demo){
        heap({-.89f,-.288f,0},.752f,186);
        V p{.421f,-.326f,0};
        ring(p,.036f,.504f,.042f,jetblack);
        tube(p,p+Y*1.05f,.477f,.477f,steel,28,false,PI,PI);
        rim(p,1.047f,.501f,.044f,steel);
        float h=.828f*curve(.18f+1.43f*u);
        water(p+Y*h,.46f,.449f,p.y+.052f,.0f,.28f);
        for(int k=0;k<5;k++)box(p+V{.339f,.191f*k+.126f,.301f},{.09f,.014f,.029f},pale);
        activity=.42f;
    }else heap({-.27f,-.237f,0},1.265f,292);
    if(shot==7||shot==9)host({.995f,.38f,.023f},.724f,false);
    if(shot==6)arrow({-.345f,.98f+.074f*sinf(5*t),.22f},{-.345f,.528f,.22f},.039f,yellow);
 }
 // Cutaway furnace. The gas space and water/steam circuit are separate.
 void boiler(){
    float z=curve(u);
    Camera camera{{-.11f,.186f,0},3.863f,-.22f+.16f*z,.085f,2.26f};
    if(shot==11)camera={{0,.06f+.26f*z,.05f},3.02f,-.06f+.14f*z,.11f,2.12f};
    if(shot==12)camera={{.233f+.57f*z,1.221f+.24f*z,0},2.913f-.267f*z,.13f-.30f*z,.11f,2.4f};
    start(camera,t); site(-1.22f);
    box({0,.001f,-.53f},{1.113f,1.087f,.091f},0x803327);
    for(int i=0;i<8;i++)for(int j=0;j<5;j++)
      box({-.84f+.42f*j,-.901f+i*.244f,-.42f},{.202f,.115f,.042f},i%2?0xa54624:0xb75229);
    for(float s:{-1.f,1.f}){
        box({s*1.086f,.095f,0},{.117f,1.136f,.52f},enamel);
        box({s*1.091f,.095f,.548f},{.067f,1.137f,.04f},brass);
        for(int k=0;k<7;k++)ball({s*1.09f,-.886f+k*.326f,.581f},.032f,steel,10);
    }
    for(int k=-6;k<=6;k++){
        float x=k*.145f;
        rod({x,-.88f,-.32f},{x,-.88f,.476f},.062f,coal,12);
        straw({x,-.788f,.213f},.169f,k+9);
        float v=(.538f+.167f*sinf(7*t+k*3)+.142f*sinf(9.1f*t+k*.9f))*(1.22f-fabsf(x)*.37f);
        V a{x,-.774f,.075f+.067f*sinf(k*5.f)},b=a+Y*v;
        tube(a,b+V{.145f*sinf(t*5+k),.12f,0},.183f,.006f,Mat(0xff5e13,.16f,.1f),12);
        tube(a+Z*.131f,b+V{.065f*cosf(t*5+k),-.025f,.131f},.131f,.008f,glow,12);
        tube(a+Z*.248f,a+V{.024f,v*.59f,.265f},.082f,.001f,lemon,10);
    }
    for(int k=0;k<36;k++){
        float f=frac(t*(.62f+.34f*hash1(k))+hash1(k+23));
        V a{1.64f*(hash1(k+27)-.51f)+.083f*sinf(6*f+k),-.564f+1.389f*f,.04f+.298f*hash1(k)};
        ell(a,{.018f*(1-f),.028f,.012f},yellow,7);
    }
    for(int j=0;j<5;j++){
       float x=(j-2)*.361f;
       V a{x,.213f,.22f};
       rod(a,a+Y*1.19f,.127f,steel,22);
       rod(a+Z*.052f,a+Y*1.19f+Z*.052f,.105f,Mat(0x12addc,.26f,.68f),18);
       for(int k=0;k<9;k++){
           float f=frac(.67f*t+k*.111f+.14f*j);
           V p=a+V{.04f*cosf(f*14+j),.073f+1.012f*f,.157f};
           ball(p,.012f+.029f*f,k%3?pale:vapor,9);
       }
    }
    pipe({-1.64f,.198f,.223f},{.878f,.198f,.223f},.113f,aqua,true,pale);
    V tank{0,1.295f,.164f};
    rod(tank-X*1.19f,tank+X*1.19f,.244f,steel,42);
    for(float k:{-1.f,1.f}){
        ball(tank+X*(k*1.13f),.243f,enamel);
        rod(tank+X*k*1.016f,tank+X*k*1.075f,.255f,brass);
    }
    V a=tank+Y*.06f,b{0,1.994f,.164f};
    pipe(a,b,.141f,0x50bfda);pipe(b,{3.16f,1.994f,.164f},.141f,0x50bfda);
    for(int j=0;j<20;j++)ball(tank+V{.714f*sinf(j*2.41f),-.14f+.32f*frac(.9f*t+j*.246f),.246f},.044f,pale,10);
    box({-2.002f,-.224f,-.04f},{1.03f,.083f,.389f},jetblack);
    for(int i=0;i<68;i++){
       float f=frac(.53f*t+hash1(i));
       V p{-2.39f+1.935f*f,-.078f+.11f*hash1(3*i)-.653f*curve((f-.59f)*2.52f),.28f-.52f*hash1(i+53)};
       if(p.x< -1.189f||p.x>-.963f)straw(p,.116f,i);
    }
    activity=shot==12?.87f:.59f;
 }
 void turbine(){
    float v=curve(u);
    bool power=shot==15||shot==16;
    Camera c{{.05f,.17f,0},4.17f,-.15f+.31f*v,.182f,2.28f};
    if(shot==13)c={{-.83f,.402f,0},2.711f,-.641f+.225f*v,.156f,2.31f};
    if(shot==14)c={{-.463f+.909f*v,.026f,.08f},3.629f,.09f+.15f*v,.21f,2.4f};
    if(shot==15)c={{.873f,.11f,.04f},2.762f+.27f*v,.202f+.15f*v,.137f,2.25f};
    if(shot==18)c={{-.502f,.273f,0},3.858f,-.066f-.204f*v,.179f,2.4f};
    if(shot==19)c={{-.95f,.81f-.355f*v,.08f},2.915f,.21f+.2f*v,.152f,2.3f};
    start(c,t);site(-1.015f);
    V shaft{0,.075f,0};
    float rot=-t*3.62f;
    rod(shaft-X*1.68f,shaft+X*1.729f,.113f,brass,32);
    for(int j=0;j<4;j++){
        V r{0,.11f*cosf(rot+j*1.571f),.11f*sinf(rot+j*1.571f)};
        rod(shaft-X*.58f+r,shaft+X*1.16f+r,.016f,jetblack,8);
    }
    for(float k:{-1.54f,-.266f,.553f,1.549f}){
        V p=shaft+X*k;
        box(p-Y*.47f,{.091f,.45f,.18f},enamel);
        rod(p-X*.108f,p+X*.108f,.232f,steel,24);
        rod(p-X*.067f,p+X*.067f,.255f,jetblack,24);
    }
    for(int j=0;j<3;j++){
        V h=shaft+X*(-1.274f+.388f*j);
        float radius=.559f+j*.073f;
        rod(h-X*.064f,h+X*.064f,.216f,0x21596e,32);
        for(int k=0;k<15;k++){
            float a=k*TAU/15+rot+j*.088f;
            V r{0,cosf(a),sinf(a)},s{0,-sinf(a),cosf(a)};
            V left=h-X*.132f+s*.083f,right=h+X*.132f-s*.045f;
            V p=left+r*.207f,q=left+r*radius+s*.085f,d=right+r*radius,e=right+r*.207f;
            face(p,q,d,e,k%5==0?brass:Mat(0xcce2eb,.4f));
            rod(q,d,.017f,k%5==0?orange:steel,6);
            rod(p,q,.017f,k%5==0?orange:steel,6);
        }
    }
    V a{-1.546f,1.29f,0},b{-1.546f,.469f,0};
    pipe({-4,1.29f,0},a,.123f,0x3dbbd3);pipe(a,b,.123f,0x3dbbd3);
    tube(b,b+X*.144f,.168f,.079f,steel);
    for(int j=0;j<74;j++){
        float f=frac(hash1(j+37)+.743f*t),a1=TAU*hash1(j*7+13)+f*1.41f;
        V p{-1.446f+1.234f*f,.442f+.176f*cosf(a1)*f,.447f*sinf(a1)*f};
        if(f>.65f)p.y+=.733f*curve((f-.65f)*3.217f);
        ball(p,.016f+hash1(j)*.028f,j%4==0?vapor:pale,8);
    }
    V exit{-.229f,1.19f,.008f};
    pipe(exit-Y*.32f,exit+Y*.546f,.157f,0x3bb7cb);
    pipe(exit+Y*.546f,{3.887f,1.736f,.008f},.157f,0x3bb7cb);
    if(shot==19){
        arrow({-.8f,1.453f,.469f},{-.284f,1.453f,.469f},.027f,yellow);
        arrow({.6f,1.342f,.222f},{1.166f,1.342f,.222f},.027f,yellow);
    }
    V gen{1.031f,.075f,0};
    rod(gen-X*.44f,gen+X*.44f,.437f,enamel,36);
    for(int j=0;j<7;j++){
        V p=gen+X*(j*.116f-.35f);
        rod(p-X*.019f,p+X*.019f,.482f,j==3?brass:Mat(0x149c91,.47f),36);
    }
    for(float k:{-1.f,1.f}){
        V p=gen+X*(k*.436f);
        rod(p-X*.043f,p+X*.043f,.464f,brass,32);
    }
    V cable=gen+Y*.44f;
    box(cable,{.17f,.104f,.157f},jetblack);
    pipe(cable,cable+Y*.491f,.038f,ink,true,yellow);
    pipe(cable+Y*.491f,{2.6f,.999f,0},.038f,ink,true,yellow);
    if(power){
        bulb({1.594f,.929f,.129f},.718f,.98f);
        for(int k=0;k<6;k++){
            V p{1.253f-.068f*k,.85f,.17f};
            ball(p,.026f,lemon,9);
        }
    }
    if(shot==14){
        float x=-.132f+.486f*v;
        arrow({x,.65f,.34f},{x,.244f,.314f},.03f,yellow);
    }
    if(shot==16)host({-.97f,.951f,.764f},.634f,true);
    if(shot==18)host({.887f,.464f,.644f},.658f,false);
    activity=.794f;
 }
 void network(){
    start({{0,.144f,0},4.9f+.83f*u,-.135f+.31f*u,.223f+.01f*u,2.19f},t);
    garden();
    for(int k=0;k<3;k++){
        V p{1.086f-k*1.42f,-1.11f,-.34f-k*1.26f};
        box(p+Y*.651f,{.825f,.661f,.768f},k%2?0xef955e:0xe5c389);
        for(float s:{-1.f,1.f}){
            V a=p+X*s*.974f+Y*1.311f,b=p+Y*1.87f;
            face(a+Z*.93f,a-Z*.93f,b-Z*.93f,b+Z*.93f,s<0?0xe2502e:0xbf4325);
        }
        V g=p+Z*.783f+Y*1.297f;
        face(g-X*.88f,g+Y*.557f,g+X*.88f,g,porcelain);
        box(p+Z*.772f+Y*.433f-X*.32f,{.181f,.441f,.043f},0x683530);
        box(p+Z*.781f+Y*.697f+X*.322f,{.254f,.276f,.044f},jetblack);
        Mat fill(mix(rgb(0x284456),rgb(0xffe18c),curve((u-.26f-k*.16f)*7)),0,.16f);
        for(int i=0;i<2;i++)box(p+Z*.836f+Y*.697f+X*(.201f+.246f*i),{.103f,.242f,.012f},fill);
    }
    V p{-1.21f,-1.101f,.447f};
    for(float k:{-1.f,1.f}){
       rod(p+X*k*.532f,p+Y*3.68f+X*k*.112f,.052f,ink,10);
       for(int j=0;j<7;j++)
          rod(p+Y*(j*.48f)+X*k*(.533f-j*.055f),p+Y*((j+1)*.48f)-X*k*(.478f-j*.055f),.02f,steel,7);
    }
    for(int k=0;k<2;k++){
        V v=p+Y*(3.17f+.453f*k);
        box(v,{.917f,.039f,.061f},jetblack);
        for(float j:{-1.f,1.f}){
            V a=v+X*j*.829f;
            for(int i=0;i<3;i++)ring(a,.064f*i,.058f,.026f,0x3a9b91,12);
            V b=a+Y*.153f;
            for(int i=0;i<22;i++){
                float a=i/22.f,c=(i+1)/22.f;
                auto pos=[&](float f){return b+X*6.35f*f-Y*(2.067f*f*(1-f))-Z*2.7f*f;};
                rod(pos(a),pos(c),.019f,jetblack,7);
                if(j>0&&k==0&&i==0)for(int h=0;h<4;h++){
                   float s=frac(.43f*t+h*.25f);
                   V m=pos(s);
                   arrow(m,m+V{.26f,.19f*(s-.5f),-.089f},.033f,yellow);
                }
            }
        }
    }
    bulb({1.021f,1.045f,.8f},1.01f,curve((u-.23f)*4.1f));
 }
 // A camera-facing half-section through each effect. Steam condenses
 // outside the narrow tubes, with the juice flowing inside.
 void vessel(float x,float z,bool second,bool close){
    V p{x,-.814f,z};
    Mat bright(second?0xff901b:0xffcb33,.19f,.62f);
    Mat darkjuice(second?0xd46918:0xefac28,.23f,.68f);
    float r=.607f;
    for(float k:{-.45f,.45f})feet(x+k,p.y+.08f,z,.282f);
    tube(p,p+Y*2.007f,r,r,0x225169,48,false,PI,PI);
    tube(p+Y*2.01f,p+Y*2.255f,r,.169f,steel,42,false,PI,PI);
    for(float h:{.001f,.324f,1.387f,2.008f})rim(p,h,.674f,.042f,h>1.9f||h<.1f?enamel:brass);
    for(float k:{-1.f,1.f}){
        box(p+V{k*r,1,.022f},{.037f,1.003f,.053f},steel);
        rod(p+V{k*r,2,.028f},p+V{k*.169f,2.255f,.028f},.038f,steel,10);
        for(int j=0;j<7;j++)
           ball(p+V{k*r,.171f+.262f*j,.071f},.026f,ink,8);
    }
    box(p+V{0,.854f,-.302f},{.538f,.496f,.084f},0x148ca8);
    for(int i=-1;i<=1;i++){
        V a=p+X*(i*.356f);
        rod(a+Y*.323f,a+Y*1.389f,.128f,steel,24);
        for(int j=-1;j<=1;j+=2)rod(a+Y*.366f+X*(.119f*j),a+Y*1.35f+X*(.119f*j),.014f,porcelain,7);
        V front=a+Z*.069f;
        rod(front+Y*.361f,front+Y*1.357f,.087f,bright,16);
        for(int j=0;j<8;j++){
            float f=frac(t*.711f+.125f*j+i*.22f);
            V v=front+V{.037f*sinf(f*13+j+3),.409f+f*.866f,.088f};
            ball(v,.019f+.009f*hash1(j),j%2?lemon:porcelain,8);
        }
    }
    ring(p,.169f,.577f,.128f,darkjuice);
    ring(p,1.528f,.569f,.105f,darkjuice);
    ring(p,1.637f,.572f,.018f,bright);
    for(int j=0;j<47;j++){
        float f=frac(.7f*t+hash1(j*8)),a=hash1(j+56)*TAU;
        float ra=(.473f-.373f*f*f)*hash1(j+22);
        V v=p+V{ra*cosf(a),1.66f+.564f*f,ra*sinf(a)};
        ball(v,.018f+.042f*(1-f),f<.23f?lemon:pale,9);
    }
    for(int k=0;k<4;k++){
        float x=(k-1.5f)*.353f;
        for(int j=0;j<9;j++){
            float f=frac(hash1(j+k*23)+t*.44f);
            V a=p+V{x+.024f*sinf(j+6*f),1.289f-.886f*f,.137f};
            ell(a,{.032f,.043f,.033f},j%3?vapor:pale,8);
        }
    }
    if(close){
        for(float off:{-.18f,.18f}){
            V a=p+X*off+Z*.265f;
            arrow(a+Y*1.172f,a+Y*.592f,.023f,vapor);
        }
        arrow(p+V{0,.592f,.252f},p+V{0,1.172f,.252f},.021f,lemon);
    }
    if(second){
        V c=p+V{.593f,1.766f,.24f};
        rod(c-Z*.22f,c+Z*.14f,.255f,jetblack,40);
        rod(c+Z*.14f,c+Z*.151f,.217f,porcelain,40);
        for(int k=0;k<12;k++){
            float a=-.524f+4.192f*k/11;
            V e{cosf(a),sinf(a),0};
            rod(c+Z*.158f+e*.153f,c+Z*.158f+e*.19f,.007f,k<4?red:ink,6);
        }
        float a=.817f+1.958f*(shot<26?0:shot>26?1:curve(u));
        arrow(c+Z*.17f,c+Z*.17f+V{cosf(a),sinf(a),0}*.149f,.013f,red);
        ball(c+Z*.186f,.028f,ink,8);
    }
 }
 void effects(){
    float v=curve(u);
    Camera c{{0,.167f,0},4.09f,.19f-.27f*v,.12f,2.381f};
    if(shot==21)c={{-.965f,.00f,-.035f},2.61f-.45f*v,-.164f+.22f*v,.137f,2.18f};
    if(shot==22)c={{-.231f,.178f,.0f},3.47f,.047f+.06f*v,.181f,2.3f};
    if(shot==23)c={{-.937f,.717f+.34f*v,.052f},2.378f,-.214f+.348f*v,.193f,2.37f};
    if(shot==24)c={{-.97f+1.632f*v,.941f,.018f},2.937f+.666f*v,.172f-.212f*v,.174f,2.36f};
    if(shot==25)c={{.072f,.169f,.014f},4.254f,-.09f+.096f*v,.15f,2.27f};
    if(shot==26)c={{1.062f,.482f+.192f*v,.131f},2.425f,.211f-.183f*v,.107f,2.3f};
    if(shot==27)c={{.991f-.227f*v,.361f,.15f},2.89f+.397f*v,.035f+.166f*v,.146f,2.3f};
    if(shot==28)c={{1.414f+.654f*v,-.234f-.236f*v,.02f},2.61f,-.04f+.03f*v,.13f,2.5f};
    start(c,t);site(-1.312f);
    vessel(-.953f,0,false,shot==21||shot==22);
    vessel(.953f,0,true,false);
    pipe({-4.69f,.301f,0},{-1.583f,.301f,0},.106f,0x45bed5,true,pale);
    pipe({-4.11f,-.666f,0},{-1.563f,-.666f,0},.086f,0xc7921c,true,lemon);
    pipe({-.333f,-.666f,0},{.346f,-.666f,0},.071f,0xef9619,true,lemon);
    pipe({-.953f,1.443f,0},{-.953f,1.916f,0},.09f,0x55cbe8);
    pipe({-.953f,1.916f,0},{0,1.916f,0},.09f,0x55cbe8);
    pipe({0,1.916f,0},{0,.194f,0},.09f,0x55cbe8);
    pipe({0,.194f,0},{.331f,.194f,0},.09f,0x55cbe8);
    pipe({.953f,1.444f,0},{.953f,1.932f,0},.085f,0x55cbe8);
    pipe({.953f,1.932f,0},{4.1f,1.932f,0},.085f,0x55cbe8);
    V p{1.541f,-.651f,0},outlet{2.187f,-.651f,0};
    pipe(p,outlet,.099f,brass,true,lemon);
    rod(outlet,outlet-Y*.159f,.106f,steel);
    tube(outlet-Y*.159f,outlet-Y*.52f,.075f,.048f,Mat(0xec6c0c,.318f),22);
    ring(outlet,-.524f,.38f,.062f,enamel);
    ring(outlet,-.448f,.361f,.018f,0xcc5013);
    for(int i=0;i<12;i++){
       float a=i*2.4f,f=frac(.663f*t+hash1(i));
       ball(outlet+V{.291f*f*sinf(a),-.422f,.291f*f*cosf(a)},.021f,glow,9);
    }
    if(shot==22)host({.455f,.231f,.864f},.542f,true);
    if(shot==25)host({.031f,.048f,1.07f},.566f,true);
    if(shot==24){
        V route[]={{-.953f,1.463f,.195f},{-.953f,1.92f,.195f},{0,1.92f,.195f},{0,.208f,.195f},{.322f,.208f,.195f}};
        for(int i=0;i<5;i++){
            float g=sat(1.3f*u-.037f*i)*3.999f;
            int j=int(g);
            V a=mix(route[j],route[j+1],frac(g));
            ball(a,.078f-.009f*i,lemon,12);
        }
    }
    activity=.54f;
 }
 void crystals(){
    float v=curve(u);
    Camera c{{0,.112f,.12f},shot==29?3.76f-v:3.44f+.221f*v,.189f-.212f*v,.31f,2.211f};
    start(c,t);site(-1.176f);
    V center{-.28f,-.831f,0};
    ring(center,.037f,1.082f,.067f,enamel);
    tube(center,center+Y*1.142f,1.02f,1.02f,steel,48,false,PI,PI);
    rim(center,1.156f,1.062f,.042f,brass);
    for(float d:{-1.f,1.f})box(center+V{d*1.014f,.572f,0},{.049f,.582f,.047f},enamel);
    ring(center,.458f,1.008f,.365f,Mat(0xc36812,.15f,.76f));
    ring(center,.829f,1.006f,.032f,0xe5831b);
    for(int j=0;j<56;j++){
        float f=frac(hash1(j)+t*.465f);
        float x=hash1(j*17+131)*1.813f-.902f;
        V a=center+V{x,.866f+.491f*f,fmaxf(-.26f,.265f*sinf(j*2.44f))};
        ball(a,.047f*(1-f)+.009f,j%4==0?glow:lemon,8);
    }
    if(shot==29){
       V tip{-.28f,1.223f,0};
       pipe({-2.361f,1.223f,0},tip,.112f,steel,false);
       tube(tip,tip-Y*.244f,.158f,.081f,enamel,23);
       for(int i=0;i<48;i++){
           float f=frac(hash1(2*i)+t*1.01f);
           V p=tip+V{.146f*sinf(2.4f*i)*f,-.207f-1.038f*f*f,.193f*cosf(i)*f};
           if(u>.262f+hash1(i)*.16f)sweet(p,.028f+.018f*hash1(i*8),t*2+i);
       }
    }
    for(int j=0;j<70;j++){
        float a=j*2.4f+t*.177f;
        float f=.94f*sqrtf(hash1(j));
        V p=center+V{f*cosf(a),.87f+.087f*sinf(a+t*1.4f),f*sinf(a)};
        float scale=shot==29?.039f*curve((u-.49f)*2):.041f+.065f*v;
        if(scale>.0005f)sweet(p,scale*(.66f+.446f*hash1(j*9)),a);
    }
    if(shot==30){
        V c{-.604f,.427f,.783f};
        sweet(c,.086f+.122f*v,t*.62f);
        for(int j=0;j<12;j++){
            float a=j*TAU/12+t*.35f,f=frac(t*.546f+j*.36f);
            V d{cosf(a),sinf(a),0};
            sweet(c+d*(.172f+.37f*(1-f)),.027f*(1-f),a);
        }
        host({.889f,.055f,.311f},.597f,true);
    }
    activity=.35f;
 }
 void spin(){
    float v=curve(u);
    start({{0,.16f,0},shot==31?3.631f-.487f*v:3.391f+.315f*v,.137f-.227f*v,.51f+.091f*v,2.445f},t);
    site(-1.12f);
    V c{0,-.465f,0};
    float a=t*2.85f;
    ring(c,-.296f,1.366f,.123f,enamel);
    ring(c,-.161f,1.333f,.02f,0xba480f);
    tube(c-Y*.234f,c+Y*1.311f,1.36f,1.36f,steel,52,false,PI,PI);
    for(int k:{-1,1})box(c+V{1.355f*k,.545f,.002f},{.038f,.779f,.051f},enamel);
    for(float y:{-.07f,1.269f})rim(c,y,.905f,.048f,brass);
    ring(c,.012f,.923f,.054f,steel);
    float fill=shot==31?.61f-.186f*v:.421f-.337f*v;
    ring(c,fill*.5f+.063f,.814f,fill*.5f,0xbf5911);
    for(int j=0;j<32;j++){
        float angle=a+j*TAU/32;
        V d{cosf(angle),0,sinf(angle)};
        if(d.z<.66f)rod(c+d*.88f,c+d*.88f+Y*1.256f,.018f,steel,6);
    }
    for(int j=1;j<11;j++)tube(c+Y*(j*.112f),c+Y*(j*.112f+.024f),.892f,.892f,steel,48,false,PI*1.44f,PI*1.78f);
    for(int i=0;i<190;i++){
       float angle=i*2.397f+a;
       V d{cosf(angle),0,sinf(angle)};
       float f=shot==31?curve(1.51f*u-.57f*hash1(i)):1;
       float r=mix(.723f*sqrtf(hash1(i*17)),.724f+.065f*hash1(i*8),f);
       V vec=c+d*r+Y*(.134f+mix(.53f,1.02f,f)*hash1(i));
       sweet(vec,.046f+.025f*hash1(i+6),angle);
    }
    for(int j=0;j<90;j++){
        float h=frac(hash1(j+222)+t*.89f);
        float angle=(j%2?0:PI)+.42f*sinf(j*2.4f+t*.487f);
        V d{cosf(angle),0,sinf(angle)};
        float rad=.878f+.429f*h;
        V p=c+d*rad+Y*((.435f+.65f*hash1(j+390))*(1-h*h)-.084f);
        if(shot==32&&u>.76f&&j%3)continue;
        ell(p,{.042f,.02f,.022f},glow,7);
    }
    if(shot==32)for(float k:{-1.f,1.f})arrow(c+V{.943f*k,.849f,.26f},c+V{1.436f*k,.849f,.26f},.027f,yellow);
    activity=shot==31?.58f:.32f;
 }
 void show(int i,float s,float clock){
    shot=i;u=s;t=clock;activity=0;
    if(i==0||i>=33)tea();
    else if(i==1)factory();
    else if(i<5||i==20)press();
    else if(i<10)scale();
    else if(i<=12)boiler();
    else if(i==17)network();
    else if(i<20)turbine();
    else if(i<=28)effects();
    else if(i<=30)crystals();
    else spin();
    finish();
 }
};
