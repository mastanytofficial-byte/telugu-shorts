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
    index=json.loads((BASE/'catalogue.json').read_text())
    path=BASE/'episodes'/(name+'.json')
    if name not in index or digest(path)!=index[name]['definition']:
        raise ValueError('Review the new topic, sources and story first')
    story=json.loads(path.read_text())
    if fingerprint(story)!=index[name]['script']:raise ValueError('Unreviewed script')
    beats=story['beats']
    keys=[b['key'] for b in beats]
    if story['id']!=name or len(set(keys))!=len(keys) or keys[0]!='tease' or keys[-1]!='reveal':
        raise ValueError('Incomplete script')
    if len(beats)!=35 or len(story['chapters'])!=6:raise ValueError('Expected 35 cues in six chapters')
    if sorted([b['section'] for b in beats])!=[b['section'] for b in beats]:raise ValueError('Reordered chapters')
    if list(dict.fromkeys(b['section'] for b in beats))!=list(range(len(story['chapters']))):
        raise ValueError('Missing chapter')
    if story['guest']['voice']==story['voice'] or {b['speaker'] for b in beats}!={'host','guest'}:
        raise ValueError('Dialogue needs two distinct speakers')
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
        guest=b['speaker']=='guest'
        actor=story['guest']['voice'] if guest else story['voice']
        pace=1.02 if b['key']=='reveal' or line.endswith('?') else (1.065 if guest else 1.055)
        x=voice(line,artist=actor,pace=pace)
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
    catalogue=json.loads((BASE/'catalogue.json').read_text())
    for name in args.episodes:
        story=load_story(name)
        takes=Path('work/takes')/name
        manifest=takes/'takes.json'
        if manifest.exists() and digest(manifest)==catalogue[name]['takes']:
            parts=json.loads(manifest.read_text())['parts']
            if all((takes/(k+'.wav')).exists() and digest(takes/(k+'.wav'))==v for k,v in parts.items()):
                print('Exact matching recordings found',name)
                continue
        record(story,takes)
