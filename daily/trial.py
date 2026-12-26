"""Exercise the guided live writing route without rendering or approving a new story."""
import json
import prepare
from sources import topics,read,evidence,digest
from editor import compose
from closing import check


def trial(state):
    past=set(state.get('sourceDigests',[]))
    # Independent from the four named samples. Avoid recycled evidence.
    subjects=['Moon rotation','Hearing','Saturn rings']
    checked=0
    available={topic.name:topic for category in ['earth_space','human_body'] for topic in topics(category)}
    for name in subjects:
        topic=available[name]
        try:
            selected=evidence([line for line in read(topic) if digest(line) not in past],topic)
            print('EVIDENCE',name,len(selected),'sentences')
            if len(selected)<2:raise ValueError('No new passage')
            candidate=compose(topic,selected,state)
            if candidate['writer']==candidate['reviewer']:
                raise ValueError('Independent reviewer required')
            if prepare.validate(candidate,selected,state)!=candidate['shots']:
                raise ValueError('The final draft differs from the checked lines')
            for shot in candidate['shots']:
                prepare.layout(shot['line'])
            closing=check(candidate['shots'])
            print('DRAFT FOR EDITOR',name,closing['question'],closing['answer'],closing['visual'])
            print('DRAFT LINES',' '.join(s['line'] for s in candidate['shots']))
            print('REVIEW',candidate['writer'],candidate['reviewer'])
            checked+=1
        except (RuntimeError,ValueError,KeyError,OSError) as err:
            print('DRAFT HELD',name,str(err)[:170] if isinstance(err,(RuntimeError,ValueError)) else type(err).__name__)
            if 'No usable response' in str(err):break
    print('GUIDED DRAFT SUMMARY',checked,'of',len(subjects),'reached editorial review')
    return checked>0


if __name__=='__main__':
    if not trial(json.loads((prepare.ROOT/'state.json').read_bytes())):
        raise SystemExit('No guided draft passed the writing checks. All drafts remain on editorial hold.')
