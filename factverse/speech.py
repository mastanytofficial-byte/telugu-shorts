"""One request per idea, retry transient failures only. Never expose request headers."""
import io
import subprocess
from functools import lru_cache
from hashlib import sha256
import json
import os
import time
import wave
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from base64 import b64decode
import numpy as np

RATE = 24000


def voice(text, send=urlopen, sleep=time.sleep, *, artist='Achird', pace=1.02):
    body = dict(input={'text': text}, voice={'languageCode':'te-IN', 'name':'te-IN-Chirp3-HD-'+artist},
                audioConfig={'audioEncoding':'LINEAR16', 'sampleRateHertz':RATE, 'speakingRate':pace})
    req = Request('https://texttospeech.googleapis.com/v1/text:synthesize',
                  data=json.dumps(body).encode(), headers={'Content-Type':'application/json',
                  'X-Goog-Api-Key':os.environ['GOOGLE_TTS_API_KEY']})
    for attempt in range(3):
        try:
            with send(req, timeout=35) as response:
                raw = b64decode(json.load(response)['audioContent'], validate=True)
            return decode(raw)
        except HTTPError as err:
            if err.code not in (408, 429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f'TTS returned HTTP {err.code}') from None
            retry = err.headers.get('Retry-After', '')
            if retry.isdigit() and int(retry) > 45:
                raise RuntimeError('Long TTS backoff. Defer preview.') from None
            sleep(int(retry) if retry.isdigit() else 3 ** (attempt+1))
        except (TimeoutError, URLError):
            if attempt == 2:
                raise RuntimeError('Speech service unavailable') from None
            sleep(2 ** (attempt+1))


def decode(raw):
    with wave.open(io.BytesIO(raw)) as f:
        if (f.getframerate(),f.getnchannels(),f.getsampwidth()) != (RATE,1,2):
            raise ValueError('Expected mono PCM16 at 24 kHz')
        x = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').astype(float)/32768
    voiced = np.where(abs(x) > .009)[0]
    if len(voiced) < .035 * RATE:
        raise ValueError('Missing narration')
    x = x[max(0, voiced[0]-1200):voiced[-1]+2400]
    if not .6 < len(x)/RATE < 8:
        raise ValueError('Check speed or split the sentence')
    if np.mean(abs(x) > .999) > .002:
        raise ValueError('Clipping detected')
    return x


def write(path, x):
    with wave.open(str(path), 'wb') as out:
        out.setparams((1,2,RATE,0,'NONE','NONE'))
        out.writeframes((np.clip(x, -.999, .999)*32767).astype('<i2').tobytes())


def delivery(story, cue):
    if story.slug.startswith('width-'):
        name=story.slug.split('-')[1].title()
        artist={'Saturn':'Sadachbia','Neptune':'Leda'}.get(name,'Puck')
        pace={'guess':{'Jupiter':1.075,'Saturn':1.105}.get(name,1.085),
              'measure':1.08,'earth':1.075,'first':1.01,'middle':1.02,'last':1.035,
              'eighth':1.02,'pause':1.06,'result':1.055 if name=='Neptune' else 1.08,
              'detail':1.065 if name=='Neptune' else 1.07,
              'payoff':{'Neptune':1.045,'Uranus':1.035}.get(name,1.04)}
        return artist,pace[cue.shot]
    artist = {'price':'Leda', 'venus':'Fenrir'}[story.slug]
    pace = {'Leda':1.11, 'Fenrir':1.08}[artist]
    if cue.shot in ('result','difference','reveal','same','row'):
        pace -= .065
    if cue.shot=='subscribe':
        pace += .04
    return artist,round(pace,3)


TAKES=Path(__file__).with_name('takes')


def key(story,cue):
    artist,pace = delivery(story,cue)
    return sha256(f'{artist}-{pace}-{cue.speech}'.encode()).hexdigest()[:24]


@lru_cache(maxsize=6)
def read_take(file,digest):
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(file),'-f','s16le',
                                 '-ac','1','-ar',str(RATE),'-'])
    return np.frombuffer(raw,dtype='<i2').astype(float)/32768


def tracks(story,folder=TAKES):
    # Render only exact reviewed readings. A fresh synthesis goes through audition first.
    manifest=(folder/'lines.json').read_bytes()
    expected=json.loads(Path(__file__).with_name('reviewed.json').read_text())['_takes']
    if sha256(manifest).hexdigest()!=expected:
        raise ValueError('Line timing or voice mapping changed since review')
    index=json.loads(manifest)
    verified={}
    for cue in story.cues:
        k=key(story,cue)
        if k not in index['lines']:
            raise ValueError('Audition the changed line before rendering '+cue.shot)
        file,start,end=index['lines'][k]
        if file not in verified:
            path=folder/(file+'.opus')
            digest=index['checksums'][file]
            if sha256(path.read_bytes()).hexdigest()!=digest:
                raise ValueError('Recording changed since listening review')
            verified[file]=read_take(path,digest)
        track=verified[file]
        if not 0<=start<end<=len(track):
            raise ValueError('Invalid bounds on '+cue.shot)
        x=track[start:end]
        if not .56<len(x)/RATE<4.8 or np.max(np.abs(x))<.045:
            raise ValueError('Check narration on '+cue.shot)
        if np.mean(np.abs(x)>.999)>.001:
            raise ValueError('Clipped recording')
        yield x
