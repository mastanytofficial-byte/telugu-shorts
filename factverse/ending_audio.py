"""Compare encoded speech to the original voice including the last syllable."""
import numpy as np
import subprocess
from speech import RATE


def verify_voice(path,spans,v,samples):
    # Check *decoded* narration against all the original samples on the cut clock.
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vn',
                                '-ac','1','-ar',str(RATE),'-f','f32le','-'])
    heard=np.frombuffer(raw,'<f4')
    scores=[]
    for cue,a,b in spans:
        length=(b-a)*samples
        x=v[a*samples:b*samples]
        y=heard[a*samples:b*samples].astype(float)
        if len(y)!=length:
            raise ValueError('Cut off audio')
        score=float(x@y/(np.linalg.norm(x)*np.linalg.norm(y)+1.e-8))
        if not score>.80:
            raise ValueError(f'Missing, masked or shifted speech: {cue.shot} {score:.2f}')
        scores.append(round(score,3))
    return scores,check_ending_audio(v,heard,spans[-1][1]*samples)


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
