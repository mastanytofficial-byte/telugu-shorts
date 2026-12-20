"""Orbit, axial spin and diameter shots use separate geometry."""
from functools import lru_cache
from math import pi,sin,cos
import numpy as np
from PIL import Image, ImageDraw
from planet import globe
from design import W,H,ICE,GOLD,WHITE,INK,put,dot,ease,move,clamp,flare,paste

@lru_cache(maxsize=2)
def sky(warm):
    rng=np.random.default_rng(45 if warm else 49)
    y,x=np.mgrid[:H+140,:W+160]
    a=np.zeros_like(y,dtype=float)
    for scale,gain in ((6,.56),(13,.29),(22,.18),(50,.12),(100,.085),(210,.053),(485,.032)):
        noise=Image.fromarray(rng.normal(0,1,(scale*2,scale)).astype('float32'))
        a+=gain*np.asarray(noise.resize((W+160,H+140),Image.Resampling.BICUBIC))
    trail=np.exp(-((y-.74*x-270+123*np.sin(.0037*y))/234)**2)
    glow=np.exp(-((x-220)/420)**2-((y-533)/410)**2)
    mist=(np.maximum(0,a+.57)**1.55)*trail
    col,fill=([80,42,22],[51,23,26]) if warm else ([30,71,116],[7,33,63])
    sky=[3,6,17]+np.outer(mist,col).reshape(*x.shape,3)+np.outer(glow,fill).reshape(*x.shape,3)
    sky+=np.outer(np.maximum(0,-a)*trail,[28,13,33]).reshape(*x.shape,3)
    bg=Image.fromarray(np.clip(sky+rng.normal(0,1,x.shape)[...,None],0,255).astype('uint8'))
    draw=ImageDraw.Draw(bg)
    for i in range(2900):
        sx,sy=rng.integers(W+160),rng.integers(H+140)
        v=int(rng.choice([54,91,141,201,241],p=[.45,.3,.18,.05,.02]))
        if i%66==0:
            flare(bg,sx,sy,26,'#7cbbfd' if i%3 else '#ffb763')
            dot(draw,sx,sy,1.25,WHITE)
        else:
            draw.point((sx,sy),(v,v,min(v+20,255)))
    return bg


def field(warm,t):
    x=int(31+3*t); y=int(35+t*1.5)
    im=sky(warm).crop((x,y,x+W,y+H))
    d=ImageDraw.Draw(im)
    for i in range(23):
        sx,sy=(i*537-10*t+28)%W,(413*i-6*t+172)%H
        k=.75+.7*sin(i+2*t)
        dot(d,sx,sy,k,'#c6cbe4')
        if k>1.17 and i%3==0:
            d.line((sx-4*k,sy,sx+4*k,sy),fill='#becde3')
            d.line((sx,sy-4*k,sx,sy+4*k),fill='#feecd2')
    return im


@lru_cache(maxsize=1)
def sun():
    y,x=np.mgrid[-1:1:580j,-1:1:580j]
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    rng=np.random.default_rng(8)
    corona=(((np.sin(a*51)+np.sin(a*74))*.031)+1)*np.exp(-np.maximum(r-.29,0)*5.8)
    lum=np.clip(.6+np.sqrt(np.maximum(1-(r/.30)**2,0))*.43+rng.normal(0,.038,x.shape),.43,1)
    pix=np.stack([np.full(x.shape,255),np.where(r<.30,238*lum,92+corona*30),
                  np.where(r<.30,142*lum**2,37*corona),
                  np.where(r<.30,255,238*corona)],axis=-1)
    return Image.fromarray(pix.clip(0,255).astype('uint8'))


def orbit(im,p,t,done=False):
    d=ImageDraw.Draw(im)
    # Follow the planet in at the completion of its orbit.
    zoom=1+(.126*ease(p) if done else 0)
    x,y=344,534-45*(zoom-1)
    size=round(580*zoom)
    paste(im,sun().resize((size,size),Image.Resampling.BILINEAR) if done else sun(),x,y)
    arc=[(x+282*zoom*cos(-pi/2-i*pi/180),y+218*zoom*sin(-pi/2-i*pi/180)) for i in range(361)]
    d.line(arc,fill='#a68c6d',width=2)
    ix=min(360,round(p*388)) if not done else 360
    if ix>0:
        d.line(arc[:ix+1],fill=GOLD,width=5)
    a,b=arc[ix]
    globe(im,'venus',a,b,46*zoom,1+t*.12,phase=.65*cos(-pi/2-ix*pi/180))
    if done:
        put(im,345,822,'ఒక ఏడాది',42,WHITE,stroke=2)
        flare(im,a,b,round(50+175*(1-p))//10*10,'#fdb85e')


def clock(im,amount,r,color,thickness=7,dashed=False):
    d=ImageDraw.Draw(im)
    r0=(342-r,528-r,342+r,528+r)
    if dashed:
        for i in range(0,360,5):
            d.arc(r0,i,i+1,fill='#c6aa85',width=2)
    else:
        d.ellipse(r0,outline='#5c5252',width=3)
    if amount>0:
        d.arc(r0,-90,360*amount-90,fill=color,width=thickness)
    a=2*pi*amount
    pt=342+(r-3)*sin(a),528-(r-3)*cos(a)
    flare(im,*pt,65,'#f5b960')
    dot(d,*pt,9,WHITE)


def venus(shot,p,t):
    im=field(True,t)
    if shot=='planet':
        r=move(825,420,p)
        globe(im,'venus',move(755,482,p),592,r,1.7+.23*p,-.36,move(1.79,1.04,p))
    elif shot in ('puzzle','reveal'):
        if shot=='puzzle':
            r=move(299,223,p)
            clock(im,225/243*ease(p/.94),300,ICE,dashed=True)
            clock(im,ease(p/.94),318,GOLD,4)
        else:
            r=move(223,297,p)
            flare(im,210,393,700,'#ffe4ac')
        globe(im,'venus',342,528,r,1.93+t*.11,-.29,1.04-.32*p)
    elif shot in ('orbit','year'):
        orbit(im,p,t,shot=='year')
    elif shot in ('turn','spin'):
        # Dashed orbit traces the spin phase. Longitudes travel from right to left.
        u=.22*p if shot=='turn' else .22+.78*ease(p/.92)
        clock(im,u,301,GOLD,dashed=True)
        globe(im,'venus',342,528,238,1.3+2*pi*u,-.10,.69)
        d=ImageDraw.Draw(im)
        path=[(342+276*cos(i*pi/180),528+82*sin(i*pi/180)) for i in range(0,181)]
        d.line(path,fill=WHITE,width=4)
        d.polygon([(58,520),(63,552),(90,541)],fill=WHITE)
        if shot=='spin':
            put(im,342,182,'ఒక భ్రమణం',39,WHITE)
    elif shot in ('gap','difference'):
        a=225/243
        q=ease(p*1.35) if shot=='gap' else 1
        clock(im,q,291,GOLD)
        clock(im,a*q,240,ICE)
        globe(im,'venus',342,528,189,1.5+t*.11,-.16,.8)
        d=ImageDraw.Draw(im)
        if shot=='difference':
            d.arc((102,288,582,768),-90+360*(a-1),-90+360*(a-1)*(1-ease(2*p)),fill='#ff8460',width=12)
        put(im,220,198,'225',44,GOLD,True)
        put(im,451,198,'243',44,ICE,True)
        put(im,340,198,'•',30,WHITE,True)
        put(im,340,840,'భూమి రోజుల్లో',34,WHITE)
    elif shot=='subscribe':
        globe(im,'venus',339,408,193,2.1+.36*p,-.29,.70+.4*p)
    else:
        raise ValueError('Unexpected Venus shot')
    return im


def row_times(n, name):
    # Onsets of the spoken one, two, three. Then complete the lineup, no answer label yet.
    starts=[.012,.20,.40] if name!='Saturn' else [.012,.16,.32]
    if n==4:
        return starts+[.84]
    return starts+[float(t) for t in np.linspace(starts[-1]+.115,.9,n-3)]


def line(im,x,y,r,p):
    d=ImageDraw.Draw(im)
    b=x-r+2*r*ease(p)
    d.line((x-r,y,b,y),fill=ICE,width=5)
    for pt in (x-r,b):
        dot(d,pt,y,8,WHITE)
        flare(im,pt,y,72,'#6dbffa')


def width(story,shot,p,t,values):
    im=field(False,t)
    name=story.slug.split('-')[1].title()
    ratio=values[name]/values['Earth']
    n=round(ratio)
    x,y,r=344,520,281
    yaw=-.92-.084*t
    def giant(cx,cy,radius,phase=.75):
        globe(im,name,cx,cy,radius,yaw,.008,phase)
    def earth(cx,cy,radius):
        globe(im,'earth',cx,cy,radius,1.46-.09*t,.18,.46)
    if shot=='guess':
        # Both planets share one pixel scale, even on the tight camera shot.
        small=move(301,122,p)
        edge=move(173,409,p)
        giant(453,edge-small*ratio,small*ratio,1.01)
        earth(move(342,214,p),move(546,654,p),small)
    elif shot=='pullback':
        u=ease(p*1.25)
        r=122*ratio*(1-u)+268*u
        giant(453-105*u,409+302*u-r,r,1.01-.3*u)
        earth(214+130*u,654+135*u,r/ratio)
    elif shot=='earth':
        earth(345,494,move(214,82,p))
        line(im,345,494,move(214,82,p),p*2)
        put(im,341,798,f'{values["Earth"]:,} km',62,WHITE,True)
    elif shot=='subscribe':
        giant(343,402,189+6*p,1.05-.29*p)
        earth(147,558,(189+6*p)/ratio)
    elif shot in ('measure','row','result','scale'):
        if shot=='scale':
            r=move(281,250,p)
            y=move(520,455,p)
        if shot=='result':
            r+=7*sin(pi*p)
        giant(x,y,r)
        if shot=='measure':
            line(im,x,y,r,p*1.4)
            put(im,341,185,f'{values[name]:,} km',52,WHITE,True)
        else:
            if shot=='scale':
                line(im,x,y,r,p*1.6)
            unit=2*r/ratio
            offset=move(0,317,p*1.42) if shot=='scale' else 0
            for i,start in enumerate(row_times(n,name)):
                u=clamp((p-start)/.067) if shot=='row' else 1.
                if u>0:
                    cx=x+(i-(n-1)/2)*unit
                    cy=y+offset-43*(1-ease(u))
                    earth(cx,cy,unit*.5*ease(u))
            if shot=='row' and p<.65:
                count=sum(p>=s for s in row_times(n,name))
                if 0<count<=3:
                    put(im,x,186,str(count),65,ICE,True)
    else:
        raise ValueError('Unsupported comparison shot')
    return im
