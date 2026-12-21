"""Read-only preview CLI. One-use plans expire and launches never publish."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from stories import STORIES, validate, choose
from evidence import report, SIZES, get
from speech import tracks
from discovery import build, widths, GIANTS
from render import render, timeline, FPS
from art import frame
from materials import prepare

HERE = Path(__file__).resolve().parent
OUT = Path('previews')
PLAN = Path('.factverse-plan.json')
STATE = HERE.parent / 'state.json'
SUITE = ('price','venus','width-jupiter')


def reviews():
    data = json.loads((HERE/'reviewed.json').read_text())
    if sha256((HERE/'tee.webp').read_bytes()).hexdigest() != data['_shirt']:
        raise ValueError('The product artwork has changed')
    return data


def source_for(story, values):
    if story.slug.startswith('width-'):
        return dict(source=SIZES, widths=values, finding=story.finding,
                    fingerprint=story.fingerprint(), status='live-match', publish=False)
    return report(story)


def verify(mode, done):
    PLAN.unlink(missing_ok=True)
    approved = reviews()
    state = json.loads(STATE.read_bytes())
    values = widths(get(SIZES))
    available = {s.slug:s for s in STORIES}
    for name in GIANTS:
        if name in values:
            story = build(name,values)
            available[story.slug] = story
    if mode == 'next':
        seen = set(done)
        seen.update(p.stem for p in OUT.glob('*.json'))
        chosen = choose(available.values(),state,seen)
        if chosen is None:
            raise ValueError('No unused supported topics. Skipping repeat.')
        stories = [chosen]
    else:
        if not all(slug in available for slug in SUITE):
            raise ValueError('Suite comparison missing from source')
        stories = [available[slug] for slug in SUITE]
    plan = {}
    for story in stories:
        validate(story, approved)
        evidence = source_for(story, values)
        if evidence['status'] != 'live-match':
            raise ValueError('Cannot verify source for '+story.slug)
        print(story.slug, evidence['status'], story.source, flush=True)
        spans,_,hits = timeline(story,list(tracks(story)))
        for cue,a,b in spans:
            for p in (0,.55,.99):
                frame(story,cue,p,(a+p*(b-a))/FPS,.25,evidence.get('widths'),
                      hits.get(cue.shot,()),int(p*(b-a)))
        plan[story.slug] = evidence
    PLAN.write_text(json.dumps(dict(verified=time.time(),mode=mode,episodes=plan),indent=2))


def checked_episodes(plan):
    if not 0 <= time.time()-plan['verified'] <= 3600:
        raise ValueError('Expired verification. Run --verify again.')
    batch = plan['episodes']
    if not ((plan['mode']=='suite' and tuple(batch)==SUITE) or (plan['mode']=='next' and len(batch)==1)):
        raise ValueError('Unexpected preview batch')
    approved = reviews()
    for slug,data in batch.items():
        if slug.startswith('width-'):
            story = build(slug.split('-')[1].title(),data['widths'])
        else:
            story = next((s for s in STORIES if s.slug==slug),None)
        if not story or story.slug != slug:
            raise ValueError('Unsupported episode')
        validate(story,approved)
        if (data.get('fingerprint') != story.fingerprint() or data.get('publish') is not False
                or data.get('status') != 'live-match' or data.get('source') != story.source
                or data.get('finding') != story.finding):
            raise ValueError('Plan changed since source review')
        yield story,data


def generate():
    plan = json.loads(PLAN.read_text())
    PLAN.unlink()
    batch = list(checked_episodes(plan))
    prepare()
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUT) as temp:
        for story,data in batch:
            render(story,list(tracks(story)),Path(temp),data)
        for path in Path(temp).iterdir():
            os.replace(path,OUT/path.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--verify', action='store_true')
    action.add_argument('--render', action='store_true')
    parser.add_argument('--mode', choices=('suite','next'), default='suite')
    parser.add_argument('--seen', nargs='*', default=[])
    args = parser.parse_args()
    if args.verify:
        verify(args.mode, args.seen)
    else:
        generate()
