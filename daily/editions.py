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
        ('సముద్రంలో ఉప్పు ఎక్కడిది?', 'ocean waves'),
        ('కొంత ఉప్పు నేల మీదున్న రాళ్ల నుంచే వస్తుంది!', 'river rocks'))),
    (r'rainwater.*slightly acidic.*erodes rocks',(
        ('వాననీటిలో కొద్దిగా ఆమ్లత్వం ఉంటుంది.', 'rain drops'),
        ('ఆ నీరు రాళ్లను మెల్లగా అరిగిస్తుంది.', 'water over rocks'))),
    (r'ions.*streams and rivers.*ocean',(
        ('కరిగిన లవణాలు నదుల ద్వారా సముద్రానికి చేరతాయి.', 'river mouth'),)),
    (r'(?:salt|hydrothermal).*vents in the seafloor|sources.*openings in the seafloor',(
        ('సముద్రం అడుగునున్న రంధ్రాల నుంచి కూడా లవణాలు వస్తాయి!', 'underwater ocean'),)),
),
'Popcorn kernel': (
    (r'kernel.*pressure cooker',(
        ('పాప్‌కార్న్ ఎలా పేలుతుంది?', 'popcorn popping'),
        ('మొక్కజొన్న గింజలో కొద్దిగా నీరు ఉంటుంది.', 'corn kernels'),
        ('వేడెక్కగానే ఆ నీరు ఆవిరవుతుంది.', 'popcorn machine'),
        ('గింజలో ఒత్తిడి పెరుగుతుంది.', 'popping corn'))),
    (r'pressure.*kernel ruptures.*starch',(
        ('ఆ ఒత్తిడికి గింజ పైపొర చిట్లిపోతుంది!', 'popcorn popping'),
        ('లోపలి పిండి ఒక్కసారిగా ఉబ్బిపోతే, అదే పాప్‌కార్న్!', 'popcorn'),)),
),
'Honey bee communication': (
    (r'bees communicate flower location.*danc',(
        ('తేనెటీగ డాన్స్ చేస్తుందా?', 'honey bees'),
        ('తోటి తేనెటీగలకు పూల దారి చెప్పడానికే!', 'bee flower'))),
    (r'bee waggles.*straight line',(
        ('తుట్టెలో ఒంటిని ఊపుతూ నేరుగా కదులుతుంది.', 'bees on honeycomb'),)),
    (r'waggle run.*specific angle',(
        ('ఆ కదలికలోని కోణం పూలు ఏ వైపున్నాయో చెబుతుంది.', 'bees honeycomb'),)),
    (r'length.*waggle run.*how far',(
        ('మరి పూలు ఎంత దూరంలో ఉన్నట్టు?', 'honeybee flowers'),
        ('నేరుగా ఎక్కువ దూరం కదిలితే పూలు దూరంగా ఉన్నట్టే!', 'honey bees hive'))),
),
'How eyes see': (
    (r'brain turns.*images',(
        ('చూసేది కళ్లా, మెదడా?', 'human eye'),)),
    (r'light passes through the cornea',(
        ('మొదట కాంతి కంట్లోకి వెళ్తుంది.', 'eye macro'),)),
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

EDITIONS.update({
'Moon phases': (
    (r'(?:illuminates half|illuminated half).*moon',(
        ('చంద్రుడు సన్నబడతాడా?', 'crescent moon'),)),
    (r'(?:reflected sunlight|reflects.*sunlight)',(
        ('చంద్రుడికి సొంత వెలుగు లేదు.', 'moon'),
        ('వెన్నెల అంటే తిరిగి మనవైపు వచ్చే సూర్యకాంతే!', 'moonlight'))),
    (r'sun always illuminates half',(
        ('చంద్రుడి మీద సగభాగానికి సూర్యకాంతి పడుతుంది.', 'moon surface'),
        ('చంద్రుడు భూమి చుట్టూ తిరుగుతుంటాడు.', 'moon sky'))),
    (r'illuminated half.*changes',(
        ('వెలుగున్న భాగం మనకు ఎంత కనిపిస్తుందనేదే మారుతుంది!', 'moon phases'),)),
),
'Taj Mahal': (
    (r'(?:false sarcophagi|likenesses of the tombs)',(
        ('తాజ్‌మహల్‌లో సమాధులెక్కడ?', 'Taj Mahal'),
        ('మధ్య గదిలో కనిపించేవే అనుకుంటున్నారా?', 'Taj Mahal Agra'),
        ('అవి అసలు సమాధుల నమూనాలు!', 'Taj Mahal marble'))),
    (r'actual burials.*below|real ones.*basement',(
        ('ముంతాజ్‌, షాజహాన్‌ల సమాధులు కింది గదిలో ఉన్నాయి.', 'Taj Mahal India'),)),
    (r'stairway leads.*lower tomb chamber',(
        ('కింది గదికి దారి ఎక్కడుందో తెలుసా?', 'Taj Mahal entrance'),
        ('దక్షిణ ద్వారం దగ్గర కిందికి మెట్లున్నాయి!', 'Taj Mahal arch'))),
),
'Paper currency': (
    (r'paper.*linen.*cotton',(
        ('డాలర్ నోటులో పత్తి?', 'dollar bill'),
        ('అమెరికా డాలర్ నోటుని ఓసారి చూడండి.', 'US dollar'),
        ('ఆ కాగితంలో ఎక్కువ భాగం పత్తే!', 'cotton plant'),
        ('మిగతా భాగం లినెన్‌తో తయారవుతుంది.', 'linen fabric'))),
    (r'fine lines.*dots and dashes',(
        ('మరి నోటు మీద బొమ్మల సంగతేంటి?', 'dollar portrait'),
        ('చిన్న చిన్న గీతలు, చుక్కలతో ఆ వివరాలు చెక్కుతారు!', 'dollar macro'))),
),
'Atomic clocks in GPS': (
    (r'clocks.*drift over time',(
        ('ఫోన్‌కి టైమ్ ఎలా తెలుస్తుంది?', 'phone clock'),
        ('ఫోన్‌లో కూడా ఓ గడియారం ఉంటుంది.', 'smartphone clock'),
        ('కాలం గడిచే కొద్దీ దాని లెక్క తప్పొచ్చు.', 'digital clock'),
        ('సెల్ టవర్ నుంచి వచ్చే సంకేతాలు దాన్ని సరిచేస్తాయి.', 'cell tower'))),
    (r'towers.*GPS.*satellites.*atomic clocks',(
        ('ఆ టవర్లకు ఉపగ్రహాల నుంచి సంకేతాలు వస్తాయి.', 'satellite in space'),
        ('ఆ ఉపగ్రహాల్లో ఉన్నవి అణు గడియారాలు!', 'satellite orbit'))),
),
'Floating ice': (
    (r'ice.*less dense.*liquid water.*float',(
        ('మంచు ఎందుకు తేలుతుంది?', 'ice cubes water'),
        ('మంచైనా, నీరైనా పదార్థం ఒక్కటే కదా?', 'ice melting'))),
    (r'(?:density.*mass.*volume|mass per unit volume)',(
        ('ఒకే పరిమాణంలో మంచునీ నీటినీ తీసుకుందాం.', 'ice water'),)),
    (r'ice.*less dense.*liquid water',(
        ('ఆ రెండింటిలో మంచు తేలికగా ఉంటుంది.', 'floating ice'),
        ('అంటే మంచు సాంద్రత తక్కువ.', 'iceberg'),
        ('అందుకే నీళ్లలో వేసిన మంచుముక్క పైకి వస్తుంది!', 'ice cubes glass'))),
),
'Stroop effect': (
    (r'(?:incongruent mismatch|font color.*mismatch)',(
        ('ఏ రంగులో రాశాం?', 'blue ink'),
        ('పదాన్ని చదవకుండా రంగు చెప్పండి.', 'blue paint'),
        ('ఎరుపు అని రాసినా, రంగు మాత్రం నీలం!', 'blue ink water'))),
    (r'(?:take longer.*errors|slower and more difficult)',(
        ('పదమూ రంగూ వేరైతే కాస్త తికమకగా ఉంటుంది.', 'color ink'),
        ('రంగు చెప్పడానికి ఎక్కువ సమయం పట్టొచ్చు.', 'colored ink'))),
    (r'stroop effect.*(?:delay|reaction time)',(
        ('దీన్నే స్ట్రూప్ ప్రభావం అంటారు!', 'blue color'),)),
),
})

