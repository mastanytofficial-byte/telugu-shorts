"""Record one uninterrupted narrator, retaining phrase breaks for the edit."""
from pathlib import Path
import json
import sys
from hashlib import sha256
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'factverse'))
from speech import RATE, voice, write

def script():
    return [(a,b.split(' / ')) for a,b in (
        row.split('|') for row in (HERE/'story.txt').read_text().strip().splitlines())]

def leave_headroom(req, **kwargs):
    payload=json.loads(req.data)
    payload["audioConfig"]["volumeGainDb"]=-5.0
    req.data=json.dumps(payload).encode()
    return urlopen(req,**kwargs)

def record():
    target=Path('work/paddy/voice')
    target.mkdir(parents=True,exist_ok=True)
    takes={}
    for i,(line,parts) in enumerate(script()):
        assert 1 <= len(parts) <= 5
        speed=1.065 if line.endswith('?') or i in (1,5,8,15,18,31,37,39,40) else 1.105
        try:
            x=voice(line,artist='Algieba',pace=speed,send=leave_headroom)
        except ValueError:
            x=voice(line,artist='Algieba',pace=1.035,send=leave_headroom)
        dest=target/f'{i:02d}.wav'
        write(dest,x)
        takes[dest.name]={'sha256':sha256(dest.read_bytes()).hexdigest(),
                          'line':line,'samples':len(x)}
        print(i,round(len(x)/RATE,2),flush=True)
    (target/'voice.json').write_text(json.dumps(takes,ensure_ascii=False,indent=2))
if __name__=='__main__':
    record()
