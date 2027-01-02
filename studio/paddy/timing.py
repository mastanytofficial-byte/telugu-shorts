"""Lock image cues and short, word-lit captions to the spoken phrases."""
import json,hashlib,wave
from pathlib import Path
import numpy as np
from voiceover import script
from speech import RATE,write

F=30
A=RATE//F
D=Path('work/paddy')
def timeline():
    lines=script()
    manifest=json.loads((D/'voice'/'voice.json').read_text())
    reviewed=hashlib.sha256((D/'voice'/'voice.json').read_bytes()).hexdigest()=='dab7c86d6176587af1d1fb795226d6880d2d4fdaecc8702ac533e7531218e023'
    assert len(lines)==len(manifest)==41
    cursor=0
    chunks=[]
    spans=[]
    caps=[]
    for i,(line,parts) in enumerate(lines):
        p=D/'voice'/f'{i:02d}.wav'
        take=manifest[p.name]
        assert take['line']==line and hashlib.sha256(p.read_bytes()).hexdigest()==take['sha256']
        with wave.open(str(p),'rb') as reading:
            assert reading.getframerate()==RATE and reading.getnchannels()==1
            x=np.frombuffer(reading.readframes(reading.getnframes()),'<i2').astype(float)/32768
        if i==18 and reviewed:
            # The first phrase of the original line contains static. Reuse the
            # matching clean 'atu' from the same narrator's closing sentence.
            with wave.open(str(D/'voice'/'39.wav'),'rb') as donor:
                clean=np.frombuffer(donor.readframes(donor.getnframes()),'<i2').astype(float)/32768
            clean=clean[round(2.29*RATE):round(2.532*RATE)]*1.04
            clean[-145:]*=np.linspace(1,0,145)
            x=np.r_[np.zeros(1600),clean,x[round(1.475*RATE):]]
            parts=['Atu chepalaki','ekamgaa o','chinna cheruvu!']
        x=x-x.mean()
        x=x/(np.mean(x**2)**.5)*.121
        x=np.tanh(x*1.17)*.96
        x[:288]*=np.linspace(0,1,288)
        x[-360:]*=np.linspace(1,0,360)
        pad=4 if i in (1,2,3,5,6,7,12,15,18,21,24,28,30,33,38,39) else 1
        start=4 if i==0 else 0
        n=int(np.ceil(len(x)/A))+start+(26 if i==40 else pad)
        audio=np.pad(x,(start*A,n*A-len(x)-start*A))
        chunks.append(audio)
        spans.append((cursor,cursor+n))
        # Put rapid phrase breaks on the quietest nearby dip in speech.
        envelope=np.sqrt(np.mean(audio.reshape(-1,A)**2,axis=1))
        def weight(part):
            return sum([max(1.9,len(word.replace(',','').replace('th','t').replace('dh','d').replace('aa','a').replace('ee','i').replace('oo','u'))**.83)+1.25 for word in part.split()])+1.4*part.count(',')
        pr=np.cumsum([weight(p) for p in parts])
        end=n-(18 if i==40 else 0)
        cuts=[0]
        for e in pr[:-1]:
            target=start+(end-start)*e/pr[-1]
            positions=np.arange(max(cuts[-1]+10,int(target-.095*end)),min(int(target+.095*end)+1,end-9))
            score=envelope[positions]*6.8+((positions-target)/(.11*end))**2
            cuts.append(int(positions[np.argmin(score)]))
        cuts.append(end)
        for u,v,part in zip(cuts,cuts[1:],parts):
            words=part.split()
            ww=np.cumsum([weight(t) for t in words])
            caps.append([cursor+u,cursor+v,words,[int(round((v-u)*j/ww[-1])) for j in ww]])
        cursor+=n
    return spans,caps,np.concatenate(chunks)
if __name__=='__main__':
    spans,caps,x=timeline()
    write(D/'narrator.wav',x)
    print('seconds',len(x)/RATE)
    for i,(u,v) in enumerate(spans):
        print(i,round(u/F,2),round(v/F,2),script()[i][1][0])
    (D/'time.txt').write_text(''.join(f'{u} {v}\n' for u,v in spans))
    (D/'subs.json').write_text(json.dumps(caps))
