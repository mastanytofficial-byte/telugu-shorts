"""Subject names, agreement checks and shot anchoring for new Telugu scripts."""
import re
from closing import PREDICATE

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
    'Hearing':('చెవి|చెవు|చెవ్|విన|వింట|శబ్ద','శబ్దం','Use చెవిపొర for eardrum and ప్రకంపనలు for vibrations.'),
    'Moon rotation':('చంద్ర','చంద్రుడు','Rotation is తన చుట్టూ తాను తిరగడం. Orbit is భూమి చుట్టూ తిరగడం. Preserve the distinction.'),
    'Saturn rings':('శని','శని గ్రహం','Use వలయాలు for rings.'),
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
వాక్యాలన్నీ అది, అవి అంటూ మొదలుపెట్టకు. పేరు అవసరమైతే నేరుగా వాడు. ఒకే వాక్యంలో ఒకే మాటను మళ్లీ వాడకు. ప్రతి వాక్యానికి సరైన క్రియ ఉండాలి. ఉదాహరణకు 'ఇల్లంత పెద్దగా ఉంటాయి' అని రాయి. 'ఇల్లు పరిమాణం ఉంటాయి' అనకు.
Use neutral agreement for objects. Use 4–6 familiar words in each line after the question."""


def fluency(lines):
    if sum(s.startswith(('అది ','అవి ')) for s in lines[1:])>1:
        raise ValueError('Use అది or అవి to open at most one line. Use the actual subject or omit the pronoun.')
    for index,line in enumerate(lines,1):
        words=re.findall(r'[ఀ-౿]+',line)
        repeated={w for w in words if len(w)>=4 and words.count(w)>1}
        if repeated:
            raise ValueError(f'Line {index} repeats a word. Express the comparison only once.')
        if re.search('ఇల్లు పరిమాణం|అది ప్రయాణ|ధూళి పరిమాణపు|అంతర్గతంగా|గుర్తించి వినిపిస్తుంది',line):
            raise ValueError(f'Line {index} sounds translated. Use an everyday Telugu phrase.')
        if 1<index<6 and not line.endswith('?') and not (
                PREDICATE.search(line) or re.search(r'(?:సమానం|ఒక్కటే|ఒకటే|అంతే|తోనే|టాడు|టాం|ఉంటాడు|తుంటాడు|యే)[.!]$',line)):
            raise ValueError(f'Line {index} needs a complete predicate. Use a simple spoken verb, no noun fragments.')


def natural(topic,shots):
    lines=[s['line'].replace('\u200c','') for s in shots]
    text=' '.join(lines)
    if topic.name in TERMS:
        root,label,_=TERMS[topic.name]
        if not re.search(root,lines[0]):
            raise ValueError('Name the subject in the opening. Use '+label)
    if len(lines[0])<13 or not re.search(r'(ఎం|ఎల|ఏ|దేని|ఎదీ|ెందు|ెక్కడ|ెంత|ఎక్క|ఎవ|ఎపు|ఎన్న|ఎంత|ఎటు|నా\?|దా\?|మా\?|లా\?|వా\?|ఆ\?|తాయా\?|టా\?|ా\?)',lines[0]):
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
    fluency(lines)
    if re.search('ఎందుకు|ఎలా',lines[0]) and not any(
        re.search(r'(దాంతో|అందుకే|కాబట్టి|ఎందుకంటే|అలా |అందులో|అప్పుడు|వల్ల|మూలంగా|కనుక|గానే|తోనే|కోసం|తుంది|తాయి|య్యే|ఉంటాయి|చేస్తాయి|తే )',s)
        for s in lines[2:]):
        raise ValueError('Explain how the answer follows from the observation')
    if lines[-1].endswith((',', 'గా.', 'కి.', 'లో.', 'తో.', 'లా.')):
        raise ValueError('Finish the last sentence with a clear answer and verb')


def visual_terms(query):
    # Convert search phrasing, never narration. The independent reader checks
    # the normalized query and the editor still sees the original sentence.
    if not isinstance(query,str) or re.search(r'[^a-zA-Z ,’\x27-]',query):
        raise ValueError('Visual queries must contain English words only')
    plain=re.sub(r"[’']s\b",'',query.casefold())
    plain=re.sub(r'\blunar\b','moon',plain)
    words=' '.join(plain.replace(',',' ').split())
    if not re.fullmatch('[a-z][a-z -]{1,44}',words) or len(words.split())>5:
        raise ValueError('Limit each visual query to one to three concrete English words')
    return words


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


# Reviewed wording. Every option in a row expresses the same source claim.
# Neither a changed article nor a failed free-form draft may trigger a substitute.
PLANS={
    'Moon rotation':(
        ('same hemisphere faces','moon',('చంద్రుడి ఒకే వైపు ఎందుకు?', 'చంద్రుడి ఒక వైపే కనిపిస్తుందా?')),
        ('complete orbit around Earth','moon earth',('చంద్రుడు భూమి చుట్టూ తిరుగుతాడు.',)),
        ('rotates or spins','moon rotation',('తన చుట్టూ తాను కూడా తిరుగుతాడు.',)),
        ('same rate.*revolves','moon orbit',('మరి ఈ కదలికలకు ఎంత సమయం పడుతుంది?', 'ఈ కదలికలకు పట్టే సమయం వేరా?')),
        ('rotates or spins.*same','moon earth orbit',('రెండింటికీ పట్టే సమయం ఒక్కటే.',)),
        ('same hemisphere faces','moon near side',('అందుకే మనకు చంద్రుడి ఒకే వైపు కనిపిస్తుంది.',)),
    ),
    'Hearing':(
        ('which turns it into a sound','human ear',('శబ్దాన్ని గుర్తించేది ఏది?', 'శబ్దాన్ని గుర్తించేది చెవేనా?')),
        ('sound waves enter','outer ear',('శబ్ద తరంగాలు చెవిలోకి వెళ్తాయి.', 'శబ్ద తరంగాలు మన చెవిలోకి చేరతాయి.')),
        ('eardrum vibrates','eardrum',('ఆ తరంగాలకు చెవిపొర కంపిస్తుంది.',)),
        ('hearing depends.*electrical signals','inner ear',('చెవి లోపల ఈ కంపనాలు విద్యుత్ సంకేతాలుగా మారుతాయి.',)),
        ('auditory nerve.*brain','auditory nerve',('వినికిడి నరం ఆ సంకేతాలను మెదడుకు చేరవేస్తుంది.',)),
        ('which turns it into a sound','brain processing sound signals',('మన మెదడే ఆ సంకేతాలను శబ్దంగా గుర్తిస్తుంది.',)),
    ),
    'Saturn rings':(
        ('chunks of ice and rock','saturn rings',('శని వలయాల్లో ఏముంటాయి?', 'శని గ్రహం వలయాల్లో ఏముంటుంది?')),
        ('ring particles mostly','saturn rings',('ఆ వలయాల్లో ఎన్నో చిన్న ముక్కలుంటాయి.',)),
        ('dust.sized','ice grains',('కొన్ని దుమ్ము రేణువంత చిన్నగా ఉంటాయి.',)),
        ('big as a house','ice chunks',('మరికొన్ని ముక్కలు ఇల్లంత ఉంటాయి.', 'ఇంకొన్ని ముక్కలు ఇల్లంత పెద్దగా ఉంటాయి.')),
        ('chunks of ice and rock.*dust','icy rock dust',('ఆ ముక్కలపై దుమ్ము కూడా ఉంటుంది.',)),
        ('chunks of ice and rock','saturn rings ice rocks',('శని వలయాల్లో మంచు ముక్కలూ రాళ్లూ ఉంటాయి.',)),
    ),
}


def plan(topic,source):
    if topic.name not in PLANS:return None
    rows=[]
    for pattern,visual,options in PLANS[topic.name]:
        ref=next((i for i,s in enumerate(source,1) if re.search(pattern,s,re.I)),None)
        if not ref:raise ValueError('Missing live source for step '+str(len(rows)+1))
        rows.append(dict(ref=ref,visual=visual,options=options))
    if len({s['ref'] for s in rows})<2:raise ValueError('Need distinct source claims')
    return rows
