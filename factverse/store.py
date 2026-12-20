"""Boutique, register, bill and price-tag sequences. All prices are illustrative."""
from functools import lru_cache
from math import sin,cos,pi
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from design import W,H,INK,WHITE,GOLD,ORANGE,dot,move,clamp,ease,box,paste,put,flare

RED='#df4138'
NAVY='#172538'
TEAL='#006560'
PAPER='#fff4d8'


@lru_cache(maxsize=2)
def setpiece(counter):
    rng=np.random.default_rng(62)
    y,x=np.mgrid[:H+72,:W+110]
    light=np.exp(-((x-387)/419)**2-((y-476)/564)**2)
    if counter:
        base=np.array([37,18,27])+light[...,None]*[123,54,25]
        streak=np.sin(x*.39+1.5*np.sin(y*.006)+6*np.sin(.05*x))
        base+=streak[...,None]*[4,2,1]
        base[:,::148]*=.7
    else:
        base=np.array([28,18,29])+light[...,None]*[200,110,61]
    im=Image.fromarray((base+rng.normal(0,2,(H+72,W+110,1))).clip(0,255).astype('uint8'))
    if counter:
        return im
    d=ImageDraw.Draw(im)
    # Shelves, spots and hanging clothes are behind the two choices.
    for i in range(14):
        t=i*66
        box(d,t,567,18,808,6,'#75493b')
    for i in range(4):
        y=247+i*197
        box(d,410,y,940,21,4,'#321c1c')
        box(d,410,y+15,940,7,2,'#ffd384')
        for j in range(17):
            if i==0:
                continue
            col=rng.choice(['#574529','#ae453e','#1c3949','#ab7157','#e6b88b','#4e3632'])
            box(d,50*j,y-87,50,146,22,col)
    for j in range(5):
        x=112+j*153
        d.line((x,0,x,202),fill='#3a2930',width=7)
        dot(d,x,209,27,'#fff1ba')
        flare(im,x,209,255,'#ffba62')
        dot(d,x,209,17,WHITE)
    return im.filter(ImageFilter.GaussianBlur(17))


@lru_cache(maxsize=1)
def prop():
    with Image.open(Path(__file__).with_name('tee.webp')) as im:
        return im.convert('RGBA')


@lru_cache(maxsize=45)
def tee(size):
    img=prop().resize((size,size),Image.Resampling.LANCZOS)
    shadow=Image.new('RGBA',img.size,'#120912')
    shadow.putalpha(img.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda a:a*.52))
    return img,shadow


def hanger(im,x,y,w,tilt=0):
    d=ImageDraw.Draw(im)
    b=y-w*.45
    d.arc((x-22,b-71,x+22,b-27),135,454,fill='#fff6d6',width=6)
    d.line((x,b-27,x,b+13),fill=WHITE,width=6)
    d.line((x-w*.39,b+.17*w,x,b,x+w*.39,b+.17*w),fill='#ae5828',width=20,joint='curve')
    d.line((x-w*.39,b+.17*w,x,b,x+w*.39,b+.17*w),fill='#e29651',width=13,joint='curve')
    image,shadow=tee(2*round(w/2))
    paste(im,shadow,x+6,y+15)
    paste(im,image,x,y)


def sticker(im,x,y,second,tilt,amount='₹999',old=1):
    tile=Image.new('RGBA',(272,163))
    d=ImageDraw.Draw(tile)
    box(d,136,84,262,148,20,'#431f16')
    box(d,136,78,262,148,20,GOLD if second else PAPER)
    if second and old>0:
        put(tile,136,42,'₹2,000',38,NAVY,True)
        d.line((53,57,53+165*old,57-30*old),fill=RED,width=6)
    put(tile,136,102 if second else 79,amount,65,INK,True)
    paste(im,tile.rotate(tilt,Image.Resampling.BICUBIC,expand=True),x,y)


def rail(im,y):
    d=ImageDraw.Draw(im)
    for k,c in enumerate(('#644235','#ecbc8c','#ffefd8','#b77549','#734632')):
        d.rectangle((0,y+4*k,W,y+4*k+3),fill=c)


def receipt(im,p,final,t):
    d=ImageDraw.Draw(im)
    # Register opening and a paper strip that feeds down through the slot.
    box(d,344,309,615,223,45,'#0a0d15')
    box(d,344,295,615,209,45,'#243042')
    box(d,344,246,485,59,17,'#091e23')
    put(im,344,246,'FACTVERSE    /    CHECKOUT',23,'#92f7cd',True)
    box(d,344,333,535,62,20,'#070c16')
    sheet=Image.new('RGBA',(490,534))
    pen=ImageDraw.Draw(sheet)
    pen.rectangle((0,0,489,514),fill=PAPER)
    for i in range(0,490,20):
        pen.polygon([(i,512),(i+10,526),(i+20,512)],fill=PAPER)
    put(sheet,245,53,'బిల్లు',46,NAVY)
    for y in [110,352]:
        for i in range(24,462,19):
            pen.line((i,y,i+9,y),fill='#aa9780',width=3)
    for i in (0,1):
        y=174+108*i
        put(sheet,99,y,'షర్టు '+str(i+1),37,NAVY)
        put(sheet,351,y,'₹999' if final else '₹ ?',56,TEAL,True)
    if final:
        box(pen,245,226,59,46,10,TEAL)
        put(sheet,245,225,'=',36,WHITE,True)
    rng=np.random.default_rng(99)
    for i in range(39,454,7):
        pen.rectangle((i,384,i+int(rng.integers(1,6)),454),fill=NAVY)
    put(sheet,245,481,'01    /    02',22,NAVY,True)
    h=round(534*(.61+.39*ease(p*1.4))) if not final else 534
    im.paste(sheet.crop((0,0,490,h)),(99,330))
    if not final:
        k=round(405+220*ease(p*1.18))
        d.line((64,k,623,k),fill='#ff4642',width=5)
        flare(im,move(84,575,p),k,180,'#ff6043')
    else:
        k=round(449+102*ease(1.8*p))
        box(d,541,k,8,81,4,'#29a37d')
        for i in range(14):
            z=clamp(.08+(p-.18)*1.6)
            x=341+(-1)**i*(234+z*(58+i*3))
            y=490+z*(-480+i*42)+350*z*z
            if z>0:
                d.line((x,y,x+10*cos(21*p+i),y+11*sin(21*p+i)),fill=[GOLD,WHITE,ORANGE][i%3],width=7)


def tag(im,p,t,shot):
    d=ImageDraw.Draw(im)
    hanger(im,119,493,594)
    tile=Image.new('RGBA',(438,540))
    ink=ImageDraw.Draw(tile)
    boundary=[(0,78),(94,2),(337,2),(437,78),(437,522),(420,539),(18,539),(0,522)]
    ink.polygon(boundary,fill=GOLD)
    dot(ink,219,48,23,'#f8f1da')
    dot(ink,219,48,14,'#6a3721')
    put(tile,218,109,'పాత ధర',35,NAVY)
    put(tile,218,193,'₹2,000',91,INK,True,390)
    progress=ease((p-.055)*2.15) if shot=='tag' else 1
    ink.line((38,231,38+361*progress,231-71*progress),fill=RED,width=15)
    for i in range(15,415,22):
        ink.line((i,275,i+11,275),fill='#ab653a',width=4)
    box(ink,218,388,387,166,25,NAVY)
    if shot in ('compare','name'):
        put(tile,218,390,'₹999',110,PAPER,True)
    else:
        put(tile,218,390,'₹ ?',95,PAPER,True)
    for i in range(52,390,8):
        ink.line((i,488,i,518),fill='#82532c',width=2+(i%5))
    x=370+22*sin(2*t)
    y=550+12*cos(2*t)
    angle=.075*sin(t*2)-.043
    d.line((100,223,x-221*sin(angle),y-221*cos(angle)),fill=PAPER,width=6)
    paste(im,tile.rotate(angle*180/pi,Image.Resampling.BICUBIC,expand=True),x,y)
    if shot=='compare':
        k=ease(.5-.5*cos(2*pi*p))
        flare(im,x+149,y-79+190*k,135,'#fff3da')


def shop(shot,p,t):
    counter=shot in ('scan','same','name','subscribe')
    x,y=round(55+27*sin(.83*t)),round(34+19*cos(.63*t))
    im=setpiece(counter).crop((x,y,x+W,y+H))
    d=ImageDraw.Draw(im)
    if shot in ('choice','offer','ask'):
        rail(im,236)
        for i,cx in enumerate([179,515]):
            q=ease(p*5) if shot=='choice' else 1
            focus=1 if i==1 and shot=='offer' else 0
            k=18*sin(t*3+i*2)
            px=cx+(1-q)*(-32 if i==0 else 32)
            if focus:
                flare(im,px,438,555,'#ff9628')
            hanger(im,px,453,315+22*focus)
            sticker(im,px,735+k*.54,i==1 and shot!='ask',k*.22)
        if shot=='offer':
            u=598-27*ease(p*3)
            d.polygon([(484,u),(551,u),(518,u+45)],fill=GOLD)
    elif shot in ('scan','same'):
        receipt(im,p,shot=='same',t)
    elif shot=='anchor':
        rail(im,207)
        hanger(im,339,529,554)
        sticker(im,439+45*sin(t*2),638,True,-10+9*sin(t*2))
        radius=99+17*sin(pi*p)
        x=439+45*sin(t*2)
        d.ellipse((x-radius,597-radius,x+radius,597+radius),outline=WHITE,width=7)
        d.line((x+.73*radius,597+.73*radius,x+1.25*radius,597+1.25*radius),fill=WHITE,width=17)
    elif shot in ('tag','compare'):
        tag(im,p,t,shot)
    elif shot=='name':
        # A reference price stays fixed, the offer swings into place next to it.
        for i,x in enumerate([187,491]):
            cy=464+61*sin(.8*pi*p+i*pi)
            d.line((344,240,x,cy-54),fill=PAPER,width=6)
            sticker(im,x,cy,False,7-14*i,['₹2,000','₹999'][i])
        dot(d,344,239,21,GOLD)
        dot(d,344,239,10,NAVY)
        box(d,340,747,326,106,19,NAVY)
        put(im,340,747,'ధరల పోలిక',43,PAPER)
    elif shot=='subscribe':
        box(d,335,430,377,393,36,'#6c351e')
        box(d,335,418,377,393,36,'#e8b975')
        box(d,335,418,341,357,28,PAPER)
        paste(im,tee(294)[0],338,413+9*sin(pi*p))
    else:
        raise ValueError('Unsupported shop shot')
    return im
