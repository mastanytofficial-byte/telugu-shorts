"""Camera moves, star fields and a rotating globe. Position uses pixels, angles use radians."""
import ctypes as ct
from functools import lru_cache
from math import cos, sin, ceil, floor, pi
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from materials import ROOT

@lru_cache(maxsize=1)
def shader():
    fn=ct.CDLL(str(Path(__file__).with_name('globe.so').resolve())).shade
    fn.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int]+[ct.c_float]*6+[ct.c_int]
    fn.restype=None
    return fn


@lru_cache(maxsize=7)
def texture(name):
    def read(s):
        with Image.open(ROOT/(s+'.jpg')) as src:
            if src.size!=(2048,1024):
                raise ValueError('Globe requires 2048 x 1024 maps')
            return np.asarray(src.convert('RGB'),dtype=np.float32)
    if name=='earth':
        base=read('earth_daymap')
        clouds=read('earth_clouds')/255
        rgb=(base*[1.07,1.19,1.40]+[1,8,24])*(1-clouds*.74)+clouds*215
    elif name=='venus':
        base=read('venus_atmosphere')
        rgb=(base-145)*1.25+[181,143,101]
    else:
        base=read(name.lower())
        if name=='Jupiter':
            # Copper and ochre bands retain texture through bright limb passes.
            rgb=(base-146)*[1.18,1.35,1.45]+[152,125,108]
        else:
            rgb=(base-115)*1.13+115
    result=np.ascontiguousarray(rgb.clip(0,255),dtype=np.uint8)
    if result.shape!=(1024,2048,3):
        raise ValueError('Globe requires RGB')
    return result


def globe(im,name,x,y,r,yaw=0,roll=0,phase=.62):
    if r<1:
        return
    left=max(0,floor(x-1.21*r)); top=max(0,floor(y-1.21*r))
    w=min(im.width,ceil(x+1.21*r))-left
    h=min(im.height,ceil(y+1.21*r))-top
    if min(w,h)<=0:
        return
    tile=np.zeros((h,w,4),np.uint8)
    kind={'earth':0,'venus':1,'Uranus':3,'Neptune':3}.get(name,2)
    tex=texture(name)
    shader()(tile.ctypes.data,tex.ctypes.data,w,h,x-left,y-top,r,yaw,roll,phase,kind)
    layer=Image.fromarray(tile)
    im.paste(layer,(left,top),layer)
