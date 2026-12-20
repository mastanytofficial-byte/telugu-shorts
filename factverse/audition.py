"""Optional editorial audition. Use unique cache keys per line, artist and rate."""
from hashlib import sha256
from pathlib import Path
import json
from speech import voice, delivery, RATE, write
from stories import STORIES, validate
from discovery import build, GIANTS, widths
from evidence import SIZES, get, check


def key(story,cue):
    artist,pace = delivery(story,cue)
    return sha256(f'{artist}-{pace}-{cue.speech}'.encode()).hexdigest()[:24]


def audition(folder,only=None):
    folder.mkdir(exist_ok=True, parents=True)
    approved=json.loads((Path(__file__).parent/'reviewed.json').read_text())
    values = widths(get(SIZES))
    for story in (*STORIES, *(build(name,values) for name in GIANTS)):
        validate(story,approved)
        if story in STORIES:
            check(story)
        for cue in story.cues:
            if only and cue.shot not in only:
                continue
            path=folder/(key(story,cue)+'.wav')
            if path.exists():
                continue
            artist,pace = delivery(story,cue)
            x=voice(cue.speech,artist=artist,pace=pace)
            write(path,x)
            print(story.slug,cue.shot,artist,pace,round(len(x)/RATE,2),flush=True)


if __name__=='__main__':
    import sys
    audition(Path('previews/takes'),sys.argv[1:])
