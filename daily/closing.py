"""Rules used before recording and again against the final cut."""
import re

# A conservative list of spoken predicate endings. New constructions can be
# reviewed explicitly. An exclamation mark or a bare quantity is not an answer.
PREDICATE=re.compile(
    r'(?:తుంది|టుంది|తాయి|టాయి|తున్నాయి|తున్నాడు|తున్నది|తున్నాం|తున్నాను|తున్నారు|తుంటాయి|తుంటుంది|తుంటారు|తారు|తాం|'
    r'తాను|తాడు|వచ్చు|ొచ్చు|లేవు|లేదు|ఉంది|ఉన్నాయి|కాదు|కావు|యింది|యాడు|యారు|య్యాయి|ిచ్చింది|పడింది|డింది|'
    r'చింది|గింది)[.!]$')
FRAGMENT=re.compile(r'(?:వరకు|మాత్రమే|ఉంటే|అయితే|కాబట్టి|ఎందుకంటే|వల్ల|అందుకే|నుంచి|కోసం|కిలోలు|కిలోమీటర్లు|మీటర్లు|రోజులు|నెలలు|ఉన్నట్టే|అన్నట్టే|తెలుసా|చూశారా)[.!]$')
ADDITION=re.compile(r'^(?:మరో |ఇంకో |అంతేకా|ఇంకా ఓ |అదే కాక|పైగా |అలాగే |ఇక )|నుంచి కూడా ')
# When the result has a different visible subject, never search only for the hook.
OBJECTS=(
    (r'మెదడ','brain',r'\bbrain\b'),
    (r'సముద్ర','ocean',r'\b(?:ocean|sea|estuary|delta)\b'),
    (r'పాప్‌కార్న్','popcorn',r'\bpopcorn\b'),
    (r'తేనెటీగ','honeybee',r'\b(?:honey)?bees?\b'),
    (r'రెటీనా','retina',r'\b(?:retina|eye)\b'),
    (r'చంద్రు','moon',r'\bmoon\b'),
    (r'శని.*వలయ','saturn rings',r'\bsaturn\b.*\brings?\b'),
    (r'మంచుముక్క','ice',r'\bice\b'),
)
GENERIC={'background','abstract','nature','scene','footage','beautiful','video','detail',
         'animation','photo','image','view','close','closeup','macro','object','landscape','generic'}

def check(shots):
    if len(shots)!=6:
        raise ValueError('A final answer needs a full story')
    last=shots[-1]
    line=last['line']
    if (not shots[0]['line'].endswith('?') or len(line.split())<3
            or not PREDICATE.search(line) or FRAGMENT.search(line)
            or ADDITION.search(line) or line in [s['line'] for s in shots[:-1]]):
        raise ValueError('Finish with a complete Telugu sentence answering the opening. No isolated measure or extra topic.')
    visual=last['visual'].lower()
    if not set(visual.split())-GENERIC:
        raise ValueError('Show the specific object or result in the final sentence')
    for term,cue,visible in OBJECTS:
        if re.search(term,line) and not re.search(visible,visual):
            raise ValueError('In visuals[5] name the visible result. Include the English search term '+cue+'. Keep spoken lines Telugu.')
    return dict(question=shots[0]['line'],answer=line,visual=last['visual'],ref=last['ref'])


def readback(shots,checklist):
    """The independent reviewer must identify the answer *in the closing shot*."""
    answer=checklist.get('answer')
    focus=checklist.get('focus')
    return (isinstance(answer,str) and len(answer.split())>=2
            and answer in shots[-1]['line']
            and isinstance(focus,str) and len(focus.strip())>=3
            and focus.strip().lower() in shots[-1]['visual'].lower().split()
            and focus.strip().lower() not in GENERIC
            and all(checklist.get(k) is True for k in (
                'supported','telugu','coherent','safe','fresh','resolves','connected','illustrated')))
