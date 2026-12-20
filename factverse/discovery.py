"""Build a fresh size comparison from a live NASA table, never a generated number."""
import html
import re
from stories import Cue, Story, choose
from evidence import get, SIZES

# Only allow objects with supported Telugu inflections and artwork.
GIANTS = {
    'Jupiter': ('గురుగ్రహం','గురుగ్రహాన్ని', (140000,145000)),
    'Saturn': ('శని గ్రహం','శని గ్రహాన్ని', (118000,122000)),
    'Neptune': ('నెప్ట్యూన్','నెప్ట్యూన్‌ని', (48000,50000)),
    'Uranus': ('యురేనస్','యురేనస్‌ని', (50000,52500)),
}
NUMBER = {4:'నాలుగు', 9:'తొమ్మిది', 11:'పదకొండు'}


def widths(source):
    plain = ' '.join(html.unescape(re.sub('<[^>]+>', ' ', source)).split())
    found = {}
    for name, (lo,hi) in {'Earth':(12750,12760), **{k:v[2] for k,v in GIANTS.items()}}.items():
        pattern = (rf'\b{name}(?:, [^.,]+,)? is the [^.]+\. [^.]*?equatorial diameter of (?:about )?'
                   r'[\d,]+ miles\s*\((?:about )?([\d,]+) kilometers\)')
        matches = set(re.findall(pattern,plain))
        if len(matches)==1:
            km = int(matches.pop().replace(',',''))
            if lo <= km <= hi:
                found[name] = km
    if 'Earth' not in found:
        raise ValueError('Earth reference missing or changed. Review source.')
    return found


def build(name, values):
    tel, obj, _ = GIANTS[name]
    planet, earth = values[name], values['Earth']
    ratio = planet/earth
    n = round(ratio)
    if n not in NUMBER or abs(ratio-n) > .49:
        raise ValueError('Unsupported measurement for Telugu narration')
    spoken = NUMBER[n]
    return Story('width-'+name.lower(), f'{tel} వెడల్పు ఎన్ని భూములతో సమానం?',
        'earth_space', name+' equatorial diameter', SIZES,
        f'{name} {planet:,} km / Earth {earth:,} km = {ratio:.3f} at the equator. Round to {n}.', (
            Cue('guess', f'{tel} పక్కన మన భూమి ఎంత చిన్నగా కనిపిస్తుందో చూద్దామా?',
                f'భూమి పక్కన {tel} ఎంత పెద్దగా ఉంటుంది?'),
            Cue('measure', 'రెండింటి మధ్య భాగంలో, ఒక అంచు నుంచి మరో అంచు వరకు కొలుద్దాం.',
                'భూమధ్యరేఖ దగ్గర వ్యాసాన్ని పోల్చుదాం.'),
            Cue('earth', 'ఇదిగో, ఇది మన భూమి వెడల్పు.', f'భూమి వ్యాసం సుమారు {earth:,} కి.మీ.'),
            Cue('giant', f'ఇప్పుడు అదే కొలతతో {obj} చూద్దాం.', f'{tel} వ్యాసం సుమారు {planet:,} కి.మీ.'),
            Cue('row', 'ఇలా భూముల్ని పక్కపక్కన పెడితే, దాదాపు ఎన్ని సరిపోతాయో లెక్కపెట్టండి.',
                'ఒక వరుసలో దాదాపు ఎన్ని సరిపోతాయి?'),
            Cue('result', f'జవాబు, దాదాపు {spoken} భూములు!', f'దాదాపు {n} భూములు!'),
            Cue('scale', 'ఇక్కడ మనం పోల్చింది వెడల్పు మాత్రమే. గ్రహం లోపల ఎన్ని పడతాయనేది వేరే లెక్క.',
                'ఇది వ్యాసాల పోలిక మాత్రమే.'),
            Cue('subscribe', 'ఇలాంటి మరిన్ని విశేషాల కోసం సబ్‌స్క్రైబ్ చేయండి.',
                'మరిన్ని విశేషాల కోసం సబ్‌స్క్రైబ్ చేయండి.'),
        ))


def discover(state, done=(), fetch=get):
    values = widths(fetch(SIZES))
    options = [build(n,values) for n in GIANTS if n in values]
    if not options:
        raise ValueError('No usable planetary measurements')
    return values, choose(options,state,done)
