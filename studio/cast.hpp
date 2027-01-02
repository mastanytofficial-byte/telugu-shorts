#pragma once
#include "paint.hpp"

// All positions are local to the character. Mouth travel is measured from the
// active, voiced part of each line. Blinks, fins, wingbeats and gaze run separately.
struct Cast : Render {
 using Render::Render;
 float talk=0;
 const Mat eyes{0xfff7df,.15f,.57f},pupil{0x10172c,.32f,.61f},spark{0xffffff,0,0};
 float blink(float phase)const{
    float d=fabsf(frac(t*.361f+phase)-.5f);
    return .065f+.935f*curve((d-.008f)*40);
 }
 void eyePair(V p,float size,float spacing,float phase,float look,float lift,bool surprised){
    float b=blink(phase),browY=surprised?.33f:.294f;
    for(float k:{-1.f,1.f}){
        V v=p+V{k*spacing,0,0}*size;
        auto f=[&](float x,float y,float z){return v+V{x,y,z}*size;};
        ell(v,V{.197f,b*.232f,.11f}*size,eyes,26);
        if(b>.32f){
            V q=f(-k*.024f+look*.04f,b*lift*.038f,.082f);
            ell(q,V{.138f,b*.168f,.073f}*size,Mat(0x573b38,.19f),22);
            ell(q+Z*(.032f*size),V{.119f,b*.152f,.068f}*size,pupil,22);
            ball(q+V{-.046f,.065f*b,.098f}*size,.043f*b*size,spark,12);
            ball(q+V{.046f,-.034f*b,.10f}*size,.017f*b*size,spark,10);
        }
        V left=f(-k*.102f,browY+(surprised?.041f:-.022f),-.013f);
        V peak=f(k*.017f,browY+.013f,-.02f),end=f(k*.103f,browY-.023f,-.035f);
        rod(left,peak,.022f*size,pupil,10);ball(peak,.022f*size,pupil,10);
        tube(peak,end,.022f*size,.008f*size,pupil,10);
    }
 }
 // Chitti, a blue-green bird with a swept crest, tangerine scarf and split bill.
 V chitti(V perch,float size,float flap,float look,float lift,float nod,bool proud=false){
    auto pt=[&](float x,float y,float z){return perch+V{x,y,z}*size;};
    const Mat teal(0x05a8ac,.22f),indigo(0x164d77,.17f),bluegreen(0x0382a0,.22f),
        lemon(0xffc437,.27f),redorange(0xed5029,.21f),mint(0x85ead4,.15f);
    const float beat=sinf(26*t),sway=.036f*sinf(t*3.8f);
    for(float k:{-1.f,1.f}){
        V foot=pt(k*.155f,.043f,.018f);
        rod(foot,pt(k*.147f,.24f,.013f),size*.046f,lemon,10);
        for(float j:{-1.f,0.f,1.f}){
            V a=foot+V{.075f*j,-.01f,.127f-.031f*fabsf(j)}*size;
            rod(foot,a,.031f*size,lemon,8);ball(a,.031f*size,lemon,8);
        }
        V tail=pt(.284f*k,.23f+.072f*beat*flap,-.67f);
        tube(pt(.06f*k,.38f,-.11f),tail,.123f*size,.04f*size,indigo,16);
        ball(tail,.046f*size,teal,12);
    }
    ell(pt(0,.462f,0),V{.438f,.454f,.363f}*size,bluegreen,32);
    ell(pt(0,.427f,.117f),V{.365f,.339f,.284f}*size,mint,30);
    ell(pt(0,.412f,.217f),V{.248f,.27f,.20f}*size,cream,24);
    for(float k:{-1.f,1.f}){
        float wave=flap*(.84f*beat+.14f);
        float a=mix(-1.29f+.072f*sinf(5*t),wave,flap);
        if(!proud && look<-.4f && k<0)a+=.74f*(1-flap);
        if(proud)a+=.97f*(1-flap);
        V wing=pt(k*.352f,.602f,.03f),n{k*cosf(a),sinf(a),.084f},perp{-k*sinf(a),cosf(a),0};
        for(int j=0;j<4;j++){
            V root=wing+perp*((j-1.5f)*.055f*size);
            V tip=wing+(n*(.432f+.064f*j)+perp*((j-1.55f)*.116f)+Z*(.082f-j*.029f))*size;
            tube(root,tip,.091f*size,.051f*size,j==3?teal:indigo,14);
            ball(tip,.053f*size,j==3?teal:indigo,12);
        }
        ell(wing,V{.18f,.175f,.184f}*size,teal,18);
    }
    ell(pt(0,.714f,.025f),V{.457f,.105f,.429f}*size,redorange,32);
    for(int j=0;j<2;j++){
        V a=pt(.286f,.688f,.235f),b=pt(.682f+.196f*j,.601f+.082f*sinf(t*7+j)+j*.082f,-.35f);
        tube(a,b,.105f*size,.048f*size,j?orange:redorange,12);
    }
    ball(pt(.294f,.697f,.311f),size*.094f,orange,16);
    V h=pt(.055f*look,1.111f+sway+nod,.042f);
    auto head=[&](float x,float y,float z){return h+V{x+look*z*.217f,y+lift*z*.12f,z}*size;};
    ell(h,V{.601f,.534f,.53f}*size,teal,42);
    for(int j=0;j<3;j++){
        V p=head((j-1)*.096f,.44f,.053f),q=head((j-1)*.134f+.156f,.702f-fabsf(j-1)*.077f+.022f*sinf(6*t+j),-.165f);
        tube(p,q,size*.109f,size*.03f,j==1?indigo:bluegreen,16);
        ball(q,.03f*size,indigo,10);
    }
    for(float k:{-1.f,1.f}){
        ell(head(k*.212f,-.055f,.309f),V{.295f,.335f,.239f}*size,mint,28);
        ell(head(k*.358f,-.136f,.493f),V{.082f,.04f,.023f}*size,Mat(0xff9879,.09f,.6f),16);
    }
    eyePair(head(0,.039f,.505f),size,.20f,.054f,look,lift,proud||talk>.37f);
    V bill=head(0,-.16f,.546f);
    ell(bill-Y*((.054f+.06f*talk)*size),V{.152f,.037f+.083f*talk,.119f}*size,pupil,20);
    ell(bill-Y*((.088f+.122f*talk)*size),V{.156f,.064f,.145f}*size,orange,20);
    ell(bill,V{.179f,.087f,.165f}*size,lemon,26);
    tube(bill+Z*(size*.096f),bill+V{0,-.041f,.249f}*size,.089f*size,.009f*size,lemon,14);
    return bill+V{.005f,-.058f,.188f}*size;
 }
 // Bujji, a round mango-coloured fish with two lobes on her swishing tail.
 void bujji(V p,float size,float look,bool worried){
    const Mat mango(0xff9620,.27f,.82f),coral(0xf0402e,.20f,.8f),honey(0xffcb38,.3f,.79f);
    auto at=[&](float x,float y,float z){return p+V{x,y,z}*size;};
    const float wave=sinf(10*t),flutter=sinf(15*t);
    for(float k:{-1.f,1.f}){
        V root=at(-.45f,0,-.05f),tip=at(-.846f,k*(.22f+.043f*wave),.213f*wave);
        tube(root,tip,.088f*size,.153f*size,coral,16);ball(tip,.153f*size,coral,18);
        for(int j=0;j<3;j++){
            V q=at(-.898f+.066f*j,k*(.198f+.038f*wave-.028f*j),.213f*wave+.149f);
            rod(root+Z*(.078f*size),q,.014f*size,orange,8);
        }
    }
    for(int j=0;j<4;j++){
        V q=at(-.436f+.115f*j,.378f+.103f*sinf(j*.874f)+.03f*wave,-.057f);
        tube(at(-.20f+.1f*j,.214f,-.107f),q,.09f*size,.055f*size,coral,14);
        ball(q,.057f*size,coral,12);
    }
    ell(p,V{.642f,.441f,.413f}*size,mango,42);
    ell(at(.07f,-.157f,.075f),V{.516f,.292f,.338f}*size,honey,32);
    for(float k:{-1.f,1.f}){
        V base=at(k*.34f+.115f,-.12f,.172f);
        V fin=at(.106f+k*.588f,-.214f+.118f*flutter,.245f);
        tube(base,fin,.118f*size,.073f*size,coral,18);
        ball(fin,.072f*size,coral,14);
    }
    for(int j=0;j<5;j++){
        float x=-.432f+j*.049f;
        ball(at(x,.105f+.093f*sinf(j*1.35f),sqrtf(.174f-.43f*x*x)-.016f),.029f*size,honey,12);
    }
    eyePair(at(.154f,.092f,.392f),size*.966f,.2f,.26f,look,worried?.79f:0, worried);
    for(float k:{-1.f,1.f})ell(at(.145f+.31f*k,-.09f,.355f),V{.066f,.036f,.027f}*size,coral,12);
    V lips=at(.192f,-.139f,.433f);
    if(worried||talk>.12f){
        ell(lips,V{.114f,.071f+.069f*talk,.042f}*size,coral,18);
        ell(lips+Z*(.031f*size),V{.079f,.038f+.069f*talk,.031f}*size,Mat(0x6b1726),18);
    }else{
        for(float k:{-1.f,1.f})rod(lips-Y*(size*.033f),lips+V{.103f*k,.015f,0}*size,.014f*size,0x83182b,10);
    }
 }
};
