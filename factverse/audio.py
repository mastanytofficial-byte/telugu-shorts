"""Three original arrangements and picture-synchronous Foley."""
import numpy as np
from speech import RATE


def score(story, spans, fps, voice, hits):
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
        # An opening impact, bowed fifths and a rising sequence locked to the spoken count.
        note(0,62,.052,.54,.008,bus=fx,bend=5.)
        note(.01,124,.025,.24,.012,fx)
        count_start=starts.get('batch',starts.get('first'))
        for i,t in enumerate(np.arange(0,n/RATE,.378)):
            root=(98,73.416,87.307,65.406)[i//8%4]
            if i%8==0:
                for k in (1.5,2.,3.,4.):
                    note(t,root*k,.014,1.27,.46,colour=.075)
                    note(t,root*k+.7,.011,1.2,.54,colour=.075)
            if i%4==0:
                note(t,root,.034,.335,colour=.29)
            if t<count_start and i%4 in (1,2,3):
                note(t,root*(3,6,4,4.5)[i%4],.016,.27,.017,colour=.12)
            if count_start<=t<starts['pause'] and i%2==0:
                note(t,76,.021,.073,bend=1.9)
        rustle(starts['measure']-.54,.92,.029,True)
        rustle(starts['earth']-.22,.54,.023,True)
        notes=[293.66,329.63,392,440,493.88,587.33,659.26,783.99,880,987.77,1174.66]
        for cue,first,last in spans:
            for k,offset in hits.get(cue.shot,()):
                hit=(first+offset)/fps
                hz=notes[k-1]
                note(hit,hz,.028,.133,.003,fx,.13,.26)
                note(hit,hz/2,.023,.135,.008,fx,.13,.12)
                note(hit,80,.035,.046,.003,fx,.2,1.4)
        pause=starts['pause']
        bed[round((pause-.12)*RATE):round((starts['result']-.23)*RATE)]*=.08
        resolve(starts['result']+.04,146.83)
        rustle(starts['payoff']-.48,.64,.026,True)
        resolve(starts['payoff']+.18,196)
        for ratio in (1,1.5,2,3,4):
            note(n/RATE-1.06,98*ratio,.022,.52,.062,bed,.11)
    for s in ('same','difference'):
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
