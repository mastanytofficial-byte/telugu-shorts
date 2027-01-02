"""Stereo exterior effects cut from two original location-style recordings."""
import numpy as np
from scipy.signal import resample_poly, butter, sosfilt
from pathlib import Path
import wave
from timing import D,F
S=48000
def load(f):
    with wave.open(str(f),'rb') as w:
        x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).astype(np.float32)/32768
        if w.getframerate()!=S:x=resample_poly(x,S//w.getframerate(),1,axis=0)
    return x
def mix():
    spans=np.loadtxt(D/'time.txt').astype(int)
    def q(k):
        i=int(k);a,b=spans[i]
        return (a+(b-a)*(k-i))/F
    voice=load(D/'narrator.wav')
    voice=sosfilt(butter(2,68,fs=S,btype='highpass',output='sos'),voice,axis=0)
    bed=np.zeros((len(voice),2),np.float32)
    if not (D/'sounds/farm.wav').exists() and not (D/'sounds/rain.wav').exists():
        print('Using the dry narrator for the preview')
        import subprocess
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(D/'narrator.wav'),'-ar',str(S),'-ac','2',str(D/'mix.wav')],check=True)
        return
    farm=load(D/'sounds/farm.wav')
    rain=load(D/'sounds/rain.wav')
    def spot(at,a,b,db,*,sound=farm,pitch=1,fades=.052,pan=0,lp=None,high=73):
        raw=sound[int(a*S):int(b*S)]
        shift=round(pitch*100)
        x=resample_poly(raw,100,shift,axis=0) if shift!=100 else raw.copy()
        if lp:x=sosfilt(butter(2,lp,fs=S,output='sos'),x,axis=0)
        x=sosfilt(butter(2,high,fs=S,btype='highpass',output='sos'),x,axis=0)
        x*=min(10**(db/20)/(x.std()+1e-8),.145/np.max(np.abs(x)))
        f=min(int(fades*S),len(x)//2)
        u=.5-.5*np.cos(np.linspace(0,np.pi,f))
        x[:f]*=u[:,None]
        x[-f:]*=u[::-1,None]
        x*=np.sqrt([1-pan,1+pan])
        begin=int(round(at*S)); end=min(begin+len(x),len(bed))
        if begin<0:x=x[-begin:];begin=0
        if begin<end:bed[begin:end]+=x[:end-begin]
    # Scattered, alternating bird and breeze takes stay behind the narration.
    for j,t in enumerate([-.36,7.0,18.48,24.6,30.5,38.5,44.9,52,58.5,65,70.8,77.5,104.7,110,115.3,121.5,127.2,132.84]):
        spot(t,.25+(j%3)*.54,8.73,-43 if j%3 else -39.5,pitch=[1,.89,.97,1.14,.95][j%5],fades=.68,pan=.31*(-1)**j,high=190)
    for k in [1.35,3.1,6.27,8,11.4,17.05,19.02,21.5,23.03,31.44,36.6,40.0]:
        spot(q(k),21.07,24.07,-44.5,pitch=.89+.17*(k%2),fades=.36,pan=.32)
    # Rope brushing the rice and the two small water impacts.
    for k in [.4,2.28,4.014,22.76,23.42,24.066]:
        spot(q(k)-.058,3.01,3.79,-36.5,sound=rain,pitch=1.12,fades=.23,pan=-.16,high=1560)
    for k in [4.965,24.403]:
        spot(q(k)-.16,27.8,28.48,-32,pitch=1.41,fades=.027)
    for k in [5.511,24.691]:
        spot(q(k)-.15,24.31,25.26,-30.9,pitch=1.05,fades=.054)
    # Field water, shovel impacts, outlet wash, net lift and final drops.
    for k,d,p in [(7.21,-35,.85),(9.12,-33,1.28),(11.01,-34,1.1),(12.29,-36,1.39),(15.02,-31,1.16),(16.15,-42,1.04),(19.28,-33,1.39),(27.51,-31,.9),(30.08,-34,1.2),(35.068,-33,.93),(38.299,-35,1.18)]:
        spot(q(k),14.31,18.12,d,pitch=p,fades=.22,pan=.23)
    for k in [13.17,13.67,14.21,14.67]:
        spot(q(k)-.21,11.02,12.728,-33.1,pitch=1.16 if k<14 else .98,pan=.265,lp=6000)
    for k in [15.46,19.46,19.71,20.08,28.39,30.49,35.425,37.64,38.42,38.73,39.22]:
        spot(q(k)-.115,27.75,28.82,-34,pitch=.85+.198*(k%2),fades=.049,pan=.19)
    spot(q(24.89),0,9.73,-35.2,sound=rain,pitch=.84,fades=.89)
    spot(q(26.79),3.72,15.99,-33.86,sound=rain,pitch=.917,fades=2.14)
    spot(q(29.51),2.16,7.38,-38.3,sound=rain,fades=1.11,pitch=.906)
    spot(q(38.53)-.17,24.28,25.18,-30.49,pitch=.758)
    # A gentle peak limiter leaves the natural voice dynamics intact.
    x=voice+bed
    x=np.tanh(x*1.31)*.97
    x[-int(.603*S):]*=np.linspace(1,0,int(.603*S))[:,None]
    assert np.isfinite(x).all() and len(x)==round(spans[-1][1]*S/F)
    with wave.open(str(D/'mix.wav'),'wb') as f:
        f.setparams((2,2,S,0,'NONE','NONE'))
        f.writeframes(np.rint(x*32767).astype('<i2').tobytes())
    print('seconds',len(x)/S,'rms',x.std(),'peak',abs(x).max(),flush=True)
if __name__=='__main__':mix()
