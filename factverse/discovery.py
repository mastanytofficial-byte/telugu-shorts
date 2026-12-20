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
    if not (12750 <= values['Earth'] <= 12760 and GIANTS[name][2][0] <= values[name] <= GIANTS[name][2][1]):
        raise ValueError('Out of range or incorrect units')
    planet, earth = values[name], values['Earth']
    ratio = planet/earth
    n = round(ratio)
    if n not in NUMBER or abs(ratio-n) > .49:
        raise ValueError('Unsupported measurement for Telugu narration')
    spoken = NUMBER[n]
    return Story('width-'+name.lower(), f'{tel} వెడల్పు ఎన్ని భూములతో సమానం?',
        'earth_space', name+' equatorial diameter', SIZES,
        f'{name} {planet:,} km / Earth {earth:,} km = {ratio:.3f} at the equator. Round to {n}.', (
            Cue('guess', 'మన భూమి ఇంత చిన్నదా?', 'ఇంత చిన్నదా?'),
            Cue('pullback', ('మన భూమి పక్కన శని గ్రహాన్ని చూడండి!' if name=='Saturn'
                             else f'ఇదిగో, మన భూమి పక్కనే {tel}!'), tel),
            Cue('measure', 'ఇటు నుంచి అటు దాకా, ఎన్ని భూములు పడతాయంటారు?', 'అడ్డంగా ఎన్ని భూములు?'),
            Cue('earth', 'భూముల్ని ఇలా పక్కపక్కన పెడదాం.', 'భూమి వెడల్పు'),
            Cue('row', 'ఒకటి, రెండు, మూడు... లెక్కపెడుతున్నారా?', 'లెక్కపెట్టండి!'),
            Cue('result', f'దాదాపు {spoken} భూములు!', f'దాదాపు {n} భూములు!'),
            Cue('scale', 'అదీ ఒక్క వరుసలోనే! ఈ చివరి నుంచి ఆ చివరి దాకా.', 'ఒక్క వరుసలోనే!'),
            Cue('subscribe', 'మరిన్ని విశేషాలకు సబ్‌స్క్రైబ్ చేయండి!', 'సబ్‌స్క్రైబ్ చేయండి'),
        ))


def discover(state, done=(), fetch=get):
    values = widths(fetch(SIZES))
    options = [build(n,values) for n in GIANTS if n in values]
    if not options:
        raise ValueError('No usable planetary measurements')
    return values, choose(options,state,done)
