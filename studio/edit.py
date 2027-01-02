"""Shared voice clock, caption layout, Foley and validation for vertical explainers."""
import argparse
import json
import os
import struct
import subprocess as sp
import sys
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace
import numpy as np
from PIL import Image,ImageDraw,ImageFont,features
from voice import BASE,load_story,digest,fingerprint,write,RATE
from ending_audio import verify_voice

FPS=24
N=RATE//FPS
W,H=720,1280
FONTS=Path('/usr/share/fonts/truetype')
ACCENT='#ffda56'
WHITE='#fffef6'
DARK='#102535'

def timeline(story,takes):
    meta=json.loads((takes/'takes.json').read_text())
    if fingerprint(story)!=meta['script']:raise ValueError('Record this edition again')
    spans=[]
    parts=[]
    first=0
    for i,beat in enumerate(story['beats']):
        key=beat['key']
        wav=takes/(key+'.wav')
        if digest(wav)!=meta['parts'][key]:raise ValueError('Wrong narration for '+key)
        with wave.open(str(wav),'rb') as f:
            if f.getparams()[:3]!=(1,2,RATE):raise ValueError('Expected mono PCM')
            x=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)/32768
        level=np.sqrt(x@x/len(x))
        if not .009<level<.38 or not .75*RATE<len(x)<7.5*RATE:raise ValueError('Bad recording '+key)
        end=key=='reveal'
        x=x*min(.116/level,.83/max(abs(x)),3)
        lead=1800 if i==0 else 0
        pause=.69 if end else (.47 if key in ('guess','quiz','mystery') else .155 if beat['caption'].endswith('?') else .084)
        off=int(np.ceil((len(x)+lead+pause*RATE)/N))
        y=np.pad(x,(lead,off*N-lead-len(x)))
        parts.append(y)
        spans.append((SimpleNamespace(shot=key,**beat),first,first+off))
        first+=off
    if not 90*FPS<=first<180*FPS: raise ValueError('Episode outside 90–180 s')
    return spans,np.concatenate(parts)

def stamp(frame):
    ms=round(frame*1000/FPS)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'

def srt(spans):
    return ''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n'+beat.caption.replace('|','\n')+'\n\n'
                   for i,(beat,a,b) in enumerate(spans))

@lru_cache(None)
def font(size,te=True):
    if not features.check('raqm'):raise RuntimeError('Shaping unavailable')
    return ImageFont.truetype(str(FONTS/('noto/NotoSansTelugu-Bold.ttf' if te else 'dejavu/DejaVuSans-Bold.ttf')),size)

def text_at(d,center,line,size,fill,max_width,te=True,stroke=0):
    while size>=18:
        f=font(size,te)
        l,t,r,b=d.textbbox((0,0),line,font=f,stroke_width=stroke)
        if r-l<max_width:break
        size-=1
    else: raise ValueError('Caption too long')
    x,y=center
    xy=(round(x-(r+l)*.5),round(y-(t+b)*.5))
    if y>900 and (size<31 or b-t>79):raise ValueError('Subtitle legibility')
    d.text(xy,line,fill,font=f,stroke_width=stroke,stroke_fill='#071a29')
    return (xy[0]+l,xy[1]+t,xy[0]+r,xy[1]+b)

def graphics(story,i):
    beat=story['beats'][i]
    layer=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(layer)
    for y in range(790,H):
        alpha=int(240*min(1,(y-790)/269)**1.1)
        d.line((0,y,W,y),fill=(6,21,36,alpha))
    # Defined safe areas leave room for the bottom description and side controls.
    d.rounded_rectangle((36,87,292,147),radius=19,fill='#102535')
    for x,y,w in [(54,103,33),(54,115,24),(54,127,13)]:
        d.polygon([(x,y+6),(x+4,y),(x+w,y),(x+w-4,y+6)],fill='#47e2cd')
    text_at(d,(179,117),'FACTVERSE',25,WHITE,177,False)
    label=story['chapters'][beat['section']]
    d.rounded_rectangle((307,87,666,147),radius=19,fill='#102535')
    d.rounded_rectangle((320,97,365,137),radius=12,fill='#52e1ca')
    text_at(d,(342,117),'%02d'%(beat['section']+1),20,DARK,40,False)
    text_at(d,(507,117),label,25,WHITE,267)
    first,second=beat['caption'].split('|')
    rect1=text_at(d,(341,963),first,49,WHITE,625,stroke=3)
    rect2=text_at(d,(341,1040),second,49,ACCENT,625,stroke=3)
    if rect1[3]+2>=rect2[1]: raise ValueError('Lines touch')
    for j in range(len(story['chapters'])):
        left=78+90*j
        d.rounded_rectangle((left,1103,left+79,1109),3,fill='#51ddc6' if j<beat['section'] else '#49606c')
    return layer

def compose(scene,layer,progress):
    # Use the software camera output unaltered behind the top and bottom overlays.
    scene.paste(layer,(0,0),layer.getchannel('A'))
    bar=ImageDraw.Draw(scene)
    j,frac=progress
    start=78+90*j
    bar.rounded_rectangle((start,1103,start+max(5,round(79*frac)),1109),3,fill='#ffda56')
    return scene

def foley(voice,spans,flow):
    # Turbulence envelope and falling drops are tied to the rendered stream.
    # No music, samples or other source recordings.
    rng=np.random.default_rng(77)
    out=np.zeros_like(voice)
    idx=np.arange(len(out))
    env=np.interp(idx,np.arange(len(flow))*N,flow)
    def add(first,x):
        n=min(len(out)-first,len(x))
        if n>0:out[first:first+n]+=x[:n]
    hiss=rng.normal(0,.011,len(out))
    out[:]=env*(np.convolve(hiss,[.17,.24,.22,.19,.13,.05],'same')-.38*np.roll(hiss,3))
    # Irregular, short upward chirps model individual air bubbles in the stream.
    for a in rng.integers(0,len(out),int(len(out)/RATE*39)):
        if env[a]<.04:continue
        t=np.arange(1800)/RATE
        freq=rng.uniform(410,2020)
        pulse=np.sin(np.pi*2*freq*t*(1+1.9*t))*np.exp(-72*t)*np.minimum(t*1200,1)
        add(a,pulse*(rng.uniform(.004,.017)*env[a]))
    for cue,a,b in spans:
        if cue.key in ('roof','inside','quiz','replay','name','back','top','free','position'):
            t=np.arange(8200)/RATE
            noise=rng.normal(0,.045,len(t))
            air=np.convolve(noise,np.hanning(23)/11,'same')*np.sin(np.pi*t/t[-1])**2
            add(max(0,a*N-2900),air)
        if cue.key in ('stop','tap','closed','equal','start','pivot','seal','mouth','bubble','mark','answer','reveal'):
            for delay in (0,650):
                t=np.arange(2100)/RATE
                click=(rng.normal(0,.032,len(t))+np.sin(t*5200)*.024)*np.exp(-t*120)
                add(a*N+delay,click)
    out*=np.minimum(1,idx/1100)*np.minimum(1,(len(out)-1-idx)/10800)
    if np.max(np.abs(voice+out))>.97:raise ValueError('Mix overload')
    return voice+out

def render_part(args):
    story,spans,group,root,width=args
    raw=width*width*16//9*3
    fields=[(i,j) for i in group for j in range(spans[i][1],spans[i][2])]
    data=''.join(f'{i} {(j-spans[i][1])/max(1,spans[i][2]-spans[i][1]-1):.8f} {j/FPS:.7f}\n' for i,j in fields)
    output=root/(str(group[0])+'.mp4')
    flow=[]
    # Use a temporary input file rather than pipes in both directions.
    with tempfile.TemporaryFile() as script:
        script.write(data.encode())
        script.seek(0)
        with sp.Popen([str(BASE/'scene'),story['id'],str(width)],stdin=script,stdout=sp.PIPE) as camera, \
             sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
                       '-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-an','-pix_fmt','yuv420p',
                       '-vcodec','libx264','-preset','veryfast','-crf','16','-threads','2',
                       '-x264-params','keyint=48:scenecut=0',str(output)],stdin=sp.PIPE) as encoder:
            previous=-1
            for i,j in fields:
                if previous!=i:
                    previous=i
                    layer=graphics(story,i)
                    cue,a,b=spans[i]
                    section=cue.section
                    items=[span for span in spans if span[0].section==section]
                    start,end=items[0][1],items[-1][2]
                value=struct.unpack('f',camera.stdout.read(4))[0]
                if not 0<=value<=1.001:raise ValueError('Invalid water level')
                flow.append(value)
                buf=camera.stdout.read(raw)
                if len(buf)!=raw:raise ValueError('Truncated camera output')
                img=Image.frombytes('RGB',(width,width*16//9),buf)
                if width!=W:img=img.resize((W,H),Image.Resampling.LANCZOS)
                compose(img,layer,(section,(j+1-start)/(end-start)))
                encoder.stdin.write(img.tobytes())
                if j==(a+b)//2:
                    img.save(root/(str(i)+'.png'))
            encoder.stdin.close()
            if camera.wait() or encoder.wait(): raise ValueError('Render failed')
    return output,flow

def render(story,spans,voice,folder,tmp,width):
    jobs=min(5,max(1,int(os.environ.get('STUDIO_WORKERS','3'))))
    groups=[list(range(i,min(i+5,len(spans)))) for i in range(0,len(spans),5)]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        parts=list(pool.map(render_part,[(story,spans,g,tmp,width) for g in groups]))
    flow=np.concatenate([p[1] for p in parts])
    if len(flow)*N!=len(voice):raise ValueError('Bad timeline')
    track=foley(voice,spans,flow)
    write(tmp/'mix.wav',track)
    (tmp/'list').write_text(''.join(f"file '{p.name}'\n" for p,_ in parts))
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','1','-i',str(tmp/'list'),'-i',str(tmp/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','112k','-ar','48000',
            '-movflags','+faststart',str(folder/'short.mp4')],check=True)
    (folder/'short.srt').write_text(srt(spans))
    Image.open(tmp/'0.png').save(folder/'cover.jpg',quality=93)
    return flow

def main(name,width=720):
    story=load_story(name)
    folder=Path('work/preview')/name
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'review.json').unlink(missing_ok=True)
    spans,voice=timeline(story,Path('work/takes')/name)
    print(name, len(spans), 'beats', len(voice)/RATE,'s',flush=True)
    with tempfile.TemporaryDirectory() as temp:
        tmp=Path(temp)
        flow=render(story,spans,voice,folder,tmp,width)
        import review
        review.audit(story,folder,spans,voice,flow,tmp)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('episodes',nargs='+')
    parser.add_argument('--width',type=int,default=720)
    args=parser.parse_args()
    for ep in args.episodes:main(ep,args.width)
