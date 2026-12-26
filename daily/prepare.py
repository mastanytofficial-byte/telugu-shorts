"""Shared daily entry point. No publishing credentials or state writes."""
import argparse,json,os,hashlib,subprocess,sys,time
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'factverse'))
import closing
import measurements as measured
from editions import EDITIONS,bind
from editor import compose,validate
from footage import assemble,render_with_replacements
from sources import CATEGORIES,read,queue,topics,digest,evidence
from cut import encode,narrate,timed,layout,VOICES,FPS

OUTPUT=('short.mp4','short.srt','cover.jpg')


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def candidate(topic,state,history,tmp,output,*,example=False,scheduled_state=None):
    print('TRY',topic.category,topic.name,flush=True)
    production=scheduled_state is not None
    if production and example:raise ValueError('A preview cannot be promoted')
    state_file=scheduled_state if production else ROOT/'state.json'
    if production and json.loads(state_file.read_bytes())!=state:raise ValueError('Stale history')
    lines=read(topic)
    past=set(state.get('sourceDigests',[]))
    fragments=[s for s in lines if digest(s) not in past]
    if len(fragments)<2:raise ValueError('Used this evidence before')
    if topic.url in measured.LABELS:
        selected=lines
        info=measured.compose(topic,lines)
    elif production and topic.name in EDITIONS:
        # Bind the approved wording again from the live article. Require a
        # separate review of its actual pictures and spoken claims below.
        selected=fragments
        info=bind(topic,selected)
        info.update(writer='source-bound-te',reviewer='source-rules-v6')
    elif example:
        if output==ROOT/'work'/'verified':raise ValueError('Examples are for preview only')
        selected=fragments
        info=bind(topic,selected)
    else:
        selected=evidence(fragments,topic)
        info=compose(topic,selected,state)
    shots=info['shots']
    print('DIALOGUE',' '.join(s['line'] for s in shots),flush=True)
    for s in shots: layout(s['line'])
    verified=measured.verify(topic,lines,info,state) if topic.url in measured.LABELS else validate(info,selected,state)
    if info['writer']==info['reviewer'] or verified!=shots:
        raise ValueError('Missing review or changed script')
    info['closing']=closing.check(shots)
    if production:
        if any(r['digest'] in past for r in info['references']):raise ValueError('Evidence already used')
        if any(r.get('run')==os.environ['GITHUB_RUN_ID'] for r in state['recentRuns']):
            raise ValueError('Duplicate run')
    if 'focus' in info:
        shots[-1]['focus']=info['focus']
    items,tiles=assemble(topic,shots,history,())
    tracks=narrate(topic.category,shots)
    spans,v=timed(shots,tracks)
    chosen,measurements=render_with_replacements(topic,shots,items,tiles,tmp,spans,v,encode)
    for s,(_,a,b),item in zip(shots,spans,chosen,strict=True):
        s.update(start=a/FPS,end=b/FPS,media={k:item[k] for k in ('id','url','by')})
    if (closing.check(shots)!=info['closing'] or spans[-1][0].speech!=shots[-1]['line']):
        raise ValueError('Final shot differs from the checked answer')
    if len(set(t['media']['id'] for t in shots))!=6:
        raise ValueError('Repeated footage')
    # An unconstrained language-model draft is a preview until someone checks
    # the actual Telugu and media. A clean encode cannot certify semantics.
    info['requires_editor']=info['writer'] not in ('live-fields-te','editorial-te')
    if production:
        import inspect_cut
        movie=tmp/'short.mp4'
        captions,sheet=inspect_cut.inspect_frames(movie,spans)
        heard=inspect_cut.transcribe(movie)
        speech=inspect_cut.alignment(shots,heard)
        verdict=inspect_cut.visual_review(topic,info,selected,sheet)
        info.update(audit=dict(captions=captions,speech=speech,editor=verdict),requires_editor=False)
        if json.loads(state_file.read_bytes())!=state:raise ValueError('History changed during review')
    info.update(version=6 if production else 5,title=shots[0]['line'],topic=topic.name,category=topic.category,
                source=topic.url,voice=VOICES[topic.category],seconds=spans[-1][-1]/FPS,
                measurements=measurements,hashes={name:file_hash(tmp/name) for name in OUTPUT},
                run=os.environ.get('GITHUB_RUN_ID','local'),commit=os.environ.get('GITHUB_SHA','local'),
                ref=os.environ.get('GITHUB_REF','local'),verified=int(time.time()),
                state=file_hash(state_file),mode=('scheduled' if output==ROOT/'work'/'verified' else 'rehearsal') if production else 'preview')
    output.mkdir(exist_ok=True,parents=True)
    for name in OUTPUT:os.replace(tmp/name,output/name)
    (output/'review.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
    print('READY',topic.category,topic.name,info['seconds'],flush=True)
    return info


def generate(state,output,requested=None,fresh=False):
    history=state.get('mediaIds',[])
    (output/'review.json').unlink(missing_ok=True)
    seed=int(os.environ.get('GITHUB_RUN_NUMBER',0))
    first=state['runCount']%len(CATEGORIES)
    cats=[requested] if requested else [CATEGORIES[(first+i)%len(CATEGORIES)] for i in range(3)]
    for cat in cats:
        choices=[t for t in topics(cat) if t.name in EDITIONS] if requested else queue(state,cat,seed)
        if fresh:
            choices=[t for t in queue(state,cat,seed) if t.name not in EDITIONS]
        for topic in choices[:(1 if requested and not fresh else 3)]:
            try:
                with TemporaryDirectory() as tmp:
                    return candidate(topic,state,history,Path(tmp),output,example=bool(requested and not fresh))
            except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError,KeyError) as exc:
                message=str(exc)[:175] if isinstance(exc,(ValueError,RuntimeError)) else type(exc).__name__
                print('REJECT',topic.name,message,flush=True)
                if 'No usable response' in message:
                    raise
    raise RuntimeError('No candidate passed all checks. Nothing to publish.')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',choices=(*CATEGORIES,'next'),nargs='+',required=True)
    parser.add_argument('--fresh',action='store_true')
    args=parser.parse_args()
    if args.fresh and 'next' in args.preview:parser.error('The next story already uses fresh evidence')
    state=json.loads((ROOT/'state.json').read_bytes())
    if args.preview:
        failed=[]
        for cat in args.preview:
            try:
                folder=ROOT/'samples'/(('fresh-' if args.fresh else '')+cat)
                info=generate(state,folder,None if cat=='next' else cat,args.fresh)
                state.setdefault('mediaIds',[]).extend(s['media']['id'] for s in info['shots'])
            except RuntimeError as exc:
                print('NO RELEASE',cat,str(exc)[:140],flush=True)
                failed.append(cat)
        if failed:raise RuntimeError('Incomplete preview: '+','.join(failed))


if __name__=='__main__':
    main()
