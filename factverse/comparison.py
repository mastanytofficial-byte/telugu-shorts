"""One unit drives the size, count, final difference and camera position throughout."""
from functools import lru_cache
from math import sin, cos, pi, exp
import numpy as np
from PIL import Image, ImageDraw
from cosmos import field
from planet import globe
from counting import GROUPS, visible
from design import (W,H,WHITE,ICE,GOLD,clamp,ease,move,paste,box,dot,flare,
                    caption,put,imprint,vignette)

AMBER='#ffb45a'
BLUE='#83defe'


@lru_cache(maxsize=1)
def dust():
    rng=np.random.default_rng(162)
    return [(rng.uniform(0,2*pi),rng.uniform(0,1),rng.uniform(.25,1)) for _ in range(165)]


def backdrop(t,warp):
    # Star trails radiate from the same vanishing point during the camera move.
    im=field(False,t).point([int(i*.58) for i in range(256)]*3)
    draw=ImageDraw.Draw(im)
    for i,(a,r,z) in enumerate(dust()):
        dist=60+758*((r+.013*z*t+.07*warp*z)%1)
        x,y=cos(a),sin(a)
        length=.9+23*warp*z*z
        intensity=int((151+75*cos(i+2*t))*z)
        draw.line((352+x*dist,512+y*dist,352+x*(dist+length),512+y*(dist+length)),
                  (int(.88*intensity),int(.95*intensity),intensity),width=1 if z<.96 else 2)
    return im


@lru_cache(maxsize=16)
def rays(step):
    y,x=np.ogrid[-230:231,-530:531]
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    strength=step/15
    core=np.exp(-r/43)+.44*np.exp(-r/139)
    beam=np.exp(-abs(y)/3.3-abs(x)/198)+.27*np.exp(-abs(y)/11-abs(x)/311)
    halo=np.maximum(0,np.cos(12*a))**13*np.exp(-r/74)
    alpha=np.clip((core+beam+.53*halo)*strength,0,1)*np.minimum(1,(231-abs(y))/130)
    glow=np.dstack([np.full_like(r,255),156+95*np.exp(-r/32),59+188*np.exp(-r/31),alpha*255])
    return Image.fromarray(glow.astype(np.uint8))


def flash(im,x,y,strength=1):
    paste(im,rays(round(clamp(strength)*15)),x,y)


@lru_cache(maxsize=1)
def rings():
    # Project the thin ring plane with an optical gap. The central globe occludes the far half.
    y,x=np.ogrid[-.76:.76:480j,-2.6:2.6:1600j]
    r=np.hypot(x,y/.277)
    bands=np.interp(r,[0,1.18,1.29,1.5,1.53,1.91,1.94,2.01,2.05,2.27,2.29,2.6],
                    [0,0,.16,.32,.93,.87,.06,.05,.71,.51,0,0])
    val=(.87+.07*np.cos(433*r)+.055*np.sin(112*r)+.07*np.sin(r*977))*(1-.077*x)
    pix=np.dstack([val*251,val*222,val*186,bands*236])
    pix[(y<0)&(x*x+y*y<1),3]=0
    return Image.fromarray(pix.clip(0,255).astype('uint8'))


def world(im,name,x,y,r,t,phase=.58,ring=False):
    # Shared orientation keeps features moving continuously from one shot to the next.
    globe(im,name,x,y,r,-.93-.066*t,.014,phase)
    if name=='Saturn' and ring and r<720:
        plane=rings().resize((round(r*5.2),round(r*1.52)),Image.Resampling.BILINEAR)
        paste(im,plane,x,y)


def home(im,x,y,r,t,phase=.46):
    globe(im,'earth',x,y,r,1.40-.098*t,.155,phase)


def rule(im,x,y,r,u):
    pen=ImageDraw.Draw(im)
    end=x-r+2*r*ease(u)
    pen.line((x-r,y,end,y),fill='#101a2b',width=9)
    pen.line((x-r,y,end,y),fill=ICE,width=4)
    for px in [x-r,end]:
        pen.line((px,y-14,px,y+14),fill=WHITE,width=4)
        flare(im,px,y,62,BLUE)
        dot(pen,px,y,5,WHITE)


def launch(im,name,ratio,p,t):
    # At the opening the edge of the giant sweeps past Earth, both to scale.
    u=ease(p)
    small=190-112*u
    big=small*ratio
    x=224+2*u
    y=533+107*u
    edge=467-65*u
    world(im,name,edge+big,440,big,t,.91)
    home(im,x,y,small,t,-1.28+.61*u)
    flash(im,x+.78*small,y-.62*small,.27+.73*sin(pi*p))
    flare(im,x+small*.73,y-.67*small,122,'#fffcdb')


def pullback(name,ratio,u):
    r0=78*ratio
    target=200 if name=='Saturn' else min(277,round(310/(1+1/ratio)))
    r=target+(r0-target)*(1-u)**2
    cx=402+(342-target-402)*u+r
    cy=440+43*u
    # Keep Earth outside the limb during the pullback.
    e=move(226,343,u)
    ey=640+166*u+83*sin(pi*u)
    return cx,cy,r,e,ey


def measure(im,name,ratio,km,p,t):
    u=ease(p*1.52)
    cx,cy,r,e,ey=pullback(name,ratio,u)
    world(im,name,cx,cy,r,t,.91-.42*u,name=='Saturn')
    home(im,e,ey,r/ratio,t,-.67)
    if u>.6:
        rule(im,cx,cy,r,(p-.39)*2.1)
    put(im,337,182,f'{km:,} km',49,WHITE,True,557,3)


def earth_closeup(im,km,p,t):
    r=move(254,149,p)
    home(im,343,497,r,t,-.88+.48*p)
    rule(im,343,497,r,p*1.7)
    put(im,339,796,f'{km:,} km',57,WHITE,True,545,3)


def geometry(ratio,n,shot,p):
    # Follow the lineup from its left edge. No rounding or centering of the remainder.
    r=284
    left=342-r
    y=508
    if shot in GROUPS:
        group=GROUPS[shot]
        q=((group[0]-1)+p*len(group))/(n-1)
        r*=1+(1.06 if n>4 else .34)*(1-ease(q))
        left=58-42*(sin(pi*q)**2)
    elif shot=='batch':
        r+=12*(1-ease(p))
        left=342-r
    elif shot=='pause':
        r+=7*sin(pi*p)
    elif shot in ('result','detail','payoff'):
        zoom=0
        if shot=='result' and n>4:
            zoom=ease((p-.48)/.52)
        elif shot=='detail':
            zoom=ease(p/.93)
        elif shot=='payoff':
            zoom=1
        # A signed difference projects to the same two endpoints as the original count.
        half=abs(1-n/ratio)
        r=284*((max(1,118/(284*half)))**zoom)
        # Ease back by a fixed fraction of the displayed gap, independent of magnification.
        if shot=='payoff':
            r*=1-.16*ease(p)
        # Interpolate the focal point, never the offset of a growing sphere.
        focus=1 if shot=='payoff' else zoom
        midpoint=(1-focus)*(58+284*(1+n/ratio))+focus*342
        left=midpoint-r*(1+n/ratio)
        y-=zoom*19
    return left,y,r


@lru_cache(maxsize=19)
def shade(level):
    return Image.new('L',(W,H),level*6)


def gap(im,x1,x2,y,zoom=False,age=1):
    pen=ImageDraw.Draw(im)
    c=GOLD if x1<x2 else '#ffac67'
    lo,hi=sorted((x1,x2))
    h=61 if zoom else 32
    top=y-4
    for x in (lo,hi):
        pen.line((x,top-h,x,top+h),fill='#161622',width=8)
        pen.line((x,top-h,x,top+h),fill=c,width=4)
        flare(im,x,top,88,c)
    pen.line((lo,top,hi,top),fill='#111827',width=9)
    pen.line((lo,top,hi,top),fill=c,width=4)
    if hi-lo>56:
        for a,direction in ((lo,1),(hi,-1)):
            pen.polygon(((a,top),(a+direction*15,top-10),(a+direction*15,top+10)),fill=c)
        if zoom:
            for step in range(1,10):
                px=lo+(hi-lo)*step/10
                height=19 if step==5 else 8
                pen.line((px,top-height,px,top-1),fill=c,width=3)
            pulse=lo+((age*1.25)%1)*(hi-lo)
            flare(im,pulse,top,77,WHITE)


def lineup(im,name,ratio,n,shot,p,t,number,age):
    left,y,r=geometry(ratio,n,shot,p)
    unit=2*r/ratio
    right=left+2*r
    end=left+number*unit
    zoom=clamp((r-284)/280) if shot in ('result','detail','payoff') else 0
    # A warm limb light keeps the endpoint visible when the camera closes in.
    world(im,name,left+r,y,r,t,.55-.03*sin(t)-zoom*.53)
    if zoom>.01:
        im.paste((4,10,22),(0,0,W,H),shade(round(zoom*18)))
    pen=ImageDraw.Draw(im)
    if not zoom:
        for y0 in (y-1,y+1):
            pen.line((left,y0,min(700,right),y0),fill='#3b4e5c',width=2)
        for k in range(round(left),min(W,round(right)),13):
            pen.line((k,y,k+5,y),fill=WHITE,width=2)
    for k in range(1,number+1):
        cx=left+(k-.5)*unit
        if cx+unit*.6<0 or cx-unit*.6>W:
            continue
        if shot=='batch' and age is not None and k>number-(n-1)//2:
            a=ease((age+2)/6)
        else:
            a=1 if k!=number or age is None else ease((age+2)/6)
        cy=y-24*(1-a)
        size=unit*.5
        if k==number and age is not None and age<10:
            flare(im,cx,cy,212,'#ffda82')
            pen.ellipse((cx-size-4,cy-size-4,cx+size+4,cy+size+4),outline=GOLD,width=3)
        if not zoom:
            dot(pen,cx,cy,size*a+.9,'#112340')
        home(im,cx,cy,size*a,t,-.42-.08*sin(k))
    if shot=='pause':
        gap(im,end,right,y)
    if shot in ('result','detail','payoff') and number==n:
        if (shot!='result' or age is None or age>=7):
            gap(im,end,right,y,zoom>.24,t)
        if zoom>.2:
            # Trace the actual right-hand limb, which is very dark at grazing angles.
            for start in (-235,62):
                pts=[(left+r+(max(0,r*r-dy*dy))**.5,y+dy)
                     for dy in range(start,start+174,2)]
                pen.line(pts,fill='#efbc6d',width=2)
        if shot=='result' and age is not None and age<13:
            flash(im,end,y-23,(1-age/13)*.68)


def end_text(im,difference,rounded,p,n):
    # Keep the new information onscreen through the audio tail and include texture credit.
    desc=f'{n} భూములు పెట్టినా' if difference>0 else 'నాలుగో భూమి'
    put(im,340,234,desc,52,WHITE,stroke=3)
    put(im,340,622,'దాదాపు',43,WHITE,stroke=3)
    put(im,340,723,f'{rounded:,} km',round(89+9*sin(pi*ease(p*3))),GOLD,True,573,3)
    put(im,340,831,'ఖాళీ మిగులుతుంది' if difference>0 else 'అంచు దాటుతుంది',51,WHITE,stroke=2)
    put(im,339,966,'3D maps adapted from Solar System Scope',20,WHITE,True,572,1)
    put(im,339,998,'solarsystemscope.com/textures   •   CC BY 4.0',19,WHITE,True,572,1)


def width(story,cue,p,t,values,markers,local):
    name=story.slug.split('-')[1].title()
    ratio=values[name]/values['Earth']
    n=round(ratio)
    diff=values[name]-values['Earth']*n
    shot=cue.shot
    warp=sin(pi*p) if shot in ('guess','measure','detail') else 0
    im=backdrop(t,warp)
    number,age=n,None
    if shot=='guess':
        launch(im,name,ratio,p,t)
    elif shot=='measure':
        measure(im,name,ratio,values[name],p,t)
    elif shot=='earth':
        earth_closeup(im,values['Earth'],p,t)
    elif shot in GROUPS or shot in ('batch','pause','result','detail','payoff'):
        if shot in GROUPS or shot in ('batch','result'):
            number,age=visible(markers,local)
        elif shot=='pause':
            number=n-1
        lineup(im,name,ratio,n,shot,p,t,number,age)
    else:
        raise ValueError('Unsupported comparison')
    mask=vignette()
    im.paste(mask,(0,0),mask)
    imprint(im,ICE)
    if shot=='batch':
        size=(n-1)//2
        label=str(size) if number<=size else f'{size} + {size} = {n-1}'
        if number:
            put(im,337,916,label,82,GOLD,True,560,4)
            put(im,338,1012,'భూములు',46,WHITE,stroke=2)
    elif shot in GROUPS:
        if number>0:
            amp=0 if age is None else exp(-age*.22)
            put(im,337,928,str(number),int(138+18*amp),GOLD,True,340,4)
            put(im,338,1033,'భూమి' if number==1 else 'భూములు',41,WHITE,stroke=2)
    elif shot=='payoff':
        end_text(im,diff,round(abs(diff)/100)*100,p,n)
    elif shot=='result' and number<n:
        put(im,337,930,'ఇంకా చోటుందే!',62,ICE,stroke=2)
    else:
        if shot=='result' and n==11 and p>.54:
            put(im,340,222,'ఇక్కడ చూడండి',43,GOLD,stroke=3)
        if shot=='measure' and name=='Saturn':
            put(im,340,250,'శని గ్రహం',44,GOLD,stroke=2)
        caption(im,cue,p,GOLD if shot in ('guess','result') else ICE)
    return im
