"""Vertical safe areas and a single editable Telugu caption layer."""
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features
import numpy as np

W,H = 720,1280
INK='#08111f'
WHITE='#fffaf1'
GOLD='#ffdf70'
ICE='#8fffee'
ORANGE='#ff7445'
BASE=Path('/usr/share/fonts/truetype')
if not features.check('raqm'):
    raise RuntimeError('Telugu subtitles require complex text layout')


def clamp(v):
    return max(0.,min(v,1.))


def ease(v):
    t=clamp(v)
    return t*t*(3-2*t)


def move(a,b,v):
    return a+(b-a)*ease(v)


def dot(d,x,y,r,fill):
    d.ellipse((x-r,y-r,x+r,y+r),fill=fill)


def box(d,x,y,w,h,r,fill):
    b=(round(x-w/2),round(y-h/2),round(x+w/2),round(y+h/2))
    r=min(round(r),(min(b[2]-b[0],b[3]-b[1])-3)//2)
    if r<=0:
        d.rectangle(b,fill=fill)
    else:
        d.rounded_rectangle(b,r,fill=fill)


def paste(im,layer,x,y):
    im.paste(layer,(round(x-layer.width/2),round(y-layer.height/2)),layer)


@lru_cache(maxsize=128)
def font(size,latin=False):
    path='dejavu/DejaVuSans-Bold.ttf' if latin else 'noto/NotoSansTelugu-Bold.ttf'
    return ImageFont.truetype(str(BASE/path),size)


@lru_cache(maxsize=640)
def word(s,size,fill,latin,stroke):
    f=font(size,latin)
    b=f.getbbox(s,stroke_width=stroke)
    img=Image.new('RGBA',(b[2]-b[0]+6,b[3]-b[1]+6))
    ImageDraw.Draw(img).text((3-b[0],3-b[1]),s,fill=fill,font=f,stroke_width=stroke,stroke_fill='#050d18')
    return img


def put(im,x,y,s,size,fill=WHITE,latin=False,limit=625,stroke=0):
    while size>=18:
        layer=word(s,size,fill,latin,stroke)
        if layer.width<=limit:
            paste(im,layer,x,y)
            return
        size-=2
    raise ValueError('Text too wide: '+s)


@lru_cache(maxsize=128)
def wrap(s):
    items=s.split()
    for size in range(72,43,-2):
        f=font(size)
        for split in range(len(items),0,-1):
            lines=[' '.join(items[:split]),' '.join(items[split:])]
            if all(f.getlength(line)<571 for line in lines):
                if not lines[1]:
                    return size,lines[:1]
                if len(items)>=3 and size>65 and f.getlength(s)<628:
                    continue
                return size,lines
    raise ValueError('Split caption: '+s)


@lru_cache(maxsize=1)
def vignette():
    yy,xx=np.ogrid[0:H,0:W]
    alpha=(np.clip((yy-713)/333,0,1)**1.46*233+np.maximum(0,1-yy/267)**2*168+
        25*((xx-350)/350)**4).clip(0,252)
    v=Image.new('RGBA',(W,H),'#030914')
    v.putalpha(Image.fromarray(alpha.astype('uint8')))
    return v


def caption(im,cue,p,accent):
    size,lines=wrap(cue.caption)
    for i,s in enumerate(lines):
        color=WHITE if i==0 and len(lines)>1 else accent
        y=939+(i-(len(lines)-1)*.5)*(size+22)+8*(1-ease(p*8))
        layer=word(s,size,color,False,2)
        if layer.width>602 or y+layer.height/2>1056:
            raise ValueError("Unsafe caption bounds for "+s)
        paste(im,layer,337,y)


def imprint(im,accent):
    d=ImageDraw.Draw(im)
    x,y=64,107
    for row,w in enumerate([40,28,15]):
        k=x-12-row*2
        d.polygon([(k,y+row*11),(k+w,y+row*11),(k+w-5,y+8+row*11),(k-5,y+8+row*11)],fill=accent)
    put(im,170,122,'FACTVERSE',24,WHITE,True,stroke=2)
    put(im,294,121,'తెలుగు',23,accent,stroke=2)


@lru_cache(maxsize=64)
def light(size,rgb):
    y,x=np.ogrid[-1:1:complex(size),-1:1:complex(size)]
    layer=Image.new('RGBA',(size,size),rgb)
    f=np.clip(1-np.sqrt(y*y+x*x),0,1)
    layer.putalpha(Image.fromarray((225*f**3).astype('uint8')))
    return layer


def flare(im,x,y,size,colour):
    paste(im,light(size,colour),x,y)


def endcard(im,p,accent,credit):
    d=ImageDraw.Draw(im)
    put(im,340,715,'FACTVERSE',63,WHITE,True)
    y=829+round(25*(1-ease(p*6)))
    box(d,340,y,493,105,44,accent)
    d.polygon([(135,y-23),(135,y+23),(170,y)],fill=INK)
    put(im,368,y,'సబ్‌స్క్రైబ్ చేయండి',44,INK,False,350)
    if credit:
        put(im,335,965,'3D maps adapted from Solar System Scope',21,WHITE,True,565)
        put(im,335,1002,'solarsystemscope.com/textures   •   CC BY 4.0',20,WHITE,True,560)
