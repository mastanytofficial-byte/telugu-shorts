"""One selection and QC path for both rehearsal and the live workflow."""
import argparse,json,os,subprocess,time
from pathlib import Path
from tempfile import TemporaryDirectory
from prepare import ROOT,candidate
from sources import CATEGORIES,queue,key
from editions import EDITIONS
from language import PLANS
from measurements import LABELS

ALIASES={'bee waggle dance':'honey bee communication','saturn s rings':'saturn rings',
         'tidal patterns':'tides','coral reef ecosystems':'living corals',
         'taste buds':'taste','ocean currents':'ocean current','solar flares':'solar flare',
         'tectonic plates':'tectonic plate','gps technology':'atomic clocks in gps'}


def choices(state,seed):
    used={key(t) for group in state.get('usedTopics',{}).values() for t in group}
    used|={ALIASES[k] for k in used if k in ALIASES}
    used.update(key(r['topic']) for r in state['recentRuns'] if r.get('topic'))
    first=state['runCount']%len(CATEGORIES)
    categories=CATEGORIES[first:]+CATEGORIES[:first]
    # Prioritize the due category. Visit all ten before a second pass.
    # A bad source or a missing clip must not pin rotation to a single topic.
    groups=[]
    for cat in categories:
        ordered=queue(state,cat,seed)
        eligible=[t for t in ordered if key(t.name) not in used]
        eligible.sort(key=lambda t: (t.name not in EDITIONS,t.url not in LABELS,t.name not in PLANS))
        groups.append(eligible)
    seen=set()
    for depth in (0,1):
        for topics in groups:
            if len(topics)<=depth:continue
            topic=topics[depth]
            if topic.url not in seen:
                seen.add(topic.url)
                yield topic


def run(state_file,output,seed):
    (output/'review.json').unlink(missing_ok=True)
    pending=[json.loads(p.read_bytes()) for p in (state_file.parent/'daily-pending').glob('*.json')]
    if any(r['run']==os.environ['GITHUB_RUN_ID'] for r in pending):
        raise RuntimeError('Unresolved submission for this run')
    state=json.loads(state_file.read_bytes())
    if type(state.get('runCount'))!=int or state['runCount']<0 or not all(
            isinstance(state.get(k),t) for k,t in [('recentRuns',list),('usedTopics',dict),('usedTitles',list)]):
        raise ValueError('Missing channel history')
    history=state.get('mediaIds',[])+[clip for r in pending for clip in r['media']]
    began=time.monotonic()
    for n,topic in enumerate(choices(state,seed)):
        if n>=14 or time.monotonic()-began>27*60:break
        if any(topic.url==r['source'] or topic.name==r['topic'] for r in pending):continue
        try:
            with TemporaryDirectory() as tmp:
                return candidate(topic,state,history,Path(tmp),output,scheduled_state=state_file)
        except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError,KeyError,IndexError,TypeError) as exc:
            reason=str(exc)[:220] if isinstance(exc,(ValueError,RuntimeError)) else type(exc).__name__
            print('HELD',topic.name,reason,flush=True)
            if reason.startswith(('Transcription unavailable','Media service unavailable','TTS returned HTTP',
                                  'Long TTS backoff','Speech service unavailable','API HTTP','API timeout')):
                break
    raise RuntimeError('Nothing passed all checks. No upload or history change.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--rehearse',type=Path,help='Path to a copy of the current main history')
    args=parser.parse_args()
    folder=ROOT/'work'/('rehearsal' if args.rehearse else 'verified')
    run(args.rehearse or ROOT/'state.json',folder,int(os.environ['GITHUB_RUN_NUMBER']))
