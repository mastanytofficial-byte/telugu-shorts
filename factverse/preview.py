"""Preview CLI. No YouTube client, write token or production state updates."""
import argparse
import json
from pathlib import Path
from stories import STORIES, validate, validate_copy, choose
from evidence import report, SIZES
from speech import tracks
from discovery import build, discover
from render import render
from art import frame

HERE = Path(__file__).resolve().parent
OUT = Path('previews')
PLAN = Path('.factverse-plan.json')


def verify(mode, done):
    reviews = json.loads((HERE / 'reviewed.json').read_text())
    state = json.loads((HERE.parent / 'state.json').read_text())
    stories = list(STORIES)
    matches = {}
    values, fresh = discover(state,done)
    if fresh:
        stories.append(fresh)
        matches[fresh.slug] = dict(source=SIZES, widths=values, finding=fresh.finding,
            fingerprint=fresh.fingerprint(), status='live-match', publish=False)
    if mode == 'next':
        chosen = choose(stories,state,done)
        stories = [chosen] if chosen else []
    if not stories:
        raise ValueError('No unused supported topics. Do not repeat an upload.')
    plan = {}
    for story in stories:
        validate_copy(story)
        if story.slug in matches:
            evidence = matches[story.slug]
        else:
            validate(story, reviews)
            evidence = report(story)
        if mode == 'next' and evidence['status'] != 'live-match':
            raise ValueError('Source unavailable for new episode')
        print(story.slug, evidence['status'], story.source, flush=True)
        for cue in story.cues:
            frame(story,cue,.7,1,.25,evidence.get('widths'))
        plan[story.slug] = evidence
    PLAN.write_text(json.dumps(plan, indent=2))


def generate():
    reviews = json.loads((HERE / 'reviewed.json').read_text())
    for slug,data in json.loads(PLAN.read_text()).items():
        if slug.startswith('width-'):
            story = build(slug.split('-')[1].title(),data['widths'])
            validate_copy(story)
        else:
            story = next(s for s in STORIES if s.slug==slug)
            validate(story, reviews)
        if data['fingerprint'] != story.fingerprint() or data['publish'] is not False:
            raise ValueError('Plan changed since source review')
        render(story,list(tracks(story)),OUT,data)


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
