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
    'price', 'అదే షర్టు, అదే ₹999. మరి ఆఫర్ ఎలా అనిపించింది?', 'psychology',
    'Anchoring Bias', 'https://pubmed.ncbi.nlm.nih.gov/20923048/',
    'A reference price can influence product valuation. The shirt and both rupee amounts are an illustration.',
    (
        Cue('shirt', 'ఈ షర్టుకి తొమ్మిది వందల తొంభై తొమ్మిది రూపాయలు ఇస్తారా?',
            'ఈ షర్టుకి ₹999 ఇస్తారా?'),
        Cue('old', 'ఇప్పుడు ఇదే షర్టు మీద రెండు వేల రూపాయల ధర చూశారనుకోండి.',
            'ఇప్పుడు పాత ధర ₹2,000 అనుకోండి.'),
        Cue('offer', 'ఆ ధర కొట్టేసి, ఆఫర్లో తొమ్మిది వందల తొంభై తొమ్మిదికే ఇస్తామంటున్నారు.',
            'ఆఫర్‌లో ₹999 మాత్రమే!'),
        Cue('choice', 'ఈసారి మంచి డీల్ అనిపించిందా?', 'ఈసారి మంచి డీల్ అనిపించిందా?'),
        Cue('same', 'కానీ షర్టు మారలేదు. మీరు కట్టే డబ్బూ మారలేదు.',
            'అదే షర్టు. అదే ధర.'),
        Cue('anchor', 'తేడా అంతా, మీరు ముందు చూసిన ఆ రెండు వేల రూపాయల్లోనే ఉంది.',
            'ముందు చూసిన ₹2,000 తేడా తెచ్చింది.'),
        Cue('compare', 'ఆ ధరతో పోల్చి చూస్తే, అదే షర్టు చవకగా అనిపించొచ్చు.',
            'దాంతో పోలిస్తే ₹999 చవకగా అనిపించొచ్చు.'),
        Cue('name', 'దీన్నే సైకాలజీలో యాంకరింగ్ అంటారు.',
            'దీన్నే యాంకరింగ్ అంటారు.'),
        Cue('ask', 'మరి ఆ పాత ధర కనిపించకపోతే, ఈ షర్టుకి మీరెంత ఇస్తారు?',
            'పాత ధర లేకపోతే మీరెంత ఇస్తారు?'),
        Cue('subscribe', 'ఇలాంటి మరిన్ని విశేషాల కోసం సబ్‌స్క్రైబ్ చేయండి.',
            'మరిన్ని విశేషాల కోసం సబ్‌స్క్రైబ్ చేయండి.'),
    )
)

VENUS = Story(
    'venus', 'శుక్రుడిపై ఏడాది గడిచినా ఒక్క చుట్టు పూర్తవదా?', 'earth_space',
    'Venus rotation', 'https://science.nasa.gov/venus/venus-facts/',
    'Rounded Earth days on Venus. Solar orbit 225, sidereal rotation 243. The latter is not sunrise to sunrise.',
    (
        Cue('planet', 'ఒక గ్రహం తన చుట్టూ తాను తిరిగేలోపే, దానిపై ఏడాది గడిచిపోతుంది!',
            'ఒక్కసారి తిరిగేలోపే ఏడాది గడిచిపోతుంది!'),
        Cue('reveal', 'ఆ గ్రహమే శుక్రుడు.', 'ఆ గ్రహమే శుక్రుడు.'),
        Cue('orbit', 'శుక్రుడు సూర్యుడి చుట్టూ ఒక్కసారి తిరిగితే, అక్కడ ఒక ఏడాది గడిచినట్టు.',
            'సూర్యుడి చుట్టూ ఒక చుట్టు అంటే ఒక ఏడాది.'),
        Cue('year', 'మన లెక్కలో దానికి సుమారు రెండు వందల ఇరవై ఐదు రోజులు పడుతుంది.',
            'అందుకు సుమారు 225 భూ రోజులు పడతాయి.'),
        Cue('turn', 'కానీ శుక్రుడు తన చుట్టూ తాను చాలా నెమ్మదిగా తిరుగుతాడు.',
            'తన చుట్టూ తాను నెమ్మదిగా తిరుగుతాడు.'),
        Cue('spin', 'ఒక్కసారి తిరగడానికి సుమారు రెండు వందల నలభై మూడు రోజులు పడుతుంది.',
            'ఒక భ్రమణానికి సుమారు 243 భూ రోజులు.'),
        Cue('bars', 'అంటే ఒక్క భ్రమణానికి, అక్కడి ఏడాది కంటే దాదాపు పద్దెనిమిది రోజులు ఎక్కువ పడుతుంది.',
            'ఏడాది కంటే దాదాపు 18 రోజులు ఎక్కువ!'),
        Cue('subscribe', 'మరిన్ని అంతరిక్ష విశేషాల కోసం సబ్‌స్క్రైబ్ చేయండి.',
            'అంతరిక్ష విశేషాల కోసం సబ్‌స్క్రైబ్ చేయండి.'),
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
    if story.cues[0].speech.startswith('మీకు తెలుసా'):
        raise ValueError('Replace generic opening')
    shots = set()
    for cue in story.cues:
        if cue.shot in shots or not 2 <= len(cue.speech.split()) <= 17:
            raise ValueError('Duplicate shot or overloaded sentence')
        shots.add(cue.shot)
        if not re.fullmatch(r'[\u0c00-\u0c7f\u200c\u200d ,.?!]+', cue.speech):
            raise ValueError('Use Telugu words for speech, including numbers')
        if not re.search(r'[ఀ-౿]', cue.caption) or len(cue.caption) > 90:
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
