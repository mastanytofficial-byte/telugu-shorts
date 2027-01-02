"""Inspect the actual MP4, not just the render plan."""
import json,os,subprocess as sp,time
from pathlib import Path
import numpy as np
from PIL import Image
from edit import FPS,N,W,H,srt,verify_voice,graphics,digest,fingerprint

def check_flow(name,spans,flow):
    conditions={'float':(('pour','refill','held','guess','free'),('stop','answer','reveal')),
                'mill':(('fork','answer','steam','rotor','join','double','boiling','grow','sugar'),
                         ('tease','mass','quiz','grid','reveal')),
                'siphon':(('start','chain','quiz','down','question','reveal'),('dry','equal','left'))}
    for mode,keys in enumerate(conditions[name]):
        for k in keys:
            _,a,b=next(x for x in spans if x[0].key==k)
            v=flow[b-5:b]
            if len(v)!=5 or (max(v)>.02 if mode else min(v)<.07):
                raise ValueError('Flow and narration disagree at '+k)

def video_check(movie,story,spans,tmp=None):
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)]))
    v,a=probe['streams']
    n=spans[-1][2]
    if (v['codec_name'],v['width'],v['height'],v['pix_fmt'],int(v['nb_frames']))!=('h264',W,H,'yuv420p',n):
        raise ValueError('Wrong stream')
    if a['codec_name']!='aac' or any(abs(float(s['duration'])-n/FPS)>.05 for s in (v,a)):
        raise ValueError('Audio/video clock mismatch')
    picks={(start+end)//2:i for i,(_,start,end) in enumerate(spans)}
    picks[n-1]=len(spans)-1
    scores=[]; motion=[]
    with sp.Popen(['ffmpeg','-v','error','-xerror','-i',str(movie),'-an','-vf','scale=360:640','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE) as pipe:
        previous=None
        for j in range(n):
            buf=pipe.stdout.read(360*640*3)
            if len(buf)!=360*640*3:raise ValueError('Early EOF')
            frame=np.frombuffer(buf,'uint8').reshape((640,360,3))
            if j%6==0:
                region=frame[120:434:3,20:340:3].astype(float)
                if region.std()<12:raise ValueError('Blank frame')
                if previous is not None:motion.append(float(np.abs(region-previous).mean()))
                previous=region
            if j not in picks: continue
            i=picks[j]
            expected=np.asarray(graphics(story,i).resize((360,640))).astype(float)
            rows=slice(457,544)
            mask=(expected[rows,:,0]>225)&(expected[rows,:,1]>170)&(expected[rows,:,3]>222)
            if mask.sum()<300:raise ValueError('Subtitle too small')
            score=float((frame[rows][mask].mean(axis=1)>138).mean())
            if score<.90:raise ValueError(f'Caption not visible at {j} ({score})')
            scores.append(round(score,4))
            if tmp and j!=n-1:
                ref=np.asarray(Image.open(tmp/(str(i)+'.png')).resize((360,640))).astype(float)
                if abs(ref[110:440]-frame[110:440]).mean()>6:raise ValueError('Unexpected scene')
        if pipe.stdout.read(1) or pipe.wait():raise ValueError('Extra frames or decode failure')
    if len(scores)!=len(spans)+1 or any(max(motion[k:k+12])<.06 for k in range(len(motion)-11)):
        raise ValueError('Frozen picture or missing cue')
    return scores

def audit(story,folder,spans,voice,flow,tmp=None):
    movie=folder/'short.mp4'
    check_flow(story['id'],spans,flow)
    if (folder/'short.srt').read_text()!=srt(spans):raise ValueError('Changed caption timeline')
    scores,ending=verify_voice(movie,spans,voice,N)
    visible=video_check(movie,story,spans,tmp)
    report=dict(edition=1,mode='preview',name=story['id'],script=fingerprint(story),
                title=story['title'],sources=[story['source'],story['extra']],
                frames=len(flow),seconds=len(flow)/FPS,voice=scores,ending=ending,captions=visible,
                files={k:digest(folder/k) for k in ('short.mp4','short.srt','cover.jpg')},
                commit=os.environ.get('GITHUB_SHA','local'),run=os.environ.get('GITHUB_RUN_ID','local'))
    (folder/'review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('MP4 check',len(scores),'lines; weakest voice',min(scores),'caption',min(visible),ending,flush=True)
