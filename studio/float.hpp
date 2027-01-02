#pragma once
#include "terrace.hpp"
struct Tank:Set{
 using Set::Set;
 void show(int i,float u,float clock){
    // The long arm and short crank turn on the same axle. The crank pushes a
    // slotted slider, with a fixed stroke and a seat that never moves.
    float levels[]={.55,1,1,.08,.2,.35,.38,.76,.78,.81,.82,.81,.1,.86,.6,.35,.16,.11,.21,.68,.88,1,1,.86,.35,.19,.35,.5,1,1,1,.27,.77,.26,.47,1};
    float f=mix(levels[i],levels[i+1],curve(u));
    if(i==0||i==1)f=.30f+.05f*(i+u);
    if(i==2)f=mix(.4f,.444f,curve(u));
    if(i>=3&&i<=6)f=mix(.444f,.76f,curve((i-3+u)/4));
    if(i==11)f=mix(.81,.22,curve(u));
    if(i==12)f=mix(.22,.86,curve(u));
    if(i==20)f=mix(.88,1,curve(u*1.4f));
    if(i==27||i==28)f=.418f;
    if(i==29)f=mix(.418f,1,curve(u*3.2f));
    if(i==23)f=mix(.86,.35,curve(u));
    if(i==26)f=mix(.35f,.418f,curve(u));
    if(i==30)f=mix(1,.418,curve((u-.31f)*2.9f));
    if(i==31)f=mix(.418,.77,curve(u));
    if(i==32||i==33)f=mix(.77f,.854f,curve((i-32+u)*.5f));
    if(i==34)f=mix(.854f,1,curve((u-.28f)*1.77f));
    const float turn=.97f-.87f*f,L=1.48f;
    const V pivot{-.52f,.74f,-.062f},ballPos=pivot+V{L*cosf(turn),-L*sinf(turn),0};
    float y=ballPos.y-.055f;
    if(i==26)y=mix(-.227f,-.16f,curve(u));
    if(i>=27&&i<=29)y=-.16f;
    if(i==30)y=-.16f;
    const float crank=.231f*sinf(turn),gap=crank-.231f*sinf(.10f);
    float flow=sat(7*gap);if(flow<.028f)flow=0;
    V seat{-.84f,1.001f,-.062f},piston=seat+X*gap;
    float q=curve(u);
    Camera cam{{0,.11f,0},3.58f,.09f,.16f};
    bool detail=(i>=13&&i<=21)||i==24;
    switch(i){
      case 0:cam={{.08f,.62f,0},3.25f-.39f*q,.18f-.24f*q,.225f-.1f*q};break;
      case 1:cam={{.36f,.61f,0},2.54f+.46f*q,-.24f+.19f*q,.19f};break;
      case 2:cam={{0,-.02f,0},5.84f-1.46f*q,.37f-.34f*q,.17f};break;
      case 3:cam={{-.64f,.4f,0},2.04f+.34f*q,.24f-.09f*q,.147f};break;
      case 4:case 5:cam={{0,.12f,0},4.16f-.54f*u,-.13f+.23f*q,.135f};break;
      case 6:case 12:case 23:case 25:case 30:case 34:cam={{.01f,.41f,0},3.34f-.16f*q,.19f-.24f*q,.14f};break;
      case 7:cam={ballPos+V{-.16f,0,0},1.32f+.23f*q,-.35f+.21f*q,.175f};break;
      case 8:cam={mix(ballPos,seat,q),1.58f+1.28f*sinf(u*PI),-.1f+.19f*q,.17f};break;
      case 9:case 10:case 31:case 33:cam={{.054f,.505f,0},3.25f-.33f*q,-.175f+.29f*q,.134f};break;
      case 11:cam={pivot+V{.11f,-.02f,0},1.32f-.35f*q,.16f-.18f*q,.12f};break;
      case 13:cam={{-.803f,.924f,0},2.7f-1.53f*q,.10f-.1f*q,.115f-.08f*q};break;
      case 14:case 15:case 16:case 17:case 18:case 19:case 20:case 21:case 24:{
         float width=i==15?.57f:(i==16||i==20?.76f:(i==17||i==21?1.32f:1.08f));
         V at{i==15||i==16||i==20?-.805f:-.78f,i==17||i==21?.81f:.951f,-.03f};
         cam={at,width*(1.07f-.11f*q),.078f-.108f*q,.047f,3.4f};break;
      }
      case 22:cam={mix({1.66f,-1.26f,0},{.06f,-.36f,0},curve(u*1.7f-.71f)),1.82f+2.4f*curve(u*1.7f-.71f),.03f,.128f};break;
      case 26:cam={{.0f,.2f,0},4.5f-.79f*q,.27f-.23f*q,.18f};break;
      case 27:case 28:case 29:cam={{.07f,.35f,0},3.36f-.2f*q,.13f-.21f*q,.09f};break;
      case 32:cam={{-.34f,.04f,0},4.56f-.57f*q,-.08f-.11f*q,.158f};break;
    }
    V bird{1.33f,1.405f,.14f};
    float flap=0,look=-.77f,lift=-.64f,size=.585f;
    bool proud=i==21||i==33||i==29;
    if(i==0||i==1){
        float zoom=curve(u*1.72f-.68f);
        bird={.536f+.084f*sinf(3*clock),.65f+.069f*sinf(6*clock),.471f};
        flap=1;look=i==0?.31f:-.72f; lift=.14f;
        cam={{i==0?mix(.48f,.04f,zoom):.365f, i==0?mix(1.09f,.698f,zoom):.846f,.233f},
            i==0?mix(1.73f,3.632f,zoom):2.846f-.64f*q,-.075f+.17f*q,.09f};
    }
    if(i==2||i==3)bird={-1.295f,1.424f,.095f};
    if(i==3)cam={{-.99f,1.071f,.12f},2.243f+.28f*q,.113f,.067f};
    if(i==4){
        flap=1;
        bird={mix(-1.295f,1.33f,q),1.424f+.48f*sinf(PI*q),.238f};
        look=.82f;
        cam={{0,.74f,.137f},4.39f-.32f*q,.02f,.112f};
    }
    if(i==5||i==8||i==10||i==12||i==21||i==25||i>=31){
        if(i==5||i==8||i==21||i==33){
            cam={{.513f,1.025f,.115f},3.604f-.693f*q,-.23f+.201f*q,.091f};
            if(i==5||i==33)cam={{1.035f,1.087f,.143f},2.745f-.33f*q,.17f-.136f*q,.087f};
        }
        if(i==10||i==12||i==25||i==34)cam={{.074f,.682f,.08f},3.949f-.192f*q,.24f-.192f*q,.082f};
        if(i==21||i==33){lift=.10f;look=.16f;}
    }
    if(i==21)detail=false;
    if(i==6||i==9||i==31){
        cam={{.194f,.733f,.139f},3.967f-.364f*q,-.109f+.19f*q,.128f};
    }
    if(i==7)cam={ballPos+V{-.16f,0,0},1.32f+.12f*q,-.20f+.13f*q,.172f};
    if(i==8)cam={{.258f,.743f,.1f},3.823f-.21f*q,-.134f+.227f*q,.12f};
    if(i==2)bird.y=1.434f;
    if(i==32)cam={{-.122f,.279f,.08f},4.719f-.13f*q,-.073f,.124f};
    if(i>=26&&i<=30){
        flap=1;size=.493f;
        float pull=i==29?curve(u*3.2f):i==30?1-curve((u-.31f)*2.9f):0;
        float release=i==30?curve((u-.31f)*2.9f):0;
        float approach=i==26?1-q:0;
        bird={.92f+.11f*pull+.29f*release+.41f*approach,
        .495f+.72f*pull+.918f*release+.91f*approach+.023f*sinf(8*clock),.281f};
        cam={{.083f,.406f+.237f*pull,.137f},3.805f-.124f*sinf(2*u),-.108f+.178f*q,.049f};
    }
    if(i==5)cam={{.986f,.69f,.156f},2.722f-.144f*q,.11f,.091f};
    if(i==18)cam={{-.745f,.887f,.04f},1.236f-.171f*q,.057f,.039f,3.62f};
    start(cam,clock);
    activity=std::max(flow,(i==22?curve(u*4):i==23?1-curve(u*3-2):0));
    background(-2.06f);
    ell({.42f,-2.05f,-.44f},{2.02f,.008f,1.34f},Mat(0x997453,0,0),44);
    box({0,-1.835f,0},{1.56f,.22f,1.54f},0xa7886d);
    box({0,-1.64f,0},{1.61f,.065f,1.6f},0xf6e2be);
    // Cut-away ribbed polyethylene tank. The arc opens towards the lens.
    V base{0,-1.49f,0};
    ring(base,-.043f,1.431f,.069f,dark,88);
    auto shell=[&](float a,float b,float r,Mat m){
        tube(Y*a,Y*b,r,r,m,88,false,PI,PI);
        for(float side:{-1.f,1.f})
            box({side*(r+1.303f)/2,(a+b)*.5f,0},{(r-1.303f)*.5f,(b-a)*.5f,.015f},m);
    };
    shell(-1.48f,1.418f,1.386f,dark);
    shell(-1.47f,1.41f,1.31f,0x859fa5);
    for(int k=0;k<7;k++){
        float h=-1.38f+.435f*k;
        shell(h,h+.118f,1.433f,blue);shell(h+.107f,h+.132f,1.44f,0x40728a);
    }
    for(float side:{-1.f,1.f}){
        box({side*1.326f,-.025f,.026f},{.02f,1.442f,.022f},0xe9eee2);
        box({side*1.368f,-.025f,.026f},{.022f,1.442f,.022f},blue);
    }
    shell(1.335f,1.435f,1.432f,ink);
    tube(Y*1.42f,Y*1.61f,1.412f,.94f,dark,84,false,PI,PI);
    tube(Y*1.597f,Y*1.685f,.995f,.995f,blue,72,false,PI,PI);
    tube(Y*1.685f,Y*1.728f,1.005f,.956f,ink,72,false,PI,PI);
    for(float side:{-1.f,1.f})box({side*.986f,1.64f,0},{.022f,.056f,.012f},blue);
    for(int k=0;k<8;k++)box({1.26f,-1.28f+k*.246f,.034f},{k%2?.035f:.065f,.01f,.012f},cream);
    // Supply and roof tap.
    V elbow{-1.85f,1.001f,-.062f};
    rod(elbow,elbow-Y*3.06f,.099f,cream);
    rod(elbow,seat,.1f,cream);ball(elbow,.121f,cream);
    for(float j:{.158f,1.f,2.5f})rod(elbow-Y*j,elbow-Y*(j+.087f),.123f,blue);
    for(float j:{.09f,.27f})rod(elbow+X*j,elbow+X*(j+.07f),.121f,0xb2beba);
    V tap{1.81f,-1.18f,.07f};
    rod(tap-X*.52f,tap,.07f,gold);rod(tap,tap-Y*.16f,.072f,gold);ball(tap,.079f,gold);
    rod(tap-X*.37f,tap-X*.29f,.109f,gold,6);
    V spindle=tap-X*.175f;
    rod(spindle,spindle+Y*.165f,.039f,silver);ball(spindle,.092f,gold);
    V grip=spindle+Y*.176f;
    float rot=i==22?curve(u*4):i==23?1-curve(u*3-2):0;
    V axis{.113f*cosf(rot*1.26f),0,.113f*sinf(rot*1.26f)};
    rod(grip-axis,grip+axis,.031f,red);ball(grip,.041f,red);
    jet(tap-Y*.16f,-2.05f,.048f,rot);
    // Brass body, left-hand inlet, discharge port and sliding seal.
    auto brass=[&](float x,float end,float r,Mat m,int n=38){
        V A{x,seat.y,seat.z},B{end,seat.y,seat.z};
        if(!detail)rod(A,B,r,m,n);
        else {
            tube(A,B,r,r,m,n,false,PI,-PI*.5f);
            for(float k:{-1.f,1.f})box({(x+end)*.5f,seat.y+k*(r-.016f),.001f},{(end-x)*.5f,.017f,.025f},m);
        }
    };
    brass(-1.54f,-1.226f,.149f,gold,8);brass(-1.3f,-1.12f,.137f,gold);
    brass(-1.148f,-.5f,.158f,gold);brass(-1.148f,-1.09f,.19f,gold,8);
    brass(-.568f,-.486f,.176f,gold,8);
    for(int j=0;j<9;j++)brass(-1.29f+.016f*j,-1.282f+.016f*j,.149f,silver,24);
    if(detail){
        box({-.804f,1.003f,.029f},{.317f,.112f,.018f},ink);
        box({-1.135f,1.001f,.054f},{.294f,.051f,.014f},aqua);
        for(float side:{-1.f,1.f})
            box({-.966f,1.001f+side*.078f,.073f},{.126f,.027f,.012f},0xffc562);
        for(int j=0;j<4;j++){
           float x=frac(.79f*t+j*.25f);
           if(flow>.01f)rod({-1.21f+x*.318f,1.002f,.073f},{-1.16f+x*.318f,1.002f,.073f},.006f,light,8);
        }
        if(flow>.028f){
            V a=seat+X*(gap*.45f)+Z*.159f;
            rod(seat+Z*.161f,a,.042f*flow,aqua);ball(a,.039f*flow,aqua);
            V b{-.782f,.775f,a.z};
            rod(a,b,.039f*flow,aqua);ball(b,.041f*flow,aqua);
            for(int j=0;j<3;j++){
                float u=frac(t*1.12f+j/3.f);
                rod(mix(a,b,u)+Z*.04f,mix(a,b,u+.09f)+Z*.04f,.004f*flow,light,6);
            }
        }
        box(piston+V{.175f,0,.173f},{.133f,.070f,.035f},silver);
        box(piston+V{.026f,0,.181f},{.026f,.081f,.044f},Mat(0xdf4729,.12f));
        box(piston+V{.062f,0,.193f},{.013f,.091f,.022f},gold);
        box(piston+V{.32f,-.045f,.186f},{.058f,.115f,.016f},gold);
        box(piston+V{.32f,-.067f,.208f},{.033f,.081f,.008f},ink);
    }
    // The crank pin runs in the vertical slot above the fixed pivot.
    V end=pivot+V{crank,.231f*cosf(turn),0};
    if(!detail)box(pivot+V{.018f,.069f,-.04f},{.076f,.114f,.06f},gold);
    V axle=pivot+Z*(detail?.24f:.109f);
    V small=end+Z*(detail?.24f:.109f);
    rod(axle,small,.028f,gold);rod(small-Z*.038f,small+Z*.027f,.028f,silver,18);
    rod(axle,pivot-Z*.044f,.036f,silver);
    rod(axle,axle+Z*.053f,.059f,gold,8);rod(axle+Z*.052f,axle+Z*.063f,.033f,ink);
    V dir=(ballPos-pivot).norm();
    rod(pivot,ballPos,.026f,gold);
    rod(pivot,pivot+dir*.21f,.041f,gold,10);
    rod(ballPos-dir*.37f,ballPos,.063f,0xd7621a);
    rod(ballPos-dir*.333f,ballPos-dir*.28f,.082f,gold,8);
    const V ballCentre=ballPos+Z*.055f;
    ball(ballCentre,.296f,orange,68);
    ring(ballCentre,0,.3005f,.011f,0xff9c37);
    // Half-section lets us see the ball even below the free surface.
    water({0,y,0},1.303f,1.294f,-1.465f,-.782f,flow);
    if(fabsf(ballPos.y-y)<.09f) {
        // The bottom crescent sits just behind the cut plane.
        for(int k=0;k<18;k++){
            float a=PI*k/18,b=PI*(k+1)/18;
            rod(ballCentre+V{.302f*cosf(a),-.055f,.302f*sinf(a)},ballCentre+V{.302f*cosf(b),-.055f,.302f*sinf(b)},.008f,light,6);
        }
    }
    V nozzle{-.782f,.781f,detail?.097f:.012f};
    if(!detail){
        rod(nozzle+Y*.144f,nozzle,.071f,gold);rod(nozzle+Y*.048f,nozzle,.089f,gold);
    }else{
        for(float x:{-.87f,-.69f})box({x,.845f,.116f},{.016f,.07f,.033f},gold);
    }
    jet(nozzle,y,.058f,flow);
    // Localised, timed emphasis. No text or arrows in front of the seal.
    float ping=.014f*sinf(t*6);
    if(i==6||i==7||i==5)arrow(ballCentre+Y*(.62f+ping)+Z*.34f,ballCentre+Y*.341f+Z*.34f,.026f,yellow);
    if(i==9||i==10||i==31){
        V p=mix(pivot,ballPos,.48f);
        arrow(p+Y*(.411f+ping)+Z*.17f,p+Y*.071f+Z*.17f,.025f,yellow);
    }
    if(i==11)arrow(axle+V{.23f,.19f+ping,.073f},axle+V{.069f,.048f,.073f},.014f,yellow);
    if(i==14||i==15||i==16||i==18||i==20||i==24){
        V p=piston+V{i==14?.155f:i==16?-gap*.5f:.028f,.106f,.237f};
        arrow(p+Y*(.145f+ping),p,.012f,yellow);
    }
    if(i==19)arrow({-.483f,.641f+ping,.213f},{-.695f,.641f,.17f},.015f,yellow);
    if(i==3||i==25||i==32)arrow(elbow+V{.12f,.32f,.14f},elbow+V{.6f,.32f,.14f},.026f,yellow);
    if(i==29&&u>.29f)dashed({.882f,y+.03f,.317f},{.882f,ballPos.y-.34f,.317f},5,yellow);
    if(!detail&&(i<7||(i>=8&&i<13)||i==21||i>=25)){
        V mouth=chitti(bird,size,flap,look,lift,.034f*sinf(9*t)+.019f*talk,proud);
        if(i>=26&&i<=30){
            V from=ballCentre+V{-.082f,.264f,.082f};
            V tip=mouth;
            float slack=i==30?curve((u-.32f)*1.96f):0;
            if(i==26)tip=mix(from+Y*.443f,mouth,curve(u*2.18f));
            tip=mix(tip,from+V{-.354f,-.239f,.169f},slack);
            ball(from,.034f,yellow,14);
            V last=from;
            for(int k=1;k<=14;k++){
                float a=k/14.f;
                V to=mix(from,tip,a)-Y*(sinf(PI*a)*(.018f+.28f*slack));
                rod(last,to,.012f,Mat(0xffedab,0,.13f),8);
                last=to;
            }
        }
    }
    finish();
 }
};
