"""One request per idea, retry transient failures only. Never expose request headers."""
import io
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


def tracks(story, cache=None):
    for i, cue in enumerate(story.cues):
        p = Path(cache) / (story.fingerprint() + f'-{i}.wav') if cache else None
        x = decode(p.read_bytes()) if p and p.is_file() else voice(cue.speech)
        if p and not p.is_file():
            p.parent.mkdir(parents=True, exist_ok=True)
            write(p,x)
        print(f'{story.slug} / {cue.shot}  {len(x)/RATE:.2f}s', flush=True)
        yield x


def delivery(story, cue):
    artist = {'price':'Leda', 'venus':'Fenrir'}.get(story.slug,'Sadachbia')
    if story.slug=='width-saturn':
        artist='Fenrir'
    pace = {'Leda':1.11, 'Fenrir':1.08, 'Sadachbia':1.06}[artist]
    if cue.shot in ('result','difference','reveal','same','row'):
        pace -= .065
    if cue.shot=='subscribe':
        pace += .04
    return artist,round(pace,3)
