"""Frame and sample clocks share an integer time base. No stock footage fallback."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from art import frame, W, H
from speech import RATE, write, delivery, key
from materials import CREDIT
from audio import score
from ending_audio import verify_voice
from counting import GROUPS, schedule

FPS = 25
SAMPLES = RATE // FPS


def timeline(story, tracks, *, include_voice=False):
    if len(story.cues)!=len(tracks):
        raise ValueError('Each shot needs speech')
    spans, chunks = [], []
    start = 0
    for i,(cue,track) in enumerate(zip(story.cues,tracks)):
        if not len(track) or not np.isfinite(track).all() or np.max(np.abs(track)) < .02:
            raise ValueError('Invalid voice recording')
        # Match levels per complete thought while leaving headroom for music.
        gain = min(2, .12/np.sqrt(np.mean(track**2)), .84/np.max(np.abs(track)))
        voice = track*gain
        gap = .60 if cue.shot=='subscribe' else (.18 if cue.speech.endswith('?') else .085)
        if cue.shot in ('gap','scan','pause'):
            gap=.27
        if cue.shot in ('difference','name'):
            gap=.40
        if story.slug.startswith('width-'):
            if cue.shot in GROUPS or cue.shot=='batch':
                gap=.19
            elif cue.shot=='payoff':
                gap=.68
            elif cue.shot in ('detail','result'):
                gap=.235
            elif cue.shot=='earth':
                gap=.21
        lead = int(.048*RATE) if i==0 else 0
        frames = int(np.ceil((lead+len(track)+gap*RATE)/SAMPLES))
        if i==0 and frames>FPS*2:
            raise ValueError('The hook takes too long')
        if frames < FPS*.9 or frames > FPS*4.95 or (cue.shot=='subscribe' and frames>FPS*3.25):
            raise ValueError('Review cue length: '+cue.shot)
        chunks.append(np.pad(voice,(lead,frames*SAMPLES-len(track)-lead)))
        spans.append((cue,start,start+frames))
        start += frames
    if not 12 <= start/FPS <= 35:
        raise ValueError('Review total running time')
    v = np.concatenate(chunks)
    hits = schedule(story,tracks,spans,FPS)
    bed = score(story,spans,FPS,v,hits)
    if not .045*np.linalg.norm(v)<np.linalg.norm(bed) < .2*np.linalg.norm(v):
        raise ValueError('Music is masking speech')
    mix = v+bed
    mix *= min(1.,.92/np.max(abs(mix)))
    if np.max(abs(mix))>.98:
        raise ValueError('Mix is clipping')
    if include_voice:
        return spans,mix,hits,v
    return spans,mix,hits


def timestamp(t):
    ms = round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def subtitles(spans,hits):
    rows=[]
    for cue,a,b in spans:
        if cue.shot not in GROUPS:
            rows.append((a,b,cue.speech))
            continue
        starts=[a+at for n,at in hits[cue.shot]]
        rows.extend(zip(starts,starts[1:]+[b],cue.speech.split(),strict=True))
    return ''.join(f'{i}\n{timestamp(a/FPS)} --> {timestamp(b/FPS)}\n{line}\n\n'
                   for i,(a,b,line) in enumerate(rows,1))


def inspect_picture(frames,spans):
    # Look at decoded pictures, excluding the caption strip and the logo.
    if len(frames)!=spans[-1][-1]:
        raise ValueError('Missing frames in the decoded preview')
    results={}
    for cue,a,b in spans:
        sample=frames[a:b].astype(np.float32)
        contrast=sample.std(axis=(1,2)).min()
        motion=np.abs(sample-sample[0]).mean(axis=(1,2)).max()
        if contrast<5 or motion<.45:
            raise ValueError('Blank or static shot: '+cue.shot)
        results[cue.shot]=dict(contrast=round(float(contrast),2),motion=round(float(motion),2))
    return results


def validate(path, spans):
    expected=spans[-1][-1]
    streams = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                         '-of','json',str(path)]))['streams']
    v, = [s for s in streams if s['codec_type']=='video']
    a, = [s for s in streams if s['codec_type']=='audio']
    if (v['width'],v['height'],v['codec_name'],a['codec_name'])!=(W,H,'h264','aac'):
        raise ValueError('Unexpected stream format')
    if int(v['nb_frames'])!=expected or abs(float(a['duration'])-expected/FPS)>.08:
        raise ValueError('Audio/video duration mismatch')
    pictures=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-an',
        '-vf','crop=640:640:28:180,scale=64:64:flags=area,format=gray','-f','rawvideo','-'])
    motion=inspect_picture(np.frombuffer(pictures,dtype='uint8').reshape(-1,64,64),spans)
    # Check the decoded AAC, including inter-sample peaks introduced by encoding.
    measured = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-vn','-af',
        'loudnorm=I=-16:TP=-2:LRA=7:print_format=json','-f','null','-'],
        check=True, capture_output=True, text=True).stderr
    levels = json.loads(measured[measured.rindex('{'):measured.rindex('}')+1])
    loudness, peak = float(levels['input_i']), float(levels['input_tp'])
    print(f'{path.name} decoded audio {loudness} LUFS, {peak} dBTP')
    if not (-20 <= loudness <= -13 and -25 <= peak <= -.5):
        raise ValueError('Review output loudness or true peak before release')
    print(path.name, expected, 'frames',expected/FPS,'seconds, decode OK',flush=True)
    return dict(lufs=loudness,true_peak_db=peak,frames=expected,pictures=motion)


def render(story,tracks,output,source):
    if (source.get('status')!='live-match' or source.get('publish') is not False
            or source.get('fingerprint')!=story.fingerprint() or source.get('source')!=story.source
            or source.get('finding')!=story.finding):
        raise ValueError('Require the matching reviewed source first')
    if story.slug.startswith('width-'):
        from discovery import build
        if build(story.slug.split('-')[1].title(),source['widths']) != story:
            raise ValueError('Planet artwork and narration disagree')
    spans,mix,hits,reference = timeline(story,tracks,include_voice=True)
    total = spans[-1][-1]
    output = Path(output)
    output.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        tmp = Path(tmp)
        wav = tmp/'mix.wav'
        write(wav,mix)
        path = tmp/(story.slug+'.mp4')
        args = ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
                '-r',str(FPS),'-i','pipe:0','-i',str(wav),'-c:v','libx264','-preset','veryfast',
                '-crf','17','-threads','3','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a',
                '160k','-aac_coder','fast','-af','loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,'
                'alimiter=limit=0.60:attack=5:release=80:level=false:latency=true,asetpts=N/SR/TB,'
                f'atrim=end_sample={total*48000//FPS}','-movflags','+faststart',
                '-metadata','title='+story.title,'-metadata','comment='+story.source+(' | '+CREDIT if story.category=='earth_space' else ''),str(path)]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as enc:
            for cue,start,end in spans:
                for j in range(start,end):
                    p = (j-start)/(end-start)
                    shot = frame(story,cue,p,j/FPS,j/total,source.get('widths'),
                                 hits.get(cue.shot,()),j-start)
                    thumb=.34 if cue.shot=='result' else .7
                    if j == int(start+thumb*(end-start)) and cue.shot in ('choice','reveal','result'):
                        shot.save(tmp/(story.slug+'.jpg'),quality=93)
                    enc.stdin.write(shot.tobytes())
            enc.stdin.close()
            if enc.wait()!=0:
                raise RuntimeError('Encoder failed')
        metrics=validate(path,spans)
        metrics['voice_match'],metrics['ending_audio']=verify_voice(path,spans,reference,SAMPLES)
        captions = subtitles(spans,hits)
        (tmp/(story.slug+'.srt')).write_text(captions)
        count_events=[dict(number=n,frame=a+at,seconds=(a+at)/FPS,
                           caption=(cue.caption if cue.shot=='result' else
                                    ('1 భూమి' if n==1 else f'{n} భూములు')))
                      for cue,a,b in spans for n,at in hits.get(cue.shot,())]
        review = dict(source,title=story.title,seconds=total/FPS,count_events=count_events,
            measurements=metrics, map_credit=CREDIT if story.category=='earth_space' else None,shots=[
            dict(shot=cue.shot,start=a/FPS,end=b/FPS,speech=cue.speech,
                 caption=cue.caption if cue.shot not in GROUPS and cue.shot!='batch' else
                         [e['caption'] for e in count_events if a<=e['frame']<b],
                 voice=delivery(story,cue)[0],take=key(story,cue))
            for cue,a,b in spans])
        (tmp/(story.slug+'.json')).write_text(json.dumps(review,ensure_ascii=False,indent=2))
        for suffix in ('.srt','.jpg','.json','.mp4'):
            file = tmp/(story.slug+suffix)
            os.replace(file,output/file.name)
