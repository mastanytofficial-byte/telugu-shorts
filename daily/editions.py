"""Editorial Telugu for a set of source-specific demonstrations.

Each segment is anchored to live evidence. Missing or stale material invalidates
the whole edition. These pass through the normal media, timing and upload gates.
"""
import re
from sources import digest

# A source sentence can support several consecutive spoken beats.
# Each beat includes a literal footage cue, not an invented reenactment.
EDITIONS={
'Sea salt': (
    (r'rocks on land.*salts dissolved',(
        ('సముద్రంలో ఉప్పెక్కడిది?', 'ocean waves'),
        ('ఓ కారణం మన నేల మీదున్న రాళ్లే!', 'river rocks'))),
    (r'rainwater.*slightly acidic.*erodes rocks',(
        ('వాననీటిలో కొద్దిగా ఆమ్లత్వం ఉంటుంది.', 'rain drops'),
        ('ఆ నీరు రాళ్లను నెమ్మదిగా కరిగిస్తుంది.', 'water over rocks'))),
    (r'ions.*streams and rivers.*ocean',(
        ('అలా కరిగిన లవణాలు నదులతో సముద్రానికి చేరతాయి.', 'river mouth'),)),
    (r'(?:salt|hydrothermal).*vents in the seafloor|sources.*openings in the seafloor',(
        ('సముద్రం అడుగునున్న రంధ్రాల నుంచి కూడా లవణాలు వస్తాయి!', 'underwater ocean'),)),
),
'Popcorn kernel': (
    (r'kernel.*pressure cooker',(
        ('పాప్‌కార్న్ ఎందుకు పేలుతుంది?', 'popcorn popping'),
        ('గింజలో కాస్త నీరు ఉంటుంది.', 'corn kernels'),
        ('వేడెక్కగానే ఆ నీరు ఆవిరవుతుంది.', 'popcorn machine'),
        ('గింజలో ఒత్తిడి పెరుగుతుంది.', 'popping corn'))),
    (r'pressure.*kernel ruptures.*starch',(
        ('ఆ ఒత్తిడికి గింజ పైపొర చిట్లిపోతుంది!', 'popcorn popping'),
        ('లోపలి పిండి ఒక్కసారిగా ఉబ్బిపోతే, అదే పాప్‌కార్న్!', 'popcorn'),)),
),
'Honey bee communication': (
    (r'bees communicate flower location.*danc',(
        ('తేనెటీగ డాన్స్ చేస్తుందా?', 'honey bees'),
        ('పూలు ఎక్కడున్నాయో చెప్పడానికే ఆ డాన్స్!', 'bee flower'))),
    (r'bee waggles.*straight line',(
        ('తుట్టెలో ఒంటిని ఊపుతూ నేరుగా కదులుతుంది.', 'beehive'),)),
    (r'waggle run.*specific angle',(
        ('అది కదిలే కోణం దిశను సూచిస్తుంది.', 'honeycomb bees'),)),
    (r'length.*waggle run.*how far',(
        ('మరి పూలు ఎంత దూరంలో ఉన్నాయో?', 'honeybee flowers'),
        ('నేరుగా కదిలే దారి పొడవే దానికి సంకేతం!', 'honey bees hive'))),
),
'How eyes see': (
    (r'brain turns.*images',(
        ('చూసేది కళ్లా, మెదడా?', 'human eye'),)),
    (r'light passes through the cornea',(
        ('కాంతి ముందుగా కంట్లోకి వెళ్తుంది.', 'eye macro'),)),
    (r'lens.*focus.*retina',(
        ('లెన్స్ ఆ కాంతిని రెటీనా మీద కేంద్రీకరిస్తుంది.', 'iris eye'),)),
    (r'photoreceptors.*electrical signals',(
        ('అక్కడి కణాలు కాంతిని విద్యుత్ సంకేతాలుగా మారుస్తాయి.', 'pupil eye'),)),
    (r'electrical signals.*optic.*brain',(
        ('ఆ సంకేతాలు నరం ద్వారా మెదడుకు చేరతాయి.', 'human brain'),)),
    (r'brain turns.*images',(
        ('వాటిని దృశ్యంగా మార్చేది మన మెదడే!', 'human eye closeup'),)),
),
}


def bind(topic,source):
    rows=[]
    for pattern,lines in EDITIONS[topic.name]:
        index=next((i for i,line in enumerate(source,1) if re.search(pattern,line,re.I)),None)
        if not index:
            raise ValueError('No live match for '+pattern)
        for text,visual in lines:
            rows.append(dict(line=text,visual=visual,ref=index))
    refs=sorted({s['ref'] for s in rows})
    return dict(shots=rows,writer='editorial-te',reviewer='source-rules-v4',
                references=[dict(index=i,digest=digest(source[i-1])) for i in refs])
