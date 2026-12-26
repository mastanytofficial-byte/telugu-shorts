"""Generate comparisons from fresh structured records. No model supplies a number."""
from html.parser import HTMLParser
from math import isclose
from urllib.parse import urlparse
import re

ZOO='https://animals.sandiegozoo.org/animals/'
NOAA='https://www.fisheries.noaa.gov/species/'
# Store labels and addresses, never the measurements themselves.
PROFILES={
    'animal':[
        ('Elephant calf','elephant',ZOO+'elephant','ఏనుగు'),
        ('Giraffe calf','giraffe',ZOO+'giraffe','జిరాఫీ'),
        ('Zebra foal','zebra',ZOO+'zebra','జీబ్రా'),
        ('White rhino calf','white rhinoceros',ZOO+'white-rhinoceros','తెల్ల ఖడ్గమృగం')],
    'ocean':[
        ('Humpback length','humpback whale',NOAA+'humpback-whale','హంప్‌బ్యాక్ తిమింగలం'),
        ('Blue whale length','blue whale',NOAA+'blue-whale','నీలి తిమింగలం'),
        ('Orca length','orca',NOAA+'killer-whale','ఆర్కా')]
}
LABELS={url:label for group in PROFILES.values() for _,_,url,label in group}
UNITS='సున్నా ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది పది పదకొండు పన్నెండు పదమూడు పద్నాలుగు పదిహేను పదహారు పదిహేడు పద్దెనిమిది పంతొమ్మిది'.split()
TENS=['','','ఇరవై','ముప్పై','నలభై','యాభై','అరవై','డెబ్బై','ఎనభై','తొంభై']


def number(n):
    if type(n)!=int or not 1<=n<=199:raise ValueError('Unsupported measurement')
    if n<20:return UNITS[n]
    if n>=100:return 'వంద' if n==100 else 'నూట '+number(n-100)
    return TENS[n//10]+(' '+number(n%10) if n%10 else '')


class Fields(HTMLParser):
    def __init__(self):
        super().__init__()
        self.data=[]
        self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','nav','footer'):self.skip+=1
    def handle_endtag(self,tag):
        if tag in ('script','style','nav','footer'):self.skip=max(0,self.skip-1)
    def handle_data(self,s):
        if not self.skip:self.data.append(s)


def fields(url,html):
    if url not in LABELS:raise ValueError('Unknown source')
    parser=Fields()
    parser.feed(html)
    body=' '.join(' '.join(parser.data).replace('–','-').split())
    if url.startswith(ZOO):
        patterns=(r'Gestation\s*:\s*\d+(?: to \d+)? months\b',
                  r'Weight at birth\s*:\s*\d+ to \d+ pounds\s*\(\d+ to \d+ kilograms\)')
    else:
        patterns=(r'Length\s*:?\s*Up to (?:about )?\d+ feet\b',
                  r'Weight\s*:?\s*Up to (?:about )?[\d,]+ (?:tons|pounds)\b')
    result=[]
    for pattern in patterns:
        matches=set(re.findall(pattern,body,flags=re.I))
        if len(matches)!=1:raise ValueError('Missing or ambiguous unit in structured record')
        result.append(next(iter(matches)))
    return result


def build(topic,records):
    label=LABELS[topic.url]
    if len(records)!=2:raise ValueError('Both measured fields are required')
    # Validate the format a second time before constructing the narration.
    if fields(topic.url,' '.join(records))!=records:raise ValueError('Measurement fields changed')
    get=lambda s:list(map(int,re.findall(r'\d+',s.replace(',',''))))
    if topic.category=='animal':
        months=get(records[0])
        lo,hi,kg1,kg2=get(records[1])
        if (not 2<=months[0]<=months[-1]<=30 or not 0<kg1<kg2 or not 0<lo<hi or
            any(not isclose(lb*.45359237,kg,abs_tol=1.) for lb,kg in [(lo,kg1),(hi,kg2)])):
            raise ValueError('Inconsistent pregnancy or newborn mass')
        age=' నుంచి '.join(number(m) for m in months)
        lines=[(f'{label} పిల్ల బరువెంత?',2,'baby'),
               ('పుట్టిన రోజున దాని బరువు ఊహించండి.',2,'mother calf'),
               ('తల్లి కడుపులో ఎంతకాలం పెరుగుతుందో తెలుసా?',1,'adult'),
               (age+' నెలలు పెరుగుతుంది.',1,'herd'),
               ('పుట్టినప్పుడు బరువు పిల్లను బట్టి మారుతుంది.',2,'young with mother'),
               ('పుట్టగానే '+number(kg1)+' నుంచి '+number(kg2)+' కిలోల బరువుంటుంది.',2,'calf walking')]
        inserts={3:('–'.join(map(str,months)),'నెలలు'),5:(f'{kg1}–{kg2}','కిలోలు')}
    else:
        feet,=get(records[0])
        mass,=get(records[1])
        if not 15<=feet<=120 or not 1<=mass<=500000:raise ValueError('Unexpected marine measurement')
        metres=round(feet*.3048)
        # Use an explicit hypothetical 10 m bus for comparison.
        length=round(metres/10)
        if not 1<=length<=4 or abs(metres-length*10)>4:raise ValueError('Poor size comparison')
        scale='ఓ బస్సు' if length==1 else number(length)+' బస్సుల'
        opening={1:'బస్సంత పొడవుంటుందా?',2:'రెండు బస్సుల పొడవా?',3:'మూడు బస్సుల పొడవా?',4:'నాలుగు బస్సుల పొడవా?'}[length]
        lines=[(opening,1,'swimming'),
               (f'ఇది {label}.',2,'surfacing'),
               ('పది మీటర్ల బస్సుని ఊహించుకోండి.',1,'ocean'),
               ('ఇది ఎంత పొడవు పెరగగలదో తెలుసా?',1,'underwater'),
               ('దాదాపు '+number(metres)+' మీటర్ల వరకు పెరుగుతుంది.',1,'diving'),
               (('అంటే దాదాపు '+scale+' పొడవు ఉంటుంది.'),1,'tail')]
        inserts={2:('10 m','ఊహించిన బస్సు'),4:('≈ '+str(metres)+' m','గరిష్ఠ పొడవు'),
                 5:(f'{metres} ÷ 10 ≈ {length}','బస్సుల పొడవు')}
    shots=[dict(line=line,visual=topic.subject+' '+detail,ref=ref) for line,ref,detail in lines]
    if topic.category=='animal':
        for i in (0,5):
            shots[i]['detail']='calf'
    else:
        shots[2]['bus_scale']=[1,10]
        shots[5]['bus_scale']=[length,metres]
    return shots,inserts


def compose(topic,records):
    from sources import digest
    shots,inserts=build(topic,records)
    for i,(value,label) in inserts.items():
        shots[i]['insert']=[value,label]
    return dict(shots=shots,writer='live-fields-te',reviewer='range-and-unit-check',
                records=records,references=[dict(index=i,digest=digest(topic.url+' '+s)) for i,s in enumerate(records,1)])


def verify(topic,records,info,state):
    from editor import linekey,spoken
    from closing import check
    if info!=compose(topic,records):
        raise ValueError('Spoken values, graphics or references changed')
    shots=info['shots']
    check(shots)
    history=[r.get('script','') for r in state.get('recentRuns',[])]+state.get('usedTitles',[])
    if any(linekey(shots[0]['line']) in linekey(s) for s in history):
        raise ValueError('Repeated hook')
    if any(r['digest'] in state.get('sourceDigests',[]) for r in info['references']):
        raise ValueError('Repeated evidence')
    for shot in shots:
        if spoken(shot['line'],measured=True)!=shot['line']:raise ValueError('Unclean measurement')
    return shots
