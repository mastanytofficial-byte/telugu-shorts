"""Shared daily entry point. No publishing credentials or state writes."""
import argparse,json,os,hashlib,shutil,subprocess,sys,time
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'factverse'))
from editions import EDITIONS,bind
from editor import compose,validate
from footage import assemble,render_with_replacements
from sources import CATEGORIES,read,queue,topics,digest,key
from cut import encode,narrate,timed,layout,VOICES,FPS

OUTPUT=('short.mp4','short.srt','cover.jpg')


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def candidate(topic,state,history,tmp,output):
    print('TRY',topic.category,topic.name,flush=True)
    lines=read(topic)
    past=set(state.get('sourceDigests',[]))
    fragments=[s for s in lines if digest(s) not in past]
    if len(fragments)<2:raise ValueError('Used this evidence before')
    if topic.name in EDITIONS:
        selected=fragments
        info=bind(topic,selected)
    else:
        selected=fragments[:15]
        info=compose(topic,selected,state)
    shots=info['shots']
    print('DIALOGUE',' '.join(s['line'] for s in shots),flush=True)
    for s in shots: layout(s['line'])
    if info['writer']==info['reviewer'] or validate(info,selected,state)!=shots:
        raise ValueError('Missing review or changed script')
    items,tiles=assemble(topic,shots,history,())
    tracks=narrate(topic.category,shots)
    spans,v=timed(shots,tracks)
    chosen,measurements=render_with_replacements(topic,shots,items,tiles,tmp,spans,v,encode)
    for s,(_,a,b),item in zip(shots,spans,chosen,strict=True):
        s.update(start=a/FPS,end=b/FPS,media={k:item[k] for k in ('id','url','by')})
    if len(set(t['media']['id'] for t in shots))!=6:
        raise ValueError('Repeated footage')
    info.update(version=4,title=shots[0]['line'],topic=topic.name,category=topic.category,
                source=topic.url,voice=VOICES[topic.category],seconds=spans[-1][-1]/FPS,
                measurements=measurements,hashes={name:file_hash(tmp/name) for name in OUTPUT},
                run=os.environ.get('GITHUB_RUN_ID','local'),commit=os.environ.get('GITHUB_SHA','local'),
                ref=os.environ.get('GITHUB_REF','local'),verified=int(time.time()),
                state=file_hash(ROOT/'state.json'),mode='scheduled' if output==ROOT/'work'/'verified' else 'preview')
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
                    return candidate(topic,state,history,Path(tmp),output)
            except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError,KeyError) as exc:
                message=str(exc)[:175] if isinstance(exc,(ValueError,RuntimeError)) else type(exc).__name__
                print('REJECT',topic.name,message,flush=True)
                if 'No usable response' in message:
                    raise
    raise RuntimeError('No candidate passed all checks. Nothing to publish.')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',choices=CATEGORIES,nargs='+')
    parser.add_argument('--fresh',action='store_true')
    args=parser.parse_args()
    if args.fresh and not args.preview:parser.error('Fresh samples require a category')
    state=json.loads((ROOT/'state.json').read_bytes())
    if args.preview:
        failed=[]
        for cat in args.preview:
            try:
                folder=ROOT/'samples'/(('fresh-' if args.fresh else '')+cat)
                info=generate(state,folder,cat,args.fresh)
                state.setdefault('mediaIds',[]).extend(s['media']['id'] for s in info['shots'])
            except RuntimeError as exc:
                print('NO RELEASE',cat,str(exc)[:140],flush=True)
                failed.append(cat)
        if failed:raise RuntimeError('Incomplete preview: '+','.join(failed))
    else:
        generate(state,ROOT/'work'/'verified')


if __name__=='__main__':
    main()
