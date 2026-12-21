"""Reviewed stories. Prices are hypothetical, dates and measurements are sourced.
Each cue is a complete spoken thought, a display caption and a matched shot.
"""
from dataclasses import dataclass
import hashlib
import json
import re


@dataclass(frozen=True)
class Cue:
    shot: str
    speech: str
    caption: str


@dataclass(frozen=True)
class Story:
    slug: str
    title: str
    category: str
    topic: str
    source: str
    finding: str
    cues: tuple

    def fingerprint(self):
        value = [self.slug, self.title, self.category, self.topic, self.source, self.finding,
                 [(c.shot, c.speech, c.caption) for c in self.cues]]
        return hashlib.sha256(json.dumps(value, ensure_ascii=False).encode()).hexdigest()


PRICE = Story(
    'price', 'ఈ రెండు షర్టుల్లో ఏది చవక?', 'psychology',
    'Anchoring Bias', 'https://pubmed.ncbi.nlm.nih.gov/20923048/',
    'A reference price can influence product valuation. The shirt and both rupee amounts are an illustration.',
    (
        Cue('choice', 'ఏది చవకగా అనిపిస్తోంది?', 'ఏది చవక?'),
        Cue('offer', 'రెండో షర్టేనా?', 'రెండో షర్టేనా?'),
        Cue('scan', 'ఒక్కసారి బిల్లు చూడండి!', 'ఇదిగో బిల్లు!'),
        Cue('same', 'ఏది కొన్నా, తొమ్మిది వందల తొంభై తొమ్మిది రూపాయలే!', 'రెండింటికీ ఒకే ధర!'),
        Cue('anchor', 'మరి రెండోది ఎందుకు చవకగా అనిపించొచ్చు?', 'మరి తేడా ఎక్కడ?'),
        Cue('tag', 'అక్కడ కొట్టేసిన ధర చూశారా? రెండు వేల రూపాయలు!', 'పాత ధర గుర్తుందా?'),
        Cue('compare', 'దాంతో పోలిస్తే, ఇప్పటి ధర తక్కువగా అనిపించొచ్చు.', 'పోలిక అక్కడే మొదలవుతుంది.'),
        Cue('name', 'దీన్నే యాంకరింగ్ అంటారు.', 'యాంకరింగ్'),
        Cue('subscribe', 'మరిన్ని విశేషాలకు సబ్‌స్క్రైబ్ చేయండి!', 'సబ్‌స్క్రైబ్ చేయండి'),
    )
)

VENUS = Story(
    'venus', 'శుక్రుడిపై ఏడాది గడిచినా ఇంకా ఏం మిగిలింది?', 'earth_space',
    'Venus rotation', 'https://science.nasa.gov/venus/venus-facts/',
    'Rounded Earth days on Venus. Solar orbit 225, sidereal rotation 243. The latter is not sunrise to sunrise.',
    (
        Cue('planet', 'ఇంత నెమ్మదిగానా?', 'ఇంత నెమ్మదిగానా?'),
        Cue('puzzle', 'ఈ గ్రహం తన చుట్టూ తాను తిరిగేలోపే ఏడాది గడిచిపోతుంది!', 'ఒక్క భ్రమణానికే ఏడాది దాటుతుంది!'),
        Cue('reveal', 'అది శుక్ర గ్రహం!', 'శుక్రుడు'),
        Cue('orbit', 'సూర్యుడి చుట్టూ ఒక్కసారి తిరిగితే, అక్కడ ఏడాది గడిచినట్టే.', 'సూర్యుడి చుట్టూ'),
        Cue('year', 'మన లెక్కలో దాదాపు రెండు వందల ఇరవై ఐదు రోజులు.', 'సుమారు 225 రోజులు'),
        Cue('turn', 'మరి తన చుట్టూ తాను తిరగడానికి?', 'తన చుట్టూ తాను?'),
        Cue('spin', 'దాదాపు రెండు వందల నలభై మూడు రోజులు!', 'సుమారు 243 రోజులు'),
        Cue('gap', 'అంటే, ఏడాది పూర్తయ్యాక కూడా ఇంకెన్ని రోజులు కావాలి?', 'ఇంకెన్ని రోజులు?'),
        Cue('difference', 'ఇంకా దాదాపు పద్దెనిమిది రోజులు పడతాయి.', 'ఇంకా దాదాపు 18 రోజులు పడతాయి.'),
        Cue('subscribe', 'మరిన్ని విశేషాలకు సబ్‌స్క్రైబ్ చేయండి!', 'సబ్‌స్క్రైబ్ చేయండి'),
    )
)

STORIES = (PRICE, VENUS)


def validate(story, approved):
    if approved.get(story.slug) != story.fingerprint():
        raise ValueError('Unreviewed change to evidence, Telugu copy or shot plan')
    validate_copy(story)


# An exact edit review and independent structural checks serve different purposes.
CUTS = {
    'price': 'choice offer scan same anchor tag compare name subscribe',
    'venus': 'planet puzzle reveal orbit year turn spin gap difference subscribe',
    'width-jupiter': 'guess measure earth batch pause result payoff',
    'width-saturn': 'guess measure earth batch pause result payoff',
    'width-neptune': 'guess measure earth first pause result detail payoff',
    'width-uranus': 'guess measure earth first pause result detail payoff',
}
REVEALS = {
    'price': ('name',r'యాంకరింగ్'),
    'venus': ('difference',r'పద్దెనిమిది|(?<![0-9])18(?![0-9])'),
    'width-jupiter': ('result',r'పదకొండు|(?<![0-9])11(?![0-9])'),
    'width-saturn': ('result',r'తొమ్మిది|(?<![0-9])9(?![0-9])'),
    'width-uranus': ('result',r'నాలుగు|(?<![0-9])4(?![0-9])'),
    'width-neptune': ('result',r'నాలుగో|(?<![0-9])4(?![0-9])'),
}


def validate_copy(story):
    comparison=story.slug.startswith('width-')
    if not 4 <= len(story.cues) <= 16:
        raise ValueError('Missing closing shot or invalid scene count')
    if (len(story.cues[0].speech.split()) > 5 or story.cues[0].speech.startswith(('మీకు తెలుసా', 'హలో'))
            or not story.cues[0].speech.endswith(('!', '?'))):
        raise ValueError('Replace generic opening')
    if comparison:
        from counting import WORDS, GROUPS, COUNT
        n=COUNT[story.slug.split('-')[1].title()]
        ending='అంచు దాటుతుంది' if story.slug=='width-neptune' else 'ఖాళీ మిగులుతుంది'
        if (not story.cues[0].speech.startswith(WORDS[n-2]+' భూములు') or
            not story.cues[0].caption.startswith(str(n-1)+' ') or
            not story.cues[-1].speech.endswith(ending+'.') or
            not story.cues[-1].caption.endswith(ending) or
            'కిలోమీట' not in story.cues[-1].speech or
            not story.cues[-1].speech.startswith('దాదాపు ') or any('సబ్' in c.speech for c in story.cues)):
            raise ValueError('Use a measurable challenge and end on a new finding')
        for cue in story.cues:
            if cue.shot=='pause' and cue.speech!='అరే! ఇంకా చోటుందే!':
                raise ValueError('Unexpected speech at reveal')
            if cue.shot=='batch':
                word=WORDS[(n-1)//2-1]
                if cue.speech!=f'ఇటు {word} భూములు, పక్కనే ఇంకో {word}!' or cue.caption!=f'{n-1} భూములు':
                    raise ValueError('Check the two equal groups')
            if cue.shot in GROUPS:
                words=re.findall(r'[ఀ-౿]+',cue.speech)
                if words!=[WORDS[k-1] for k in GROUPS[cue.shot]]:
                    raise ValueError('Narration skips or repeats a number')
    elif any('సబ్' in c.speech for c in story.cues[:-1]) or 'సబ్‌స్క్రైబ్' not in story.cues[-1].speech:
        raise ValueError('One short call to action at the end')
    if not comparison and not story.cues[-2].speech.endswith(('అంటారు.','పడతాయి.')):
        raise ValueError('Resolve the question before the sign-off')
    if len({c.caption.strip() for c in story.cues}) != len(story.cues):
        raise ValueError('Repeated screen copy')
    family = story.slug
    cuts = [cue.shot for cue in story.cues]
    if family not in CUTS or cuts!=CUTS[family].split():
        raise ValueError('The shot sequence does not match the explanation')
    answer,pattern = REVEALS[family]
    before = story.title+' '+' '.join(c.speech+' '+c.caption for c in story.cues[:cuts.index(answer)])
    reveal = story.cues[cuts.index(answer)]
    if re.search(pattern,before) or not all(re.search(pattern,s) for s in (reveal.speech,reveal.caption)):
        raise ValueError('Check when the answer is spoken and shown')
    shots = set()
    for cue in story.cues:
        if cue.shot in shots or not (1 if cue.shot=='eighth' else 2) <= len(cue.speech.split()) <= 11:
            raise ValueError('Duplicate shot or overloaded sentence')
        shots.add(cue.shot)
        if not re.fullmatch(r'[\u0c00-\u0c7f\u200c\u200d ,.?!]+', cue.speech):
            raise ValueError('Use Telugu words for speech, including numbers')
        if not re.search(r'[ఀ-౿]', cue.caption) or len(cue.caption) > 44 or len(cue.caption.split()) > 6:
            raise ValueError('Missing or oversized Telugu caption')


def choose(stories, state, already_previewed=()):
    """Preview queue never advances the production rotation."""
    def normalized(s):
        return ' '.join(re.sub(r'[^0-9a-zఀ-౿]+',' ',s.casefold()).split())
    seen = {normalized(t) for topics in state.get('usedTopics', {}).values() for t in topics}
    recent = state.get('recentRuns', [])
    prior = {normalized(t) for t in state.get('usedTitles', [])} | {normalized(x['title']) for x in recent}
    last_category = recent[-1]['category'] if recent else None
    candidates = [s for s in stories if normalized(s.topic) not in seen and normalized(s.title) not in prior
                  and s.slug not in already_previewed]
    if not candidates:
        return None
    return max(candidates, key=lambda s: s.category != last_category)
