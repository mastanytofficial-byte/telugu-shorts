"""Checks on the decoded daily short. No preview artwork or sample audio."""
import json, subprocess
from dataclasses import dataclass
import numpy as np
from design import W,H
from speech import RATE


@dataclass(frozen=True)
class Cue:
    shot: str
    speech: str
    caption: str


FPS = 25
SAMPLES = RATE // FPS


def timestamp(t):
    ms = round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def inspect_picture(frames,spans):
    # Look at decoded pictures, excluding the caption strip and the logo.
    if len(frames)!=spans[-1][-1]:
        raise ValueError('Missing frames in the decoded short')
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
    if (len(streams)!=2 or v['r_frame_rate']!=f'{FPS}/1' or v['avg_frame_rate']!=f'{FPS}/1'
            or v['pix_fmt']!='yuv420p' or int(a['sample_rate'])!=48000
            or any(abs(float(s['start_time']))>.04 for s in streams)
            or abs(float(v['duration'])-expected/FPS)>.04):
        raise ValueError('Unexpected clock, pixel format or sample rate')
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
