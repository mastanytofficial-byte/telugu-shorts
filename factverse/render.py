"""Frame and sample clocks share an integer time base. No stock footage fallback."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from art import frame, W, H
from speech import RATE, write

FPS = 25
SAMPLES = RATE // FPS


def score(n, hits, space):
    """Original soft plucked arpeggio with gentle emphasis at scene boundaries."""
    x = np.zeros(n)
    def note(start, hz, gain, decay):
        start = round(start*RATE)
        seg = x[start:start+int(decay*6*RATE)]
        t = np.arange(len(seg))/RATE
        phase = 2*np.pi*hz*t
        seg += gain * np.minimum(t*65,1)*np.exp(-t/decay)*(np.sin(phase)+.13*np.sin(2*phase))
    chords = [(146.83,220,277.18,369.99),(110,164.81,246.94,329.63),
              (130.81,196,261.63,329.63),(98,146.83,220,293.66)]
    pulse = .43 if space else .3125
    for i,start in enumerate(np.arange(0,n/RATE,pulse)):
        chord = chords[(i//8)%4]
        if i%8==0:
            note(start,chord[0],.018,.68)
        if i%8 in (0,3,4,6):
            note(start,chord[(0,1,2,3,1,2,2,1)[i%8]]*2,.011,.30 if space else .18)
    for i,h in enumerate(hits):
        note(h,659 if i%2 else 880,.019,.074)
    x *= np.minimum(1,np.arange(n)[::-1]/(RATE*.45))
    return x


def timeline(story, tracks):
    if len(story.cues)!=len(tracks):
        raise ValueError('Each shot needs speech')
    spans, chunks = [], []
    start = 0
    for i,(cue,track) in enumerate(zip(story.cues,tracks)):
        if not np.isfinite(track).all() or np.max(np.abs(track)) < .02:
            raise ValueError('Invalid voice recording')
        # Match levels per complete thought while leaving headroom for music.
        gain = min(2, .12/np.sqrt(np.mean(track**2)), .84/np.max(np.abs(track)))
        voice = track*gain
        gap = .38 if cue.shot=='subscribe' else (.25 if cue.speech.endswith('?') else .15)
        lead = int(.085*RATE) if i==0 else 0
        frames = int(np.ceil((lead+len(track)+gap*RATE)/SAMPLES))
        if frames < FPS*.9 or frames > FPS*8.6:
            raise ValueError('Review cue length: '+cue.shot)
        chunks.append(np.pad(voice,(lead,frames*SAMPLES-len(track)-lead)))
        spans.append((cue,start,start+frames))
        start += frames
    if not 12 <= start/FPS <= 60:
        raise ValueError('Review total running time')
    v = np.concatenate(chunks)
    bed = score(len(v),[s/FPS for _,s,_ in spans],story.category=='earth_space')
    if np.linalg.norm(bed) > .2*np.linalg.norm(v):
        raise ValueError('Music is masking speech')
    mix = v+bed
    if np.max(abs(mix))>.98:
        raise ValueError('Mix is clipping')
    return spans,mix


def timestamp(t):
    ms = round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def validate(path, expected):
    streams = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                         '-of','json',str(path)]))['streams']
    v, = [s for s in streams if s['codec_type']=='video']
    a, = [s for s in streams if s['codec_type']=='audio']
    if (v['width'],v['height'],v['codec_name'],a['codec_name'])!=(W,H,'h264','aac'):
        raise ValueError('Unexpected stream format')
    if int(v['nb_frames'])!=expected or abs(float(a['duration'])-expected/FPS)>.08:
        raise ValueError('Audio/video duration mismatch')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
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


def render(story,tracks,output,source):
    spans,mix = timeline(story,tracks)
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
                '-metadata','title='+story.title,'-metadata','comment='+story.source,str(path)]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as enc:
            for cue,start,end in spans:
                for j in range(start,end):
                    p = (j-start)/(end-start)
                    shot = frame(story,cue,p,j/FPS,j/total,source.get('widths'))
                    if j == int(start+.7*(end-start)) and cue.shot in ('offer','planet','result'):
                        shot.save(tmp/(story.slug+'.jpg'),quality=93)
                    enc.stdin.write(shot.tobytes())
            enc.stdin.close()
            if enc.wait()!=0:
                raise RuntimeError('Encoder failed')
        validate(path,total)
        captions = ''.join(f'{i+1}\n{timestamp(start/FPS)} --> {timestamp(end/FPS)}\n{c.speech}\n\n'
                           for i,(c,start,end) in enumerate(spans))
        (tmp/(story.slug+'.srt')).write_text(captions)
        review = dict(source,title=story.title,seconds=total/FPS,shots=[
            dict(shot=cue.shot,start=a/FPS,end=b/FPS,speech=cue.speech,caption=cue.caption)
            for cue,a,b in spans])
        (tmp/(story.slug+'.json')).write_text(json.dumps(review,ensure_ascii=False,indent=2))
        for suffix in ('.srt','.jpg','.json','.mp4'):
            file = tmp/(story.slug+suffix)
            os.replace(file,output/file.name)
