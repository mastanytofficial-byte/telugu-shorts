"""Read-only preview CLI. There is deliberately no upload path."""
import argparse
import json
from pathlib import Path
from stories import STORIES, validate, choose
from evidence import report
from speech import tracks

HERE = Path(__file__).resolve().parent
OUT = Path('previews')


def verify():
    reviews = json.loads((HERE / 'reviewed.json').read_text())
    state = json.loads((HERE.parent / 'state.json').read_text())
    plan = choose(STORIES, state)
    print('Next eligible topic:', plan.topic if plan else 'none available')
    for story in STORIES:
        validate(story, reviews)
        evidence = report(story)
        print(story.slug, evidence['status'], story.source, flush=True)
        OUT.mkdir(exist_ok=True)
        (OUT / (story.slug + '.json')).write_text(json.dumps(evidence, indent=2))


def render():
    reviews = json.loads((HERE / 'reviewed.json').read_text())
    for story in STORIES:
        validate(story, reviews)
        data = json.loads((OUT / (story.slug + '.json')).read_text())
        if data['fingerprint'] != story.fingerprint():
            raise ValueError('Changed since source review')
        list(tracks(story, OUT / 'speech'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--verify', action='store_true')
    action.add_argument('--render', action='store_true')
    if parser.parse_args().verify:
        verify()
    else:
        render()
