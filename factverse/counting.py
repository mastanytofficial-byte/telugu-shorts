"""Use the attacks in the recorded words to schedule the picture, captions and score."""
import numpy as np
from speech import RATE

WORDS=('ఒకటి','రెండు','మూడు','నాలుగు','ఐదు','ఆరు','ఏడు','ఎనిమిది','తొమ్మిది','పది','పదకొండు')
GROUPS={'first':(1,2,3)}
COUNT={'Jupiter':11,'Saturn':9,'Uranus':4,'Neptune':4}
MIN_STEP=.53
MAX_STEP=1.25


def voice_groups(track):
    # The reviewed count has a real break between each word. Reject ambiguous audio.
    step=RATE//100
    samples=track[:len(track)//step*step].reshape(-1,step)
    active=np.flatnonzero(np.sqrt((samples**2).mean(axis=1))>.012)
    return [int(g[0])*.01 for g in np.split(active,np.flatnonzero(np.diff(active)>10)+1)
            if len(g)>=5]


def schedule(story,tracks,spans,fps):
    if not story.slug.startswith('width-'):
        return {}
    name=story.slug.split('-')[1].title()
    n=COUNT[name]
    times={}
    absolute=[]
    for (cue,a,b),track in zip(spans,tracks,strict=True):
        if cue.shot=='batch':
            starts=voice_groups(track)
            if (n<=4 or not 2<=len(starts)<=3 or starts[0]>.14 or not 1.35<=starts[1]<=2.1
                or not 2.4<=(b-a)/fps<=3.5 or (b-a)/fps-starts[1]<.9 or absolute):
                raise ValueError('Missing or crowded comparison groups')
            times[cue.shot]=tuple((k,round(fps*t)) for k,t in zip(((n-1)//2,n-1),starts[:2]))
            absolute.extend(a+f for k,f in times[cue.shot])
            continue
        if cue.shot not in GROUPS and cue.shot!='result':
            continue
        numbers=GROUPS.get(cue.shot,(n,))
        onset=voice_groups(track)
        if cue.shot=='result':
            onset=onset[:1]
        if len(numbers)!=len(onset):
            raise ValueError('One clear speech attack per number is required')
        markers=tuple((k,round(t*fps)) for k,t in zip(numbers,onset))
        times[cue.shot]=markers
        for k,f in markers:
            if (len(absolute)+1!=k and not (n>4 and len(absolute)==2 and k==n)) or (b-a-f)/fps<.30:
                raise ValueError('Skipped number or unreadable count')
            if absolute:
                gap=(a+f-absolute[-1])/fps
                limit=4.1 if k==n else MAX_STEP
                if gap<MIN_STEP or gap>limit:
                    raise ValueError('Crowded or delayed count')
            absolute.append(a+f)
    if len(absolute)!=(3 if n>4 else n):
        raise ValueError('Comparison does not reach its answer')
    return times


def visible(markers,local_frame):
    if not markers:
        raise ValueError('No timing for this count')
    now=[pair for pair in markers if pair[1]<=local_frame]
    if not now:
        return (0 if len(markers)>1 else markers[0][0]-1),None
    number,begin=now[-1]
    return number,local_frame-begin
