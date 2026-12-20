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
        Cue('offer', 'ఆఫర్ ఉన్న రెండోదేనా?', 'ఆఫర్ ఉన్నదా?'),
        Cue('scan', 'ఒక్కసారి బిల్లు చూడండి!', 'ఇదిగో బిల్లు!'),
        Cue('same', 'ఏది కొన్నా, తొమ్మిది వందల తొంభై తొమ్మిది రూపాయలే!', 'రెండింటికీ ఒకే ధర!'),
        Cue('anchor', 'మరి రెండోది ఎందుకు చవకగా అనిపించొచ్చు?', 'మరి తేడా ఎక్కడ?'),
        Cue('tag', 'అక్కడ కొట్టేసిన ధర చూశారా? రెండు వేల రూపాయలు!', 'పాత ధర గుర్తుందా?'),
        Cue('compare', 'మనకు తెలియకుండానే ఇప్పటి ధరని ఆ రెండు వేలతో పోల్చి చూడొచ్చు.', 'పోలిక అక్కడే మొదలవుతుంది.'),
        Cue('name', 'దీన్నే యాంకరింగ్ అంటారు.', 'యాంకరింగ్'),
        Cue('ask', 'ఇప్పుడు ఆ పాత ధర తీసేస్తే, ఏది ఎంచుకుంటారు?', 'ఇప్పుడేది కొంటారు?'),
        Cue('subscribe', 'ఇంకో విశేషం కోసం సబ్‌స్క్రైబ్ చేయండి!', 'సబ్‌స్క్రైబ్ చేయండి'),
    )
)

VENUS = Story(
    'venus', 'శుక్రుడిపై ఏడాది గడిచినా ఇంకా ఏం మిగిలింది?', 'earth_space',
    'Venus rotation', 'https://science.nasa.gov/venus/venus-facts/',
    'Rounded Earth days on Venus. Solar orbit 225, sidereal rotation 243. The latter is not sunrise to sunrise.',
    (
        Cue('planet', 'ఏడాది కూడా సరిపోదా?', 'ఏడాది సరిపోదా?'),
        Cue('puzzle', 'ఈ గ్రహం తన చుట్టూ తాను ఒక్కసారి తిరగడానికి ఏడాది కూడా సరిపోదు!', 'ఒక్కసారి తిరగడానికి!'),
        Cue('reveal', 'ఆ గ్రహమే శుక్రుడు!', 'శుక్రుడు'),
        Cue('orbit', 'శుక్రుడు సూర్యుడి చుట్టూ ఓ చుట్టు తిరిగితే, అక్కడ ఏడాది గడిచినట్టే.', 'సూర్యుడి చుట్టూ'),
        Cue('year', 'మన లెక్కలో దాదాపు రెండు వందల ఇరవై ఐదు రోజులు.', 'సుమారు 225 రోజులు'),
        Cue('turn', 'మరి తన చుట్టూ తాను తిరగడానికి?', 'తన చుట్టూ తాను?'),
        Cue('spin', 'దాదాపు రెండు వందల నలభై మూడు రోజులు!', 'సుమారు 243 రోజులు'),
        Cue('gap', 'అంటే, ఏడాది పూర్తయ్యాక కూడా ఇంకెన్ని రోజులు కావాలి?', 'ఇంకెన్ని రోజులు?'),
        Cue('difference', 'సుమారు పద్దెనిమిది రోజులు!', 'ఇంకా దాదాపు 18 రోజులు!'),
        Cue('subscribe', 'మరిన్ని విశేషాలకు సబ్‌స్క్రైబ్ చేయండి!', 'సబ్‌స్క్రైబ్ చేయండి'),
    )
)

STORIES = (PRICE, VENUS)


def validate(story, approved):
    if approved.get(story.slug) != story.fingerprint():
        raise ValueError('Unreviewed change to evidence, Telugu copy or shot plan')
    validate_copy(story)


def validate_copy(story):
    if not 4 <= len(story.cues) <= 16 or story.cues[-1].shot != 'subscribe':
        raise ValueError('Missing closing shot or invalid scene count')
    if (len(story.cues[0].speech.split()) > 5 or story.cues[0].speech.startswith(('మీకు తెలుసా', 'హలో'))
            or not story.cues[0].speech.endswith(('!', '?'))):
        raise ValueError('Replace generic opening')
    if any('సబ్' in c.speech for c in story.cues[:-1]) or 'సబ్‌స్క్రైబ్' not in story.cues[-1].speech:
        raise ValueError('One short call to action at the end')
    if len({c.caption.strip() for c in story.cues}) != len(story.cues):
        raise ValueError('Repeated screen copy')
    shots = set()
    for cue in story.cues:
        if cue.shot in shots or not 2 <= len(cue.speech.split()) <= 11:
            raise ValueError('Duplicate shot or overloaded sentence')
        shots.add(cue.shot)
        if not re.fullmatch(r'[\u0c00-\u0c7f\u200c\u200d ,.?!]+', cue.speech):
            raise ValueError('Use Telugu words for speech, including numbers')
        if not re.search(r'[ఀ-౿]', cue.caption) or len(cue.caption) > 44 or len(cue.caption.split()) > 6:
            raise ValueError('Missing or oversized Telugu caption')


def choose(stories, state, already_previewed=()):
    """Preview queue never advances the production rotation."""
    seen = {t.casefold() for topics in state.get('usedTopics', {}).values() for t in topics}
    recent = state.get('recentRuns', [])
    prior = set(state.get('usedTitles', [])) | {x['title'] for x in recent}
    last_category = recent[-1]['category'] if recent else None
    candidates = [s for s in stories if s.topic.casefold() not in seen and s.title not in prior
                  and s.slug not in already_previewed]
    if not candidates:
        return None
    return max(candidates, key=lambda s: s.category != last_category)
