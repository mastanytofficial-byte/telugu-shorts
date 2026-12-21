"""Subject names, agreement checks and shot anchoring for new Telugu scripts."""
import re

# Vocabulary only. A source passage must provide the fact and the answer.
TERMS={
    'Living corals':('పగడ','పగడాలు', 'A polyp is a tiny animal, పాలక means ruler. Use పాలిప్ only if explained.'),
    'Chameleon':('ఊసరవెల్లి|ఊసరవెల్ల|ఊసర|ఓసర','ఊసరవెల్లి','Tail is తోక. Eye is కన్ను. Always use neutral singular for this animal.'),
    'Zebra':('జీబ్రా|జీబ్ర|జీబ్ర','జీబ్రా','Stripes are చారలు.'),
    'Butterfly':('సీతాకోక','సీతాకోకచిలుక',''),
    'Sea otter':('నీటి కుక్క|ఆటర్','సీ ఆటర్',''),
    'Tides':('ఆటుపోట|ఆటు పోట|అలల పోటు|సముద్ర మట్టం','సముద్రపు ఆటుపోట్లు',''),
    'Sea salt':('ఉప్ప|సముద్ర','ఉప్పు',''),
    'Honey bee communication':('తేనెటీగ','తేనెటీగ',''),
    'How eyes see':('కంట|కంటి|కన్ను|కళ్|కల్','కన్ను','Retina is రెటీనా.'),
    'Moon phases':('చంద్ర|వెన్నెల','చంద్రుడు',''),
    'Giant panda':('పాండ','పాండా',''),
    'Woodpecker':('వడ్రంగి|వడ్రంగిపిట్ట','వడ్రంగిపిట్ట',''),
    'Elephant':('ఏనుగ','ఏనుగు','Trunk is తొండం.'),
    'Octopus':('ఆక్టోపస్|ఆక్టోప','ఆక్టోపస్',''),
    'Giraffe':('జిరాఫ','జిరాఫీ',''),
    'Cuttlefish':('కటిల్|కటిల్‌ఫిష్','కటిల్ ఫిష్',''),
    'Coffee roasting':('కాఫీ','కాఫీ',''),
    'Chocolate':('చాక్లె|చాకొలె','చాక్లెట్',''),
    'Popcorn kernel':('పాప్','పాప్‌కార్న్',''),
    'Taj Mahal':('తాజ్','తాజ్‌మహల్',''),
}


def style(topic):
    root,label,gloss=TERMS.get(topic.name,('','',''))
    intro=f'నేరుగా {label} అనే మాట మొదటి ప్రశ్నలోనే వాడు. {gloss}' if label else 'మొదటి ప్రశ్నలోనే విషయం ఏమిటో చెప్పు.'
    return intro+"""
రోజూ స్నేహితులతో మాట్లాడినట్టు రాయి. పూర్తికాని వాక్యాలు వద్దు. ఉన్నది ఉన్నట్టుగా చెప్పు. ఒకే ప్రశ్నకు మిగతా వాక్యాల్లో సమాధానం చెప్పాలి. విషయం మార్చకు.
For animals, plants and objects use అది, అవి and ఉంటుంది, ఉంటాయి, చేస్తుంది, చేస్తాయి. Never use human honorifics for them.
Style only, never borrow the fact or words: 'గింజ ఎలా పేలుతుంది? గింజలో కొద్దిగా నీరు ఉంటుంది. వేడెక్కగానే ఆ నీరు ఆవిరవుతుంది. దాంతో లోపల ఒత్తిడి పెరుగుతుంది. ఆ ఒత్తిడికి పైపొర చిట్లిపోతుంది. లోపలి పిండి ఒక్కసారిగా ఉబ్బుతుంది!'"""


def natural(topic,shots):
    lines=[s['line'].replace('\u200c','') for s in shots]
    text=' '.join(lines)
    if topic.name in TERMS:
        root,label,_=TERMS[topic.name]
        if not re.search(root,lines[0]):
            raise ValueError('Name the subject in the opening. Use '+label)
    if len(lines[0])<13 or not re.search(r'(ఎం|ఎల|ఏ|ఎక్క|ఎవ|ఎపు|ఎన్న|ఎంత|ఎటు|నా\?|దా\?|మా\?|లా\?|వా\?|ఆ\?|తాయా\?|టా\?|ా\?)',lines[0]):
        raise ValueError('Use a specific question with a subject, for example "ఏనుగు ఎలా వింటుంది?"')
    if topic.category in ('animal','ocean','food','earth_space','mindblowing'):
        if re.search(r'(?:తారు|స్తారు|న్నారు|కుంటారు|చారు|వారు|వాళ్లు)[.?!, ]',text):
            raise ValueError('Use non-human Telugu agreement, e.g. అవి చేస్తాయి instead of చేస్తారు')
    if (topic.name=='Living corals' and re.search('పాలక|లైమ్|నికెల్|మృతుల',text)) or (
        topic.category=='animal' and re.search(r'(?<![ఀ-౿])వాలు[ .,?!]',text)):
        raise ValueError('Incorrect Telugu term for this subject. Use simple everyday words')
    if re.search('బలాలు మార్చు|మారుతాయి నిరంతరం|అధిక జలస్థాయి',text):
        raise ValueError('Unnatural literal translation. Use గురుత్వాకర్షణ and నీటి మట్టం when relevant')
    if any(len(s.split())<3 for s in lines[1:]):
        raise ValueError('Complete each thought after the question in at least three words')
    if re.search('ఎందుకు|ఎలా',lines[0]) and not any(
        re.search(r'(దాంతో|అందుకే|కాబట్టి|ఎందుకంటే|అలా |అందులో|అప్పుడు|వల్ల|మూలంగా|కనుక|గానే|తోనే|కోసం|తుంది|తాయి|య్యే|ఉంటాయి|చేస్తాయి|తే )',s)
        for s in lines[2:]):
        raise ValueError('Explain how the answer follows from the observation')
    if lines[-1].endswith((',', 'గా.', 'కి.', 'లో.', 'తో.', 'లా.')):
        raise ValueError('Finish the last sentence with a clear answer and verb')


def anchor(topic,shots):
    # Preserve the subject when a model requests ambiguous footage like "vision" or "skeleton".
    base=re.sub('[^A-Za-z -]',' ',topic.subject).lower().split()
    if not base:raise ValueError('Missing subject')
    result=[]
    for i,s in enumerate(shots):
        if i==5:
            # Keep the independent answer query intact (e.g. brain after eye).
            result.append(dict(s,visual=s['visual'].lower().strip()))
            continue
        words=s['visual'].lower().split()
        extra=[w for w in words if w not in base and w not in ('the','of','a','and','in','on')]
        query=' '.join((base+extra)[:5])
        while len(query)>45:query=query.rsplit(' ',1)[0]
        result.append(dict(s,visual=query))
    return result
