"""Three original arrangements and picture-synchronous Foley."""
import numpy as np
from speech import RATE
from cosmos import row_times


def score(story, spans, fps, voice):
    n=len(voice)
    bed,fx=np.zeros(n),np.zeros(n)
    starts={c.shot:s/fps for c,s,_ in spans}
    rng=np.random.default_rng(67+len(story.slug))
    tau=2*np.pi

    def clip(bus,when,duration):
        i=round(when*RATE)
        segment=bus[i:i+round(RATE*duration)]
        return segment,np.arange(len(segment))/RATE

    def note(at,hz,amp,d,attack=.008,bus=bed,colour=.16,bend=0):
        seg,t=clip(bus,at,5*d)
        phase=tau*(hz*t+bend*(1-np.exp(-38*t)))
        env=np.minimum(1,t/attack)*np.exp(-t/d)
        seg+=amp*env*(np.sin(phase)+colour*np.sin(2.004*phase)+.07*np.sin(3*phase))

    def rustle(at,dur,amp,whoosh=False):
        seg,t=clip(fx,at,dur)
        noise=rng.normal(0,1,len(t))
        if whoosh:
            noise=np.convolve(noise,np.hanning(75)/6,mode='same')
            env=np.sin(np.pi*t/dur)**2
        else:
            noise=np.diff(noise,prepend=0)/2
            env=np.exp(-6*t/dur)
        seg+=amp*env*noise

    def resolve(at,root):
        note(at,root,.051,.195,.006,fx,.22,1.8)
        for i,scale in enumerate((2.,3.,5.)):
            note(at+.093*i,root*scale,.019,.26,.012,fx,.22)
    if story.slug=='price':
        # Muted bass, offbeat keys and a soft woodblock.
        for i,t in enumerate(np.arange(0,n/RATE,.236)):
            hz=(146.83,110,123.47,98)[i//8%4]
            if i%4 in (0,3):
                note(t,hz,.031,.116,colour=.31)
            if i%8 in (1,4,6):
                note(t,hz*(2,3,4)[i%3],.014,.10)
                note(t,hz*5,.009,.073)
            if i%4==2:
                note(t,218,.019,.031,bend=5.)
                rustle(t,.075,.008)
        # Till motor, scanner, struck tag and coins.
        for j in range(10):
            rustle(starts['scan']+.03*j,.05,.015)
        note(starts['scan']+.64,1210,.034,.079,.004,fx)
        for i,hz in enumerate([1035,1511,1924]):
            note(starts['same']+.074*i,hz,.021,.138,.003,fx,.093)
        for j in range(3):
            rustle(starts['tag']+.36+j*.108,.16,.029)
        resolve(starts['name'],164.81)
    elif story.slug=='venus':
        # Wide, slowly detuned minor pads and a ticking clock.
        for i,t in enumerate(np.arange(0,n/RATE,.612)):
            chord=((110,164.81,261.63),(87.31,130.81,220),(98,146.83,246.94),(82.41,123.47,196))[i//6%4]
            if i%6==0:
                for f in chord:
                    for delta in (0,.62):
                        note(t,f+delta,.017,1.86,.57,colour=.07)
            if i%3==0:
                note(t,chord[1]*3,.014,.318,.022,colour=.11)
            if starts['turn']<=t<starts['difference']:
                note(t,712 if i%2 else 553,.028,.028,.002,fx,.16,.22)
                rustle(t,.047,.011)
        rustle(starts['orbit']-.26,.76,.027,True)
        resolve(starts['reveal'],110)
        resolve(starts['difference'],220)
    else:
        # Pulsing fifths under a camera pullback. Each tiny Earth sounds once.
        for i,t in enumerate(np.arange(0,n/RATE,.295)):
            hz=(98,110,73.42,82.41)[i//8%4]
            if i%4==0:
                note(t,67,.043,.108,.009,bend=2.)
                note(t,hz,.027,.54,.05)
            if i%8 in (1,3,4,7):
                note(t,hz*(2,3,4,6)[i%4],.019,.21,.012)
            if i%8==0:
                note(t,hz*1.5,.028,.83,.18)
        rustle(starts['pullback']-.39,1.05,.043,True)
        note(starts['measure'],110,.041,.33,.006,fx,.2,2.)
        name=story.slug.split('-')[1].title()
        nworlds=int(next(w for c,_,_ in spans if c.shot=='result' for w in c.caption.split() if w.isdigit()))
        for i,p in enumerate(row_times(nworlds,name)):
            hit=starts['row']+p*(starts['result']-starts['row'])
            note(hit,350*2**(i/12),.038,.073,.003,fx,.23,1.1)
        resolve(starts['result'],196)
    for s in ('same','difference','result'):
        if s in starts:
            t=starts[s]
            rustle(t-.43,.47,.021,True)
            bed[round((t-.35)*RATE):round(t*RATE)]*=.12
    # Duck in 20 ms blocks with a short look-ahead. Keep transitions smooth.
    hop=RATE//50
    rms=np.sqrt(np.mean(voice.reshape(-1,hop)**2,axis=1))
    activity=np.convolve(np.minimum(1,rms/.045),np.ones(9)/9,mode='same')
    duck=1-.56*np.interp(np.arange(n),np.arange(len(activity))*hop,activity)
    bed*=duck
    fx*=np.sqrt(duck)
    signal=bed+fx
    target=.142*np.sqrt(np.mean(voice**2))
    signal*=min(1.75,target/(np.sqrt(np.mean(signal**2))+1e-9))
    signal*=np.minimum(1,np.arange(n)[::-1]/(RATE*.39))
    return signal
