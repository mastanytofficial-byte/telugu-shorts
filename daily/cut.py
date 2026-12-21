"""A single clock for narration, readable Telugu text, pictures and music."""
from pathlib import Path
from functools import lru_cache
import json, itertools, subprocess, wave
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageOps
from design import W,H,font,word,paste,imprint,ICE,GOLD,WHITE,ease,put,box,INK
from speech import voice,RATE,write
from render import validate,timestamp,FPS,SAMPLES
from stories import Cue
from footage import ReplaceClip
from explain import diagram,bus_scale

VOICES={'mindblowing':'Sadachbia','psychology':'Achernar','earth_space':'Algieba',
        'animal':'Algieba','money':'Sadachbia','history':'Algieba','human_body':'Achernar',
        'technology':'Algieba','food':'Achernar','ocean':'Sadachbia'}
PACES=(1.105,1.065,1.03,1.08,1.065,1.025)
GAPS=(.17,.11,.22,.095,.20,.68)


def narrate(category,shots,say=voice):
    artist=VOICES[category]
    tracks=[]
    for i,shot in enumerate(shots):
        x=say(shot['line'],artist=artist,pace=PACES[i])
        target=2.22 if i==0 else (4.38 if i==5 else 4.55)
        if len(x)>target*RATE:
            x=say(shot['line'],artist=artist,pace=min(1.17,PACES[i]+.08))
        tracks.append(x)
    return tracks


def timed(shots,tracks):
    if len(shots)!=6 or len(tracks)!=6:
        raise ValueError('Incomplete speech')
    chunks,spans=[],[]
    start=0
    for i,(shot,x) in enumerate(zip(shots,tracks,strict=True)):
        text=shot['line']
        duration=len(x)/RATE
        limit=2.31 if i==0 else (4.45 if i==5 else 4.59)
        if not .64<=duration<=limit or len(text.split())/duration>4.55 or len(text)/duration>22:
            raise ValueError(f'Unnatural pace at shot {i+1}: {duration:.2f}s')
        rms=np.sqrt(np.mean(x*x))
        if not .009<rms<.39 or not np.isfinite(x).all() or np.mean(abs(x)>.998)>.001:
            raise ValueError('Quiet or broken speech')
        lead=round(.044*RATE) if not i else 0
        frames=int(np.ceil((lead+len(x)+GAPS[i]*RATE)/SAMPLES))
        y=x*min(3,.12/rms,.83/np.max(abs(x)))
        chunks.append(np.pad(y,(lead,frames*SAMPLES-len(y)-lead)))
        spans.append((Cue(f'line{i+1}',text,text),start,start+frames))
        start+=frames
    if not 11<=start/FPS<=28:
        raise ValueError('Spoken story too short or too long')
    return spans,np.concatenate(chunks)


def mix(v,spans,category):
    # Original plucked keys and pads. Play a short pickup into each reveal.
    n=len(v)
    backing=np.zeros(n,float)
    scale=1+list(VOICES).index(category)%5
    root=98*2**(scale/12)
    step=.31+.017*scale
    def note(t,f,level,d,attack=.018):
        segment=backing[round(t*RATE):round((t+4*d)*RATE)]
        u=np.arange(len(segment))/RATE
        env=np.minimum(1,u/attack)*np.exp(-u/d)
        segment+=env*level*(np.sin(2*np.pi*f*u)+.13*np.sin(4.012*np.pi*f*u))
    for i,t in enumerate(np.arange(0,n/RATE,step)):
        f=root*(1,.75,.84,1.125)[i//8%4]
        if i%8==0:
            for k in (1.,1.5,2,3):
                note(t,k*f,.019,1.43,.24)
                note(t,k*f+.7,.012,1.3,.37)
        if i%4==0: note(t,f,.035,.19)
        if i%8 in (1,4,6):
            note(t,f*(4,5,6,4,3,2,4.5,6)[i%8],.012,.24)
    for j in (2,5):
        t=spans[j][1]/FPS
        backing[round((t-.27)*RATE):round(t*RATE)]*=np.linspace(1,.07,round(t*RATE)-round((t-.27)*RATE))
        for k in range(3):
            note(t+.078*k,root*(2,3,4)[k],.027,.245)
    hop=RATE//50
    voiced=np.minimum(1,np.sqrt(np.mean(v.reshape(-1,hop)**2,axis=1))/.044)
    duck=1-.64*np.convolve(voiced,np.ones(11)/11,mode='same')
    backing*=np.interp(np.arange(n),np.arange(len(duck))*hop,duck)
    backing*=np.minimum(1,np.arange(n)[::-1]/(.62*RATE))
    backing*=.127*np.linalg.norm(v)/max(1.e-9,np.linalg.norm(backing))
    if not .08*np.linalg.norm(v)<np.linalg.norm(backing)<.16*np.linalg.norm(v):
        raise ValueError('Unbalanced music')
    total=v+backing
    return total*min(1,.90/np.max(abs(total)))


@lru_cache(128)
def layout(text):
    words=text.split()
    for count in (1,2,3):
        for size in range((70 if count<3 else 54),39,-2):
            widths={}
            choices=[]
            for split in itertools.combinations(range(1,len(words)),count-1):
                idx=(0,)+split+(len(words),)
                lines=[' '.join(words[a:b]) for a,b in zip(idx,idx[1:])]
                for s in lines:
                    if s not in widths:
                        widths[s]=font(size).getlength(s)
                sizes=[widths[s] for s in lines]
                if max(sizes)<568:
                    choices.append((max(sizes)-min(sizes),lines))
            if choices and (size>=50 or count==3 or len(words)<=count):
                lines=min(choices)[1]
                layers=[word(s,size,WHITE if i<len(lines)-1 else GOLD,False,2)
                        for i,s in enumerate(lines)]
                if max(l.width for l in layers)>596 or sum(l.height for l in layers)>223:
                    continue
                return layers
    raise ValueError('Caption would be cut off')


@lru_cache(1)
def branding():
    grad=Image.new('RGBA',(W,H),'#040c18')
    y=np.arange(H)
    alpha=np.interp(y,[0,120,250,635,800,880,1050,1280],[190,86,0,0,131,203,246,255])
    grad.putalpha(Image.fromarray(np.repeat(alpha[:,None],W,axis=1).astype('uint8')))
    imprint(grad,ICE)
    return grad


def overlay(im,cue,idx,p):
    im=Image.alpha_composite(im.convert('RGBA'),branding()).convert('RGB')
    d=ImageDraw.Draw(im)
    layers=layout(cue.speech)
    total=sum(l.height+6 for l in layers)-6
    top=round(919-total/2+8*(1-ease(p*8)))
    if top+total>1050:
        raise ValueError('Unsafe text bounds')
    for l in layers:
        paste(im,l,337,top+l.height/2)
        top+=l.height+6
    for j in range(6):
        x=211+j*44
        d.rounded_rectangle((x,1075,x+36,1080),radius=2,fill=ICE if j<idx else '#414c5c')
        if idx==j:
            d.rounded_rectangle((x,1075,x+round(36*p),1080),radius=2,fill=GOLD)
    return im


def stream_clip(path,n):
    # Keep nearly all of a square subject. Extend the edges of wide shots softly.
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-protocol_whitelist','file,pipe',
        '-select_streams','v:0','-show_streams','-of','json',str(path)]))['streams'][0]
    t=float(info['duration'])
    if t+.005<n/FPS: raise ValueError('Short clip')
    offset=min((t-n/FPS)*.32,2.1)
    if info['width']/info['height']<.76:
        vf='scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280'
    else:
        vf=('split[bg][fg];[bg]scale=90:160:force_original_aspect_ratio=increase,crop=90:160,'
            'gblur=sigma=9,eq=brightness=-0.19,scale=720:1280[back];'
            '[fg]scale=720:768:force_original_aspect_ratio=increase,crop=720:768[front];'
            '[back][front]overlay=0:112')
    vf=f'fps={FPS},'+vf+',setsar=1,format=rgb24'
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-protocol_whitelist','file,pipe','-ss',str(max(0,offset)),
         '-threads','2','-i',str(path),'-an','-filter_threads','2','-vf',vf,'-frames:v',str(n),'-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        try:
            for j in range(n):
                buf=proc.stdout.read(W*H*3)
                if len(buf)!=W*H*3:
                    raise ValueError('Broken visual stream')
                yield Image.frombytes('RGB',(W,H),buf)
        finally:
            proc.stdout.close()
        if proc.wait(): raise ValueError('Failed to decode source footage')


def verify_voice(path,spans,v):
    # Check *decoded* narration against all the original samples on the cut clock.
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vn',
                                '-ac','1','-ar',str(RATE),'-f','f32le','-'])
    heard=np.frombuffer(raw,'<f4')
    scores=[]
    for cue,a,b in spans:
        length=(b-a)*SAMPLES
        x=v[a*SAMPLES:b*SAMPLES]
        y=heard[a*SAMPLES:b*SAMPLES].astype(float)
        if len(y)!=length:
            raise ValueError('Cut off audio')
        score=float(x@y/(np.linalg.norm(x)*np.linalg.norm(y)+1.e-8))
        if not score>.80:
            raise ValueError(f'Missing, masked or shifted speech: {cue.shot} {score:.2f}')
        scores.append(round(score,3))
    return scores,check_ending_audio(v,heard,spans[-1][1]*SAMPLES)


def check_ending_audio(v,heard,start):
    # A good whole-sentence average can still hide a clipped final syllable.
    active=np.flatnonzero(abs(v[start:])>.012)
    if not len(active):
        raise ValueError('Silent conclusion')
    stop=start+int(active[-1])+1
    pause=(len(v)-stop)/RATE
    if not .60<=pause<=1.02 or stop-start<.48*RATE or len(heard)<stop:
        raise ValueError('Missing speech or abrupt ending')
    x=v[stop-round(.44*RATE):stop]
    y=heard[stop-len(x):stop].astype(float)
    score=float(x@y/(np.linalg.norm(x)*np.linalg.norm(y)+1.e-8))
    if not score>.80:
        raise ValueError('Last word is missing or masked')
    return dict(last_word_match=round(score,3),hold_seconds=round(pause,3))


def visible_area(pic,runoff):
    # Classify only visible scenery, excluding the explanatory diagram.
    # The visual thresholds and the three sample times remain unchanged.
    if runoff:
        return ImageOps.pad(pic.crop((0,0,244,137)),(244,218),color=(53,53,53))
    return pic


def rendered_images(path,spans,runoff=False):
    indices=[round(a+(b-a)*p) for _,a,b in spans for p in (.16,.5,.83)]
    vf='select='+'+'.join('eq(n\\,'+str(i)+')' for i in indices)+',crop=704:620:8:180,scale=244:218'
    data=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-an','-vf',vf,
                                  '-vsync','0','-pix_fmt','rgb24','-f','rawvideo','-'])
    stride=244*218*3
    if len(data)!=stride*len(indices):
        raise ValueError('Missing frame during visual check')
    return [visible_area(Image.frombytes('RGB',(244,218),data[i:i+stride]),runoff and i>=15*stride)
            for i in range(0,len(data),stride)]


def audit_images(scores):
    from vision import valid
    match,topic,other,vec=scores
    direct=match[np.arange(6).repeat(3),np.arange(18)]
    keep=valid(direct,topic,other).reshape(6,3)
    # All three actual frames of the answer must stand on their own.
    if not valid(direct[-3:],direct[-3:],other[-3:]).all():
        raise ReplaceClip(5,f'Closing picture mismatch {direct[-3:].round(3)} vs {other[-3:].round(3)}')
    result=[]
    for i,row in enumerate(keep):
        window=slice(i*3,i*3+3)
        focus=direct[window] if i==5 else np.maximum(direct[window],topic[window])
        if not row[1] or row.sum()<2 or min(focus)<.18:
            raise ReplaceClip(i,'Picture mismatch '+str(focus.round(3)))
        if any(vec[i*3+1]@vec[j*3+1]>.973 for j in range(i)):
            raise ReplaceClip(i,'Almost identical footage')
        result.append([round(float(t),4) for t in focus])
    return result


def encode(folder,topic,shots,paths,spans,v):
    from vision import matcher
    if len(paths)!=6 or len(set(paths))!=6:
        raise ValueError('Missing or repeated media')
    from editions import EDITIONS
    # Draw an explanatory insert only when every line matches its reviewed sequence.
    reference=[s for _,group in EDITIONS.get(topic.name,()) for s,q in group]
    illustrated=reference==[s['line'] for s in shots]
    target=folder/'short.mp4'
    end=spans[-1][-1]
    write(folder/'voice.wav',mix(v,spans,topic.category))
    args=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280',
          '-r',str(FPS),'-i','pipe:0','-i',str(folder/'voice.wav'),'-c:v','libx264','-preset','veryfast',
          '-crf','17','-threads','3','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a',
          '160k','-aac_coder','fast','-af','loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,'
          'alimiter=limit=0.60:attack=5:release=80:level=false:latency=true,asetpts=N/SR/TB,'
          f'atrim=end_sample={end*48000//FPS}','-movflags','+faststart',
          '-metadata','title='+shots[0]['line'],'-metadata','comment='+topic.url,str(target)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        try:
            for i,((cue,a,b),path) in enumerate(zip(spans,paths,strict=True)):
                for j,im in enumerate(stream_clip(path,b-a)):
                    if illustrated:diagram(im,topic.name,i,j/(b-a))
                    if 'bus_scale' in shots[i]:
                        bus_scale(im,*shots[i]['bus_scale'],j/(b-a))
                    if 'insert' in shots[i]:
                        value,unit=shots[i]['insert']
                        # Leave animals in the centre and lower frame unobscured.
                        y=round((312 if 'bus_scale' in shots[i] else 226)+12*(1-ease(j/8)))
                        box(ImageDraw.Draw(im),337,y,425,153,42,INK)
                        put(im,337,y-23,value,57,ICE,True,390)
                        put(im,337,y+39,unit,37,WHITE,False,390)
                    out=overlay(im,cue,i,j/(b-a))
                    if i==0 and j==(b-a)//2:
                        out.save(folder/'cover.jpg',quality=93)
                    proc.stdin.write(out.tobytes())
        finally:
            proc.stdin.close()
        if proc.wait(): raise ValueError('Encoding failed')
    try:
        measurements=validate(target,spans)
    except ValueError as exc:
        if str(exc).startswith('Blank or static shot: line'):
            raise ReplaceClip(int(str(exc)[-1])-1,'Static picture') from None
        raise
    measurements['voice_match'],measurements['ending_audio']=verify_voice(target,spans,v)
    runoff=illustrated and topic.name=='Sea salt'
    frames=rendered_images(target,spans,runoff)
    measurements['visual_match']=audit_images(matcher().score(topic,shots,frames))
    (folder/'short.srt').write_text(''.join(f'{i}\n{timestamp(a/FPS)} --> {timestamp(b/FPS)}\n{cue.speech}\n\n'
                                      for i,(cue,a,b) in enumerate(spans,1)))
    return measurements
