#pragma once
#include "terrace.hpp"

struct Siphon:Set{
 using Set::Set;
 const float mouth=.044f,neck=.90f,r=.81f;
 const V inlet{-.48f,mouth,.15f};
 const float high=.705f,low=.012f;
 const Mat brass{0xfcb92e,.35f}, shell{0x244963,.35f},sunset{0xe86d36,.13f};
 void trough(float surface){
    for(float x:{-1.86f,-.25f}){
        for(float z:{-.93f,-.06f}){
            V p{x,-2.06f,z};
            box(p+Y*.738f,{.07f,.73f,.066f},blue);
            box(p+Y*.065f,{.092f,.065f,.09f},dark);
            box(p+Y*.24f,{.074f,.042f,.07f},orange);
            ell(p+X*.19f,{.38f,.006f,.165f},Mat(0x9b755a,0,0),16);
        }
        box({x,-1.75f,-.5f},{.066f,.035f,.46f},blue);
    }
    box({-1.06f,-.69f,-.5f},{1.066f,.066f,.68f},dark);
    box({-1.06f,-.59f,-.5f},{1.009f,.056f,.63f},sunset);
    box({-1.06f,.18f,-1.065f},{1.006f,.765f,.04f},0xe19662);
    for(float x:{-2.028f,-.092f}){
        box({x,.20f,-.52f},{.042f,.754f,.593f},sunset);
        box({x,.94f,-.52f},{.075f,.052f,.638f},orange);
        box({x,.184f,.086f},{.042f,.705f,.022f},cream);
    }
    box({-1.06f,.94f,-1.06f},{1.028f,.053f,.065f},orange);
    for(int i=0;i<10;i++){
        float x=-1.968f,y=-.40f+.13f*i;
        box({x,y,.113f},{i%2?.052f:.092f,.009f,.007f},cream);
    }
    water({-1.06f,surface,.042f},.928f,1.06f,-.538f,.58f,0,false);
 }
 void bucket(float h){
    V p{1.14f,0,.115f};
    ell(p+V{.14f,-2.052f,-.056f},{.93f,.008f,.677f},Mat(0x956b56,0,0));
    ring(p,-1.975f,.765f,.077f,blue);
    ring(p,-1.938f,.77f,.017f,brass);
    ring(p,-1.914f,.742f,.012f,0xd59e40);
    auto rim=[&](float y,float radius,float half,Mat mat){
        tube(p+Y*(y-half),p+Y*(y+half),radius,radius,mat,48,false,PI,PI);
        for(float x:{-radius,radius})box(p+V{x,y,0},{.027f,half,.028f},mat);
    };
    rim(-1.303f,.751f,.611f,brass);rim(-.724f,.779f,.066f,dark);
    rim(-.817f,.75f,.025f,cream);
    for(int side:{1,-1}){
        V stud=p+V{side*.767f,-.923f,.03f};
        rod(stud-Z*.07f,stud+Z*.072f,.098f,dark);
        ball(stud+Z*.076f,.052f,gold);


    }
    water({p.x,h,p.z},.732f,.744f,-1.898f,0,activity,true);
 }
 void show(int i,float u,float clock){
    float s=curve(u),p=i+s;
    // The cold open and replay show a working device. During the experiment
    // the liquid heights are linked, including the paused and broken states.
    float drained=i<2?.14f+.065f*p:i<12?0:i<21?.042f*(p-12):
        i<24?.378f+.038f*curve((p-21)/2):i<27?.416f+.39f*((p-24)/3):
        i==27?.806f+.194f*curve(u*1.4f):i<31?1:.10f*(p-31);
    float surface=mix(high,low,drained);
    float fill=-1.91f+drained*1.038f;
    float lift=i==21?0:i==22?.94f*s:i==23?.94f+.06f*curve(u*3):i==24?1-curve(u*1.8f):0;
    float outlet=mix(-.46f,surface,lift);
    float drive=sqrtf(sat((surface-outlet)/(high+.46f)));
    activity=drive*(i<2?1:i<12?0:i==12?curve(u*3.4f):i<28?1:
        i==28?1-curve((u-.52f)*2.75f):i<=30?0:i==31?curve(u*2.6f):1);
    float dy=i==5?1.37f-.56f*s:i==6?.81f*(1-s):0;
    float az=.109f*sinf(p*.92f),el=.094f+.038f*cosf(p*.82f);
    Camera cam{{-.086f,-.636f,0},4.91f-.164f*sinf(p*1.46f),az,el};
    if(i==0)cam={{-.333f,.88f,.12f},2.233f+.534f*s,-.15f+.244f*s,.05f};
    if(i==2||i==4)cam={{-1.055f,-.123f,.015f},3.13f-.20f*s,az+.06f,.34f-.107f*s};
    if(i==3)cam={{.84f,-1.403f,.1f},3.13f-.27f*s,.135f-.20f*s,.338f};
    if(i==5||i==6)cam={{.021f,.706f-.45f*(p-5),.055f},4.31f+.26f*sinf(p),az,.118f};
    if(i==7)cam={{1.024f,-.816f,.195f},2.37f-.17f*s,az,.135f};
    if(i==8||i==9||i==13||i==20||i==32)cam={{.185f,.545f+.162f*s,.106f},2.678f-.243f*s,az,.074f};
    if(i==10||i==11||i==14||i==16||i==17||i==18||i==21||i==22||i==23||i==33)
        cam={{.189f,.103f,.1f},3.35f+.13f*cosf(p*2),.029f*sinf(p),.034f};
    if(i==12||i==24)cam={{.82f,-.97f,.1f},2.905f+.43f*s,az,.072f};
    if(i==15)cam={{-.256f,.967f,.184f},2.073f-.123f*s,az,.06f};
    if(i==19)cam={{.432f,.397f,.165f},2.733f+.143f*s,az,.097f};
    if(i==26||i==27)cam={{-.67f,-.12f,.15f},1.82f-.246f*sinf(p*1.26f),az,.127f};
    if(i==28)cam={{-.44f+.8f*s,.393f+.1f*s,.13f},2.44f+.86f*s,az,.094f};
    if(i==29)cam={{-.08f,-.908f,.12f},4.5f+.21f*s,az,.2f};
    bool nervous=i==0||i==7||i==13||i==24||i==25||i==26||i==27||i==28;
    float swim=.11f*sinf(clock*2.38f),school=curve((surface-.04f)*2.7f);
    float scale=.383f+.053f*school;
    V fish{-1.322f+swim,mix(-.538f,surface,.49f)+(.025f+.047f*school)*sinf(4.136f*clock),.144f};

    if(i==0||i==4||i==13||i==29||i==31){
        float out=curve((u-.37f)*1.83f);
        V aim=fish+V{0,-.087f,.005f};
        V wide=i==13?V{-.535f,.393f,.11f}:V{-.099f,-.532f,.078f};
        if(i==0||i==29)cam={mix(aim,wide,out),mix(1.628f,4.753f,out),.044f-.1f*s,.084f};
        if(i==4||i==31)cam={aim,2.058f-.581f*s,.156f-.212f*s,.109f};
        if(i==13)cam={mix(aim,wide,out),mix(1.733f,3.951f,out),.092f,.088f};
    }
    if(i==7||i==11||i==18||i==21||i==24||i==33)
        cam={{-.081f,-.441f,.114f},4.791f-.32f*s,.034f-.073f*s,.06f};
    if(i==25)cam={{-.418f,-.506f,.137f},4.774f-.61f*s,.072f-.098f*s,.139f};
    if(i==26||i==27)cam={{-.992f,-.103f,.152f},2.304f-.217f*s,az,.09f};
    if(i==8||i==9||i==15||i==19||i==20||i==32){
        cam={{.319f,.742f,.163f},2.401f-.132f*s,az,.088f};
        if(i==15)cam={{-.177f,1.07f,.184f},1.749f-.076f*s,az,.064f};
    }
    if(i==10||i==14||i==16||i==17||i==22||i==23||i==28){
        cam={{-.047f,.193f,.144f},4.264f-.108f*s,.039f*sinf(p),.024f};
    }
    if(i==25)cam={{-.102f,-.471f,.118f},4.664f-.337f*s,.043f,.082f};
    if(i==12)cam={{1.09f,-1.091f,.12f},2.17f+.287f*s,.084f,.178f};
    if(i==2)fish.x=-1.195f+.246f*sinf(5*clock);
    start(cam,clock);background(-2.06f);
    trough(surface);bucket(fill);
    // Keep the fish submerged in the cutaway as the source level drops.
    if(i==8||i==9||i==15||i==19||i==20||i==32)
        fish.x=-1.556f;
    bujji(fish,scale,.66f+.24f*sinf(3*t),nervous);
    for(int j=0;j<4;j++){
        float q=frac(t*.77f+j*.25f);
        V f=fish+V{.26f+.048f*sinf(q*7+j),0,.198f};
        f.y=mix(fish.y+.032f,surface-.023f,q);
        float sz=.007f+.018f*sinf(PI*q);
        ball(f,sz,Mat(0x73e3ff,.5f,.33f),10);ball(f+Z*(sz*.97f),sz*.36f,spark,8);
    }
    // A few stones and a waving aquatic plant at the base of the trough.
    for(int j=0;j<23;j++){
        V v{-1.924f+j*.078f,-.526f,.058f};
        ell(v,{.04f+.02f*hash1(j+3),.025f+.025f*hash1(j+9),.034f},j%3?0x526b70:0xdd9450,10);
    }
    for(int j=0;j<5;j++){
        V last{-1.875f,-.535f,.073f};
        for(int k=1;k<=8;k++){
            float u=k/8.f;
            V next{-1.875f+u*((j-1)*.041f+.027f*sinf(3*t-3*u+j)),last.y+.024f+.021f*hash1(j+1),last.z};
            tube(last,next,.017f+.011f*sinf(u*PI),k==8?.002f:.021f,j%2?0x81c844:0x4eb351,9);
            last=next;
        }
    }
    if(i>=2&&i<5){finish();return;}
    float a=neck-mouth,b=a+r*PI,total=b+neck-outlet;
    auto at=[&](float d){
        if(d<=a)return inlet+Y*(d+dy);
        if(d>=b)return V{1.14f,neck-(d-b)+dy,inlet.z};
        float f=(d-a)/r;
        return V{.33f-r*cosf(f),neck+r*sinf(f)+dy,inlet.z};
    };
    // A cutaway in the hose exposes the priming front. Air takes over
    // from the inlet only when the upstream water line uncovers its mouth.
    float front=i<2||i>=10?total:i<9?max(0.f,surface-mouth-dy):
        mix(surface-mouth,total,curve(1.17f*u));
    float air=i==27?.105f*curve((u-.63f)*3):i==28?mix(.105f,total,curve(1.087f*u)):
        i==29||i==30?total:0;
    auto strand=[&](float lo,float hi,float depth,float radius,Mat m){
        if(hi<=lo+.0001f)return;
        V last=at(lo)+Z*depth;
        for(int j=0;j<=32;j++){
            float d=a+(b-a)*j/32;
            if(d<=lo||d>=hi)continue;
            V q=at(d)+Z*depth;
            rod(last,q,radius,m,12);
            ball(q,radius,m,10);
            last=q;
        }
        rod(last,at(hi)+Z*depth,radius,m,12);
    };
    strand(0,total,0,.113f,shell);
    strand(0,total,.056f,.092f,cream);
    strand(0,total,.084f,.076f,Mat(0xacbbb4,.2f));
    strand(air,front,.103f,.074f,Mat(0x0098d5,.4f,.27f));
    V out=at(total),in=at(0);
    for(V q:{in,out}){
        ring(q,.063f,.128f,.049f,gold);
        ring(q,.124f,.115f,.013f,dark);
        ring(q,.012f,.118f,.012f,coal);
    }
    if((i>=9&&i<12)||(i==12&&u<.32f)){
        float h=i==12?curve(u*3.125f):0;
        ring(out+V{.81f*h,-.042f-.19f*h,0},0,.144f*(1-h),.049f,red);
    }
    if(i==8||i==28){
        for(int j=0;j<7;j++){
            float d=i==8?front+.102f+j*.341f+.074f*sinf(t*4+j):air-j*.096f;
            if(d>.036f&&d<total)ball(at(d)+Z*.154f,.023f+.017f*hash1(j),cream,10);
        }
    }
    if(activity>.002f){
        jet(out,fill,.084f,activity);
        for(int j=0;j<13;j++){
            float d=frac(j/13.f+t*.272f)*total;
            if(d<air+.13f||d>front-.19f)continue;
            V c=at(d)+Z*.181f;
            V v=(at(d+.02f)-at(d-.02f)).norm(),side=v.cross(Z);
            for(int k:{-1,1})rod(c-v*.062f+side*(k*.034f),c,.011f,light,7);
        }
    }
    if((i==13&&u>.82f)||i==19||i==20||i==32){
        float y=surface+.064f+.052f*sinf(t*4);
        arrow({-.79f,y,.433f},{-.79f,1.356f,.433f},.034f,yellow);
    }
    if(i==11||(i>=14&&i<=18)||(i>=21&&i<=24)||i>=33){
        float x=i==14?mix(-1.76f,1.79f,curve(1.7f*u)):1.79f;
        dashed({-1.76f,surface,.407f},{x,surface,.407f},21,Mat(0xff483c,0,0));
        if(i>=15&&i<=18)arrow({-.793f,surface,.429f},{-.793f,1.70f,.429f},.037f,yellow);
        if(i>=16&&i<=18)arrow({1.47f,1.70f,.429f},{1.47f,outlet,.429f},.041f,Mat(0xe6502a,0,0));
        if((i<=11||i>=21)&&surface-outlet>.034f)
            arrow({1.47f,surface,.429f},{1.47f,outlet,.429f},.037f,Mat(0xe6502a,0,0));
    }
    if(i==26||i==27)arrow({-.933f,.274f,.462f},{-.653f,.04f,.462f},.027f,yellow);
    finish();
 }
};
