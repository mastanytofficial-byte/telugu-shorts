"""Synthesize only reviewed spoken Telugu with the channel's existing voice provider."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import os
import re
import numpy as np

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent/'factverse'))
from speech import voice,write,RATE

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load_story(name):
    if not re.fullmatch('[a-z]+',name): raise ValueError('Bad episode')
    story=json.loads((BASE/'episodes'/(name+'.json')).read_text())
    beats=story['beats']
    keys=[b['key'] for b in beats]
    if story['id']!=name or len(set(keys))!=len(keys) or keys[0]!='tease' or keys[-1]!='reveal':
        raise ValueError('Incomplete script')
    if list(dict.fromkeys(b['section'] for b in beats))!=list(range(len(story['chapters']))):
        raise ValueError('Missing chapter')
    for b in beats:
        if not re.fullmatch('[a-z]+',b['key']) or not re.fullmatch(r'[ఀ-౿\u200c\u200d ,.?!]+\|[ఀ-౿\u200c\u200d ,.?!]+[.!?]',b['caption']):
            raise ValueError(b)
    return story

def fingerprint(story):
    return hashlib.sha256(json.dumps(story,sort_keys=True).encode()).hexdigest()

def record(story,folder):
    folder.mkdir(parents=True,exist_ok=True)
    record={'script':fingerprint(story),'parts':{}}
    for i,b in enumerate(story['beats']):
        line=b['caption'].replace('|',' ')
        pace=1.015 if line.endswith('?') or b['key']=='reveal' else 1.04
        x=voice(line,artist=story['voice'],pace=pace)
        if not np.isfinite(x).all() or np.std(x)<.009:raise ValueError('Check take '+b['key'])
        out=folder/(b['key']+'.wav')
        write(out,x)
        record['parts'][b['key']]=digest(out)
        print(story['id'],i,b['key'],round(len(x)/RATE,2),flush=True)
    (folder/'takes.json').write_text(json.dumps(record,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('episodes',nargs='+')
    args=p.parse_args()
    for name in args.episodes:
        record(load_story(name),Path('work/takes')/name)
