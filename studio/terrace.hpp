#pragma once
#include "paint.hpp"

struct Set:Render{
 using Render::Render;
 float activity=0;
 void palm(V p,float size){
    V c=p+V{.27f,1,0}*size;
    tube(p,c,.047f*size,.023f*size,0x93603c,10);
    for(int i=0;i<11;i++){
        V dir{cosf(i*2.4f),.33f+.46f*hash1(i),sinf(i*2.4f)};
        V side=dir.cross(Y);V last=c;
        for(int j=1;j<=7;j++){
            float s=j/7.f;
            V next=c+(dir*s-Y*(s*s*.66f))*size*.72f;
            V l=side*(size*.055f*sinf(s*3));
            face(last+l,last-l,next-l-Y*size*.013f,next+l,(i+j)%3?0x47875a:0x65a14e);
            last=next;
        }
    }
 }
 void pot(V p){
    V top=p+Y*.51f;
    tube(p,top,.17f,.265f,0xbf5131);
    ring(top,-.03,.28,.036,0xdf7041,32);ring(top,0,.24,.012,0x59352b,32);
    ring(top,-.115,.248,.013,cream,32);
    for(int j=0;j<19;j++){
        float a=2.4f*j+.022f*sinf(2*t+j),h=.29f+.56f*hash1(j*29);
        V n{cosf(a),0,sinf(a)},side=n.cross(Y)*.061f;
        V p1=top+n*.09f,q=p1+Y*(h*.62f)+n*(.27f*(1-h));
        V end=q+Y*(h-.48f)+n*(.48f*(1-h));
        Mat m=j%3?0x4e943e:0x89b43a;
        face(p1,q+side,end,q-side,m);rod(p1,q,.006f,0x99be56,5);
    }
 }
 void background(float floor){
    // Flat roofs, parapets, rooftop tanks, clay pots and palms in the distance.
    for(int layer=0;layer<2;layer++)for(int i=-8;i<9;i++){
        int id=i+layer*350;
        float x=i*(4.3f+layer*2.2f),z=-10-hash1(id*9+1)*4-layer*13;
        float y=floor-2.5f+hash1(id*5+17)*4.8f+layer*1.1f;
        V p{x,y,z};
        Mat m=mix(rgb(0xd8875f),rgb(0xf2f0d9),hash1(id*7));
        if(i%3==0)m=0x78bbbb;
        box(p-Y*4,{2.06f,4,1.8f},m);
        box(p,{2.12f,.13f,1.91f},cream);
        box(p+Y*.26f,{2.05f,.2f,1.77f},m);
        if(i%2){
            V b=p+X*.8f;
            ring(b,1,.61f,.63f,dark,16);ring(b,1.64,.46,.09,ink,16);
            for(int j=0;j<3;j++)ring(b,.7f+j*.31f,.631,.038,blue,16);
        } else box(p+X*.97f+Y*.85f,{.81,.7,1.3f},tile);
        for(int j=0;j<3;j++){
            V q=p+V{(j-1)*1.17f,-1.25f,1.82f};
            box(q,{.34f,.61f,.03f},ink);box(q+Y*.7f,{.47f,.052f,.27f},cream);
            box(q+Z*.04f,{.021f,.6f,.023f},m);
        }
        if(i%4!=0)palm({x-1.12f,floor-3,z+2.1f},4+hash1(id*19)*3);
    }
    for(int i=-5;i<=5;i++){
        V p{i*6.f+sinf(t*.04f)*.45f,4+hash1(i*29)*5,-30};
        for(int j=-2;j<=2;j++)
           ell(p+X*(j*.94f),{1.5f,1.6f-abs(j)*.52f,.82f},Mat(0xfdfbf1,0,.21f),10);
    }
    box({0,floor-.12f,-.5f},{7,.12f,5.3f},0xd4ad85);
    for(int i=-7;i<=7;i++){
        box({float(i),floor+.002f,-.4f},{.004,.001f,5.1f},0xc09574);
        if(i>=-5&&i<=4)box({0,floor+.002f,float(i)},{7,.001f,.004},0xc09574);
    }
    box({0,floor+.47f,-3.08f},{6,.47f,.11f},0xf5c577);
    box({0,floor+.97f,-3.08f},{6,.06f,.17f},0xffe5af);
    for(float x:{-3.5f,3.5f}){
        box({x,floor+.57f,-3.1f},{.26f,.57f,.28f},0xf4b270);
        box({x,floor+1.15f,-3.1f},{.32f,.06f,.34f},0xffecc8);
    }
    for(float x:{-2.64f,2.42f,3.18f}){
        V p{x,floor,-1.34f};pot(p);ell(p+X*.23f,{.49f,.007f,.236f},Mat(0x9c7156,0,0),20);
    }
    // Two kites crossing behind the skyline.
    for(int i=0;i<2;i++){
        V p{(i?3.5f:-3.7f)+.54f*sinf(t*.52f+i),2.7f+.4f*cosf(t*.82f+i*2),-9};
        V a{.22f,.08f,0},b{-.112f,.31f,0};
        face(p+a,p+b,p-a,p-b,i?0xe84d43:0xf89d2a);
        rod(p-b,p-b*2,.008f,cream,4);
    }
 }
 // Specular waves across a round or rectangular free surface.
 void water(V p,float rx,float rz,float bottom,float impact,float jet,bool round=true){
    if(p.y<=bottom+.002f)return;
    constexpr int n=55;
    P prev[n+1],corner{},last{};
    auto swell=[&](float x,float z){
        float r=hypotf(x-impact,z);
        return .004f*sinf(14*x+5*z+2.4f*t)+.005f*sinf(11*z-4*x-3*t)+
          jet*.022f*cosf(35*r-13*t)/(1+4*r);
    };
    for(int j=0;j<=n;j++){
        float v=float(j)/n;
        float z=round?-rz*sinf(v*PI*.5f):-rz*v;
        float width=rx*(round?cosf(v*PI*.5f):1.f);
        for(int i=0;i<=n;i++){
            float f=i*2.f/n-1,x=width*f;
            float a=swell(x,z);
            V normal{(a-swell(x+.015f,z))*70,1,(a-swell(x,z+.015f))*70};
            V base=mix(rgb(0x13add3),rgb(0x67ecf1),.5f+.37f*cosf(v*2.6f)+a*7);
            P q=vertex(p+V{x,a,z},normal.norm(),Mat(base,.56f,.73f));
            if(i&&j)quad(corner,prev[i],q,last);
            if(j)corner=prev[i];
            prev[i]=last=q;
        }
    }
    // Cross section. A moving caustic field follows the changing level.
    int rows=26;
    for(int j=0;j<=rows;j++){
        float v=float(j)/rows;
        for(int i=0;i<=n;i++){
            float u=i*2.f/n-1,x=u*rx;
            float a=swell(x,0),h=mix(a,bottom-p.y,v);
            float wave=cosf(x*14+h*8+t*1.6f)+sinf(x*18-h*4+t*.79f);
            float caustic=powf(sat(.48f+.26f*wave),5);
            V c=mix(rgb(0x1cbfdc),rgb(0x076597),curve(v*1.15f))+
              V{36,47,38}*((.21f+caustic)*(1-v)*(.4f+jet*.51f));
            c=c*(1-.18f*powf(fabsf(u),5));
            if(j==0)c=rgb(0x9dffff);
            auto q=vertex(p+V{x,h,.001f},Z,Mat(c,0,0));
            if(i&&j)quad(corner,prev[i],q,last);
            if(j)corner=prev[i];
            prev[i]=last=q;
        }
    }
    if(jet>.05f){
        for(int i=0;i<26;i++){
            float s=frac(t*(.43f+hash1(i+91)*.37f)+hash1(i+23));
            float x=impact+(.095f+s*.23f)*(hash1(i+57)*2-1);
            float r=(.004f+.012f*hash1(i+40))*jet;
            if(fabsf(x)<rx-.01f)ell(p+V{x,-.018f-.46f*4*s*(1-s)*min(p.y-bottom,.48f),.012f},{r,r,.003f},0xadefff,8);
        }
    }
 }
 void jet(V a,float y,float r,float flow){
    if(flow<.005f||y>=a.y)return;
    float len=a.y-y;
    r*=sqrtf(flow);
    V b{a.x,y,a.z};
    tube(a,b,r,r*.72f,Mat(0x32d9f4,.45f,.48f),18);
    for(int i=0;i<10;i++){
        float s=frac(i*.39f+1.91f*t),h=s*s;
        float x=(hash1(i+3)-.5f)*r, z=r*(.95f-.24f*h);
        rod(a+V{x,-len*h,z},a+V{x,-len*min(1.f,h+.125f),z-r*.04f},r*.056f,light,6);
    }
    for(int j=0;j<21;j++){
        float u=frac(3.01f*t+hash1(j+48)),theta=j*2.4f;
        V p=b+V{u*cosf(theta),u*(1-u)*(1+2*hash1(j*8)),u*sinf(theta)}*min(4.4f*r,len*.61f);
        ball(p,r*(.05f+.19f*hash1(j+19)),light,7);
    }
    ell(b,{r*1.83f,.025f*flow,r*1.6f},light,16);
 }
 void dashed(V a,V b,int count,Mat m){
    for(int i=0;i<count;i++)rod(mix(a,b,float(i)/count),mix(a,b,(i+.62f)/count),.009,m,6);
 }
};
