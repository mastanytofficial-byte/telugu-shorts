"""Test the rural preview in isolation, with no channel or upload permissions."""
import subprocess
import sys
from pathlib import Path
import json
from hashlib import sha256
import numpy as np
from voiceover import script
from timing import D, F

P=Path(__file__).resolve().parent
def inspect_scene(q,t):
    data=subprocess.check_output([str(P/'farm'),'162','432',str(q),str(t)])
    tag,frame=data.split(b'\n255\n',1)
    assert tag==b'P6\n162 288'
    x=np.frombuffer(frame,dtype=np.uint8).reshape((288,162,3))
    assert np.isfinite(x).all() and x.std()>26 and x.mean()>32
    return x
def checks():
    s=script()
    assert len(s)==41
    assert not any(w in str(s).casefold() for w in ('chitti','bujji','చిట్టి','బుజ్జి','quiz'))
    assert all(a and b and max(len(word) for word in ' '.join(b).split())<25 for a,b in s)
    assert len({sha256(inspect_scene(j+.45,3.24*j)).hexdigest() for j in range(len(s))})==len(s)
    # Freeze the shot and check for true movement in front of the camera.
    for q in (.49,3.79,5.31,13.52,15.62,19.64,23.63,26.4,29.6,33.2,37.42,38.8):
        x,y=inspect_scene(q,13.45),inspect_scene(q,13.72)
        assert (np.abs(x.astype(float)-y).max(axis=2)>9).sum()>35,q
    print('41 distinct shots and 12 animation checks passed')
def edit_checks():
    tt=np.loadtxt(D/'time.txt',dtype=int)
    caps=json.loads((D/'subs.json').read_text())
    assert len(tt)==41 and tt[0,0]==0 and (tt[1:,0]==tt[:-1,1]).all()
    assert F*90<=tt[-1,1]<=F*180
    last=0
    for a,b,words,ends in caps:
        assert last==a and b>a and len(words)==len(ends)
        assert min(np.diff([0]+ends))>=1 and ends[-1]==b-a
        assert len(' '.join(words))<=33
        last=b
    assert 0<=tt[-1,1]-last<F
    print(len(caps),'continuous captions,',tt[-1,1],'frames')
if __name__=='__main__':
    checks()
    if '--timing' in sys.argv:edit_checks()
