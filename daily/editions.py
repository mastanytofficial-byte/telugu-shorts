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
        ('కొంత ఉప్పు నేల మీదున్న రాళ్ల నుంచే వస్తుంది.', 'rocks in stream'))),
    (r'rainwater.*slightly acidic.*erodes rocks',(
        ('వాననీటిలో కొద్దిగా ఆమ్లత్వం ఉంటుంది.', 'rain falling on stones'),
        ('ఆ నీరు రాళ్లను మెల్లగా అరిగిస్తుంది.', 'water over rocks'))),
    (r'ions.*streams and rivers.*ocean',(
        ('కరిగిన లవణాలు వాగుల నుంచి నదుల్లోకి చేరతాయి.', 'river rocks'),
        ('అలా రాళ్లలోని లవణాలు సముద్రానికి చేరతాయి.', 'river flowing into ocean'))),
),
'Popcorn kernel': (
    (r'kernel.*pressure cooker',(
        ('పాప్‌కార్న్ ఎలా పేలుతుంది?', 'popcorn popping'),
        ('మొక్కజొన్న గింజలో కొద్దిగా నీరు ఉంటుంది.', 'corn kernels'),
        ('వేడెక్కగానే ఆ నీరు ఆవిరవుతుంది.', 'popcorn machine'),
        ('గింజలో ఒత్తిడి పెరుగుతుంది.', 'popping corn'))),
    (r'pressure.*kernel ruptures.*starch',(
        ('ఆ ఒత్తిడికి గింజ పైపొర చిట్లిపోతుంది!', 'popcorn popping'),
        ('లోపలి పిండి ఉబ్బి పాప్‌కార్న్‌గా మారుతుంది!', 'popcorn'),)),
),
'Honey bee communication': (
    (r'dance.*(?:distance and direction|direction and distance)',(
        ('తేనెటీగ ఎలా దారి చూపుతుంది?', 'honey bees'),
        ('పూల దారి చెప్పేందుకు నాట్యం చేస్తుంది.', 'bee flower'))),
    (r'straight.line course.*wags vigorously',(
        ('ఒంటిని ఊపుతూ నేరుగా కదులుతుంది.', 'bees on honeycomb'),)),
    (r'angle.*flowers.*sun',(
        ('ఆ కదలికలోని కోణం పూలున్న దిశను సూచిస్తుంది.', 'honeybees honeycomb'),)),
    (r'distance to the food source increases.*duration.*increases',(
        ('మరి పూలు ఎంత దూరంలో ఉన్నాయో ఎలా తెలుస్తుంది?', 'bee collecting pollen'),
        ('పూలు దూరంగా ఉంటే, అది ఎక్కువసేపు నేరుగా కదులుతుంది.', 'bees on honeycomb'))),
),
'How eyes see': (
    (r'brain turns.*images',(
        ('చూసేది కళ్లా, మెదడా?', 'human eye'),)),
    (r'light passes through the cornea',(
        ('మొదట కాంతి కంట్లోకి వెళ్తుంది.', 'eye macro'),)),
    (r'lens.*focus.*retina',(
        ('ఆ కాంతి లెన్స్ గుండా రెటీనా మీద పడుతుంది.', 'iris eye'),)),
    (r'photoreceptors.*electrical signals',(
        ('అక్కడి కణాలు కాంతిని విద్యుత్ సంకేతాలుగా మారుస్తాయి.', 'pupil eye'),)),
    (r'electrical signals.*optic.*brain',(
        ('ఆ సంకేతాలు కంటి నరం ద్వారా మెదడుకు చేరతాయి.', 'eye anatomy'),)),
    (r'brain turns.*images',(
        ('మన మెదడు ఆ సంకేతాలను దృశ్యంగా మారుస్తుంది.', 'human brain'),)),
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
    return dict(shots=rows,writer='editorial-te',reviewer='source-rules-v5',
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
        ('అక్కడ కనిపించేవి సమాధుల నమూనాలు.', 'Taj Mahal marble'))),
    (r'stairway leads.*lower tomb chamber',(
        ('దక్షిణ ద్వారం దగ్గర మెట్లు ఉంటాయి.', 'Taj Mahal entrance'),
        ('ఆ మెట్లు కింది గదికి దారి తీస్తాయి.', 'Taj Mahal arch'))),
    (r'actual burials.*below|real ones.*basement',(
        ('ముంతాజ్‌, షాజహాన్‌ల అసలు సమాధులు కింది గదిలో ఉన్నాయి.', 'Taj Mahal Agra'),)),
),
'Paper currency': (
    (r'paper.*linen.*cotton',(
        ('డాలర్ నోటులో పత్తి ఉంటుందా?', 'dollar bill'),)),
    (r'fine lines.*dots and dashes',(
        ('నోటు మీద బొమ్మను దగ్గరగా చూడండి.', 'dollar portrait'),
        ('చిన్న గీతలు, చుక్కలతో ఆ వివరాలు చెక్కుతారు.', 'dollar macro'))),
    (r'paper.*linen.*cotton',(
        ('మరి ఆ బొమ్మను ముద్రించే కాగితం సంగతేంటి?', 'US dollar'),
        ('అందులో పత్తితో పాటు లినెన్ కూడా ఉంటుంది.', 'linen fabric'),
        ('డాలర్ నోటు కాగితంలో ఎక్కువ భాగం పత్తే ఉంటుంది.', 'cotton plant'))),
),
'Atomic clocks in GPS': (
    (r'clocks.*drift over time',(
        ('ఫోన్‌కి టైమ్ ఎలా తెలుస్తుంది?', 'phone clock'),
        ('ఫోన్‌లో కూడా ఓ గడియారం ఉంటుంది.', 'smartphone clock'),
        ('కాలం గడిచే కొద్దీ దాని లెక్క తప్పొచ్చు.', 'digital clock'))),
    (r'towers.*GPS.*satellites.*atomic clocks',(
        ('జీపీఎస్ ఉపగ్రహాల్లో అణు గడియారాలు ఉంటాయి.', 'satellite orbit'),
        ('వాటి నుంచి సెల్ టవర్లకు సంకేతాలు వస్తాయి.', 'cell tower'))),
    (r'clocks.*drift over time',(
        ('టవర్ సంకేతాలతో ఫోన్ తన సమయాన్ని సరిచేసుకుంటుంది.', 'smartphone clock'),)),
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
        ('అందుకే నీళ్లలో వేసిన మంచుముక్క పైకి తేలుతుంది!', 'ice floating in water'))),
),
'Stroop effect': (
    (r'(?:incongruent mismatch|font color.*mismatch)',(
        ('రంగు చెప్పడం కష్టమా?', 'blue ink'),
        ('పదాన్ని చదవకుండా రంగు చెప్పండి.', 'blue paint'),
        ('ఎరుపు అని రాసినా, రంగు మాత్రం నీలం!', 'blue ink water'))),
    (r'(?:take longer.*errors|slower and more difficult)',(
        ('పదమూ రంగూ వేరైతే కాస్త తికమకగా ఉంటుంది.', 'color ink'),)),
    (r'stroop effect.*(?:delay|reaction time)',(
        ('దీన్నే స్ట్రూప్ ప్రభావం అంటారు.', 'blue color'),)),
    (r'(?:take longer.*errors|slower and more difficult)',(
        ('అందుకే రంగు చెప్పడానికి ఎక్కువ సమయం పట్టొచ్చు.', 'blue ink'),)),
),
})
