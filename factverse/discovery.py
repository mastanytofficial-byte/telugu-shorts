"""Build a fresh size comparison from a live NASA table, never a generated number."""
import html
import re
from stories import Cue, Story, choose
from evidence import get, SIZES
from counting import COUNT, WORDS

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
    if n!=COUNT[name] or abs(ratio-n)>.49:
        raise ValueError('Unsupported measurement for Telugu narration')
    diff=planet-earth*n
    rounded=round(abs(diff)/100)*100
    distance={2700:'రెండు వేల ఏడు వందల',5700:'ఐదు వేల ఏడు వందల',
              100:'వంద',1500:'పదిహేను వందల'}
    if not rounded in distance or (diff<0)!=(name=='Neptune'):
        raise ValueError('The recorded comparison needs review')
    challenge=WORDS[n-2]
    shots=[
        Cue('guess',f'{challenge} భూములు సరిపోతాయా?',f'{n-1} భూములు సరిపోతాయా?'),
        Cue('measure',('వలయాల్ని పక్కన పెట్టి, శని గ్రహం వెడల్పు కొలుద్దాం!' if name=='Saturn'
                       else f'{tel} వెడల్పుని మన భూమితో కొలుద్దాం!'),
            'వలయాలు మినహాయించి' if name=='Saturn' else f'{tel} వెడల్పు'),
    ]
    if n>4:
        word=WORDS[(n-1)//2-1]
        shots.extend([Cue('earth','ఈ భూమి వెడల్పే మన కొలత.','భూమి వెడల్పు'),
                      Cue('batch',f'ఇటు {word} భూములు, పక్కనే ఇంకో {word}!',f'{n-1} భూములు')])
    else:
        shots.extend([Cue('earth','ఇలా పక్కపక్కన పెడదాం. లెక్కపెట్టండి!','భూమి వెడల్పు'),
                      Cue('first','ఒకటి, రెండు, మూడు...','లెక్కపెట్టండి!')])
    shots.append(Cue('pause','అరే! ఇంకా చోటుందే!','ఇంకా చోటుందే!'))
    if name=='Jupiter':
        shots.append(Cue('result','పదకొండు భూములు పెట్టాక కూడా, ఆ చిన్న ఖాళీ చూశారా?','11 భూములు!'))
    elif diff<0:
        shots.append(Cue('result','నాలుగో భూమి కొంచెం బయటకి వచ్చేసింది!','4వ భూమి అంచు దాటింది!'))
        shots.append(Cue('detail','ఎంత బయటకి వచ్చిందో తెలుసా?','ఎంత బయటకి?'))
    else:
        shots.append(Cue('result',f'{NUMBER[n]} భూములు పెట్టినా, కాస్త ఖాళీ మిగిలింది!',f'{n} భూములు!'))
        if n<=4:
            shots.append(Cue('detail','ఆ కాస్తా ఎంతో తెలుసా?','ఆ ఖాళీ ఎంత?'))
    closing='కిలోమీటర్ల ఖాళీ మిగులుతుంది.' if diff>0 else 'కిలోమీటర్లు అంచు దాటుతుంది.'
    label='ఖాళీ మిగులుతుంది' if diff>0 else 'అంచు దాటుతుంది'
    shots.append(Cue('payoff',f'దాదాపు {distance[rounded]} {closing}',f'సుమారు {rounded:,} కి.మీ. {label}'))
    return Story('width-'+name.lower(),f'{tel} వెడల్పుకి {challenge} భూములు సరిపోతాయా?',
        'earth_space', name+' equatorial diameter', SIZES,
        f'{name} {planet:,} km / Earth {earth:,} km = {ratio:.3f} at the equator. '
        f'{planet:,} - {n} x {earth:,} = {diff:+,} km. '
        f'Rounded absolute difference {rounded:,} km. Rings excluded.',tuple(shots))


def discover(state, done=(), fetch=get):
    values = widths(fetch(SIZES))
    options = [build(n,values) for n in GIANTS if n in values]
    if not options:
        raise ValueError('No usable planetary measurements')
    return values, choose(options,state,done)
