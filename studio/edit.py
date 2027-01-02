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

# Distinct scene keys separate a question from its answer. The delay starts
# after the final word, even when the voice provider changes reading speed.
QUESTIONS={
    ('mill','quiz'):('ఐదు','యాభై',1,'answer'),
    ('float','guess'):('వస్తాయి','ఆగుతాయి',1,'answer'),
    ('siphon','quiz'):('పెరుగుతుంది','తగ్గుతుంది',1,'slow'),
    ('siphon','question'):('మిగులుతాయి','ఖాళీ అవుతుంది',0,'left'),
}
THINK=44
def performance(samples):
    # Remove only the middle of long, quiet breaths. Keep 140 ms at each edge
    # and never trim either end of a recording. The quiz delay is added later.
    window=RATE//100
    bins=samples[:len(samples)//window*window].reshape(-1,window)
    silent=np.max(np.abs(bins),axis=1)<.008
    gaps=np.flatnonzero(np.diff(np.r_[False,silent,False])).reshape(-1,2)
    pieces=[]
    left=0
    for a,b in gaps:
        if a==0 or b==len(silent) or b-a<=41:continue
        pieces.append(samples[left:(a+14)*window])
        left=(b-14)*window
    pieces.append(samples[left:])
    audio=np.concatenate(pieces)
    if len(audio)<RATE*2.25:return audio
    # Use a short safety tail in the tempo filter, retaining the entire last syllable.
    source=np.pad(audio,(0,round(.105*RATE))).astype('<f4')
    out=sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(RATE),'-ac','1',
        '-i','-','-af','atempo=1.065','-f','f32le','-'],input=source.tobytes())
    result=np.frombuffer(out,'<f4').astype(float)
    stop=np.flatnonzero(abs(result)>.006)[-1]+1
    if stop<.72*len(audio):raise ValueError('Speech unexpectedly short')
    return result[:stop+round(.08*RATE)]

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
        x=performance(x)
        end=key=='reveal'
        x=x*min(.116/level,.83/max(abs(x)),3)
        lead=1800 if i==0 else 0
        pause=.72 if end else (.15 if beat['caption'].endswith('?') else .062)
        if (story['id'],key) in QUESTIONS:
            pause=THINK/FPS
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
    if beat['speaker']=='guest':
        tag=story['guest']['name']
        tag_color='#74f2e1' if story['id'] in ('float','mill') else '#ffce5c'
        d.rounded_rectangle((269,858,413,907),24,fill=tag_color,outline='#0e243c',width=3)
        text_at(d,(341,883),tag,31,'#142638',122)
    if story['id']=='mill':
        note={
          'load':('1,000 kg',False),'mass':('~ 300 kg',False),
          'wet':('సగం నీళ్లే!',True),'rotor':('టర్బైన్',True),
          'power':('జనరేటర్',True),'heat':('వేడి ఆవిరి',True),
          'pressure':('తక్కువ ఒత్తిడి',True),'spin':('సెంట్రిఫ్యూజ్',True)
        }.get(beat['key'])
        if note:
            # Above the apparatus, outside both the captions and any prediction.
            w=round(font(33,note[1]).getlength(note[0])/2)+26
            d.rounded_rectangle((351-w,190,351+w,256),radius=20,fill='#102637',outline='#79edd7',width=3)
            text_at(d,(351,224),note[0],33,'#fff4b0',2*w-16,note[1])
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

@lru_cache(None)
def choices(name,key):
    test=QUESTIONS.get((name,key))
    solved=False
    if not test:
        test=next((v for (n,k),v in QUESTIONS.items() if n==name and v[3]==key),None)
        if not test:return None
        solved=True
    patch=Image.new('RGBA',(658,91))
    d=ImageDraw.Draw(patch)
    for i in (0,1):
        left=i*353
        won=solved and i==test[2]
        if solved and not won:continue
        if won:left=177
        d.rounded_rectangle((left+1,7,left+303,88),radius=35,fill='#08192b')
        d.rounded_rectangle((left+1,2,left+303,82),radius=35,outline='#0e2031',width=4,
                            fill='#63f4c5' if won else '#ffdb5e' if i==0 else '#fff7e4')
        d.ellipse((left+14,16,left+65,68),fill='#0e2439')
        if won:
            d.line([(left+26,42),(left+37,54),(left+53,31)],width=6,fill='#65ffcc')
        else:text_at(d,(left+39,42),'AB'[i],29,WHITE,40,te=False)
        text_at(d,(left+175,42),test[i],36,'#102739',215)
    return patch,solved

def poll(frame,name,key,age,length):
    result=choices(name,key)
    if not result:return
    layer,solved=result
    if (solved and age<13) or (not solved and age<length-THINK-32):return
    frame.paste(layer,(18,178),layer.getchannel('A'))
    if solved or length-age>THINK:return
    # Leave both the animation and captions visible throughout the pause.
    d=ImageDraw.Draw(frame)
    d.ellipse((310,184,379,255),fill='#0e2439')
    f=(length-age)/THINK
    d.arc((314,188,375,250),-90,-90+360*f,fill='#50ffe1',width=5)
    text_at(d,(345,219),str(min(2,int(f*2)+1)),32,WHITE,49,te=False)

def articulation(spans,voice):
    energy=np.sqrt(np.mean(voice.reshape((-1,N))**2,axis=1))
    track=np.zeros_like(energy)
    for cue,a,b in spans:
        if cue.speaker=='guest':
            x=np.clip((energy[a:b]-.012)/.13,0,1)
            track[a:b]=np.convolve(x,[.18,.64,.18],'same')
    return track

def backing(voice,spans):
    score=BASE/'chase.opus'
    if digest(score)!='5985dd65eb26fb6038f7e8d2d1f7e2b475c69673f5ca1e78c09747763fe571f1':
        raise ValueError('Changed backing track')
    raw=sp.check_output(['ffmpeg','-v','error','-i',str(score),'-ar',str(RATE),'-ac','1','-f','f32le','-'])
    loop=np.frombuffer(raw,'<f4').astype(float)
    if abs(len(loop)/RATE-24)>.1:raise ValueError('Music duration')
    loop*=.014/np.sqrt(np.mean(loop**2))
    loop[:400]*=np.linspace(0,1,400)
    loop[-1400:]*=np.linspace(1,0,1400)
    # Start each chapter at a musical phrase. Leave the interior cutaway
    # quieter and let the natural water sound carry the demonstrations.
    bed=np.zeros(len(voice))
    for j,(level,offset) in enumerate([(1,0),(.61,8),(.31,4),(.69,0),(.84,16),(.93,8)]):
        shots=[(a*N,b*N) for cue,a,b in spans if cue.section==j]
        a,b=shots[0][0],shots[-1][-1]
        n=b-a
        tail=np.arange(n)
        bed[a:b]=loop[(tail+offset*RATE)%len(loop)]*level*np.minimum(1,tail/2400)*np.minimum(1,(n-tail)/11000)
    loud=np.sqrt(np.mean(voice.reshape((-1,N))**2,axis=1))
    duck=np.convolve(np.clip(loud/.038,0,1),np.ones(7)/7,'same')
    bed*=np.interp(np.arange(len(bed)),np.arange(len(duck))*N,1-.38*duck)
    return bed

def foley(voice,spans,flow,name):
    # Turbulence envelope and falling drops are tied to the rendered stream.
    # The score is mixed separately under the dialogue.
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
    if name=='mill':
        # Keep splashes only during the juice, water and evaporation shots.
        # Use the rotor speed and the roller grooves for machinery rhythm.
        for cue,a,b in spans:
            first=a*N
            n=(b-a)*N
            t=np.arange(n)/RATE
            sig=out[first:first+n]
            if cue.key not in ('fork','join','answer','boiling','separate','double','next','syrup','seed','grow'):
                sig*=.12
            local=rng.normal(0,.029,n)
            motor=np.convolve(local,np.hanning(52)/26,'same')
            if cue.key in ('rolls','fork','follow','join','mill'):
                sig+=motor*.87
                for j in range(0,n,round(RATE*np.pi/18)):
                    f=t[:min(2100,n-j)]
                    sig[j:j+len(f)]+=(np.sin(1090*f)*.023+rng.normal(0,.024,len(f)))*np.exp(-68*f)
            if cue.key in ('fuel','inside','steam'):
                sig+=motor*1.2+local*.113
                for j in rng.integers(0,n-510,round(9*n/RATE)):
                    sig[j:j+510]+=rng.normal(0,.024,510)*np.exp(-182*t[:510])
            if cue.key in ('rotor','shaft','power','motor','return','heat','spin','sugar'):
                rate=2.85*32 if cue.key in ('spin','sugar') else 3.62*15
                sig+=motor+.0051*np.sin(t*1150+.09*np.sin(t*rate))+.0027*np.sin(t*566)
                sig+=local*(.055+.021*np.cos(t*rate))
            if cue.key in ('tease','spoon'):
                j=round(n*.54)
                for f in (12800,18300,9700):
                    dt=t[:min(7900,n-j)]
                    sig[j:j+len(dt)]+=.019*np.sin(dt*f)*np.exp(-22*dt)
            sig*=np.minimum(1,t*23)*np.minimum(1,(t[-1]-t)*14)
    out+=backing(voice,spans)
    for cue,a,b in spans:
        if (name,cue.key) in QUESTIONS:
            start=(b-THINK)*N
            out[start:b*N]*=np.linspace(1,.32,b*N-start)
            for beat in (0,THINK//2):
                t=np.arange(2400)/RATE
                add(start+beat*N,(np.sin(8200*t)+rng.normal(0,.55,len(t)))*np.exp(-75*t)*.055)
        if cue.key in ('answer','left','slow'):
            t=np.arange(2700)/RATE
            add(a*N+13*N,np.sin(2*np.pi*(600+2300*t)*t)*np.exp(-32*t)*np.minimum(1,250*t)*.052)
        if (name=='float' and cue.key in ('problem','overflow','free')) or (name=='mill' and cue.key in ('follow','next','grow')):
            for k in range(5):
                t=np.arange(3400)/RATE
                flap=np.convolve(rng.normal(0,.063,len(t)),np.hanning(16)/8,'same')*np.sin(np.pi*t/t[-1])**2
                add(a*N+2500+k*4600,flap)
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
    story,spans,group,root,width,face=args
    raw=width*width*16//9*3
    fields=[(i,j) for i in group for j in range(spans[i][1],spans[i][2])]
    data=''.join(f'{i} {(j-spans[i][1])/max(1,spans[i][2]-spans[i][1]-1):.8f} {j/FPS:.7f} {face[j]:.6f}\n' for i,j in fields)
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
                poll(img,story["id"],cue.key,j-a,b-a)
                encoder.stdin.write(img.tobytes())
                if j==(a+b)//2:
                    img.save(root/(str(i)+'.png'))
            encoder.stdin.close()
            if camera.wait() or encoder.wait(): raise ValueError('Render failed')
    return output,flow

def render(story,spans,voice,folder,tmp,width):
    jobs=min(5,max(1,int(os.environ.get('STUDIO_WORKERS','3'))))
    groups=[list(range(i,min(i+5,len(spans)))) for i in range(0,len(spans),5)]
    face=articulation(spans,voice)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        parts=list(pool.map(render_part,[(story,spans,g,tmp,width,face) for g in groups]))
    flow=np.concatenate([p[1] for p in parts])
    if len(flow)*N!=len(voice):raise ValueError('Bad timeline')
    track=foley(voice,spans,flow,story["id"])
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
