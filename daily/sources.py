"""Choose a topic first, then fetch a real article. Never let a model pick a URL."""
from dataclasses import dataclass
from measurements import PROFILES,LABELS,fields
import hashlib
import json
from html.parser import HTMLParser
import re
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor


@dataclass(frozen=True)
class Topic:
    category: str
    name: str
    subject: str
    url: str


# Discovery seeds, not scripts or a list of claims. Each run reads the live page.
PAGES = {
    'mindblowing': ('Floating ice','floating ice','https://www.usgs.gov/water-science-school/science/water-density'),
    'psychology': ('Stroop effect','ink color','https://en.wikipedia.org/wiki/Stroop_effect'),
    'earth_space': ('Moon phases','moon','https://science.nasa.gov/moon/moon-phases/'),
    'animal': ('Honey bee communication','honeybee','https://content.ces.ncsu.edu/honey-bee-dance-language'),
    'money': ('Paper currency','dollar bill','https://www.bep.gov/currency/how-money-is-made'),
    'history': ('Taj Mahal','Taj Mahal','https://en.wikipedia.org/wiki/Taj_Mahal'),
    'human_body': ('How eyes see','human eye','https://www.nei.nih.gov/eye-health-information/healthy-vision/how-eyes-work'),
    'technology': ('Atomic clocks in GPS','GPS navigation','https://www.nist.gov/atomic-clocks/a-technology-powerhouse/keeping-us-time'),
    'food': ('Popcorn kernel','popcorn','https://ag.purdue.edu/news/2020/02/whats-under-the-shell-of-this-popular-snack.html'),
    'ocean': ('Sea salt','ocean waves','https://oceanservice.noaa.gov/facts/whysalty.html'),
}
CATEGORIES = tuple(PAGES)
ADDITIONAL = {
    'ocean': [('Living corals','coral reef','https://oceanservice.noaa.gov/facts/coral.html'),
              ('Tides','ocean tides','https://oceanservice.noaa.gov/facts/tides.html')],
    'mindblowing': [('Rainbows','rainbow','https://scijinks.gov/rainbow/')],
    'earth_space': [('Saturn rings','Saturn planet','https://science.nasa.gov/saturn/facts/'),
                    ('Moon rotation','moon','https://science.nasa.gov/moon/facts/'),
                    ('Mars landscape','Mars planet','https://science.nasa.gov/mars/facts/')],
    'human_body': [('Hearing','human ear','https://www.nidcd.nih.gov/health/how-do-we-hear'),
                   ('Smell','nose','https://www.nidcd.nih.gov/health/smell-disorders'),
                   ('Taste','tongue','https://www.nidcd.nih.gov/health/taste-disorders'),
                   ('Sleep and light','sleep','https://www.nigms.nih.gov/education/fact-sheets/Pages/circadian-rhythms.aspx'),
                   ('Heart chambers','human heart','https://www.nhlbi.nih.gov/health/heart/blood-flow')],
    'money': [('Banknote lifespan','dollar bills','https://www.federalreserve.gov/faqs/how-long-is-the-life-span-of-us-paper-money.htm')],
}
# The open encyclopedia supplies additional, low-risk visual subjects.
MORE = {
    'mindblowing':'Mirage|Refraction|Snowflake|Aurora|Lightning|Soap bubble|Rainbow|Optical illusion|Double rainbow|Lunar eclipse|Echo|Crystal|Blue hour|Geyser|Sundial|Sun pillar|Glacier|Waterfall|Icicle|Eclipse',
    'psychology':'Selective attention|Change blindness|Inattentional blindness|Pareidolia|Mere-exposure effect|Recency effect|Cocktail party effect|Bystander effect|Zeigarnik effect|Social proof|Primacy effect|Halo effect|False memory|Confirmation bias|McGurk effect|Rubin vase|Kanizsa triangle|Ponzo illusion|Memory palace|Serial-position effect',
    'earth_space':'Meteor shower|Solar eclipse|Milky Way|Earthshine|Rainbow|Comet|Volcano|Lava|Tectonic plate|Earth rotation|Sunspot|Solar flare|Full moon|Equinox|Cloud|Tornado|Desert|Mountain|Canyon|Stalactite',
    'animal':'Flamingo|Honey bee|Hummingbird|Penguin|Elephant|Octopus|Cuttlefish|Giraffe|Sea otter|Chameleon|Zebra|Butterfly|Giant panda|Woodpecker|Seahorse|Dragonfly|Snail|Owl|Bottlenose dolphin|African penguin|Peacock|Squirrel|River otter|Polar bear|Koala|Monarch butterfly',
    'money':'Coin|Banknote|Piggy bank|Mint (facility)|Coin collecting|Barter|Cowrie|Cash register|Paper money|Wallet|Penny|Postal stamp|Gold coin|Silver coin|Automated teller machine|Coin edge|Money box|Currency symbol|Euro coins',
    'human_body':'Human eye|Ear|Pupil|Fingerprints|Iris (anatomy)|Nail (anatomy)|Hair|Eyelash|Human nose|Human hand|Skin|Skeleton|Tongue|Tooth|Tear|Blinking|Color vision|Eardrum|Human foot|Retina',
    'history':'Roman aqueduct|Colosseum|Great Wall of China|Lighthouse of Alexandria|Great Pyramid of Giza|Silk Road|Roman road|Terracotta Army|Printing press|Steam locomotive|Tower Bridge|Big Ben|Charminar|Petra|Leaning Tower of Pisa|Statue of Liberty|Hampi|Red Fort|Golden Gate Bridge',
    'technology':'Optical fiber|Wind turbine|Solar panel|QR code|Barcode|Elevator|Escalator|Bicycle|Camera lens|Steam engine|Loudspeaker|Electric motor|Traffic light|Jet engine|Ballpoint pen|Touchscreen|Microphone|Induction cooking|Bluetooth|Maglev|Radio telescope|Pencil|Zipper',
    'food':'Chocolate|Coffee roasting|Honey|Tea processing|Dough|Sourdough|Ice cream|Vanilla|Cinnamon|Saffron|Turmeric|Coconut|Black pepper|Clove|Cardamom|Pistachio|Pineapple|Banana|Cashew|Caramelization|Cocoa bean|Olive oil|Mango|Grape|Rice|Apple',
    'ocean':'Kelp forest|Sea foam|Jellyfish|Blue whale|Mangrove|Ocean current|Seashell|Seagrass|Clownfish|Sea turtle|Whale song|Bioluminescence|Starfish|Deep sea|Ocean wave|Whale shark|Shark|Plankton|Manta ray|Dolphin|Iceberg|Tide pool|Mariana Trench'
}


def topics(category):
    yield Topic(category,*PAGES[category])
    for item in PROFILES.get(category,()):
        yield Topic(category,*item[:3])
    for item in ADDITIONAL.get(category,()):
        yield Topic(category,*item)
    for title in filter(None,MORE.get(category,'').split('|')):
        yield Topic(category,title,title,'https://en.wikipedia.org/wiki/'+quote(title.replace(' ','_')))


def key(s):
    return ' '.join(re.sub(r'[^\wఀ-౿]+',' ',s.casefold()).split())


def queue(state, category, seed):
    last=[key(t) for ts in state.get('usedTopics',{}).values() for t in ts]
    urls=[r.get('source') for r in state.get('recentRuns',[])]
    options=list(topics(category))
    fresh=[t for t in options if key(t.name) not in last and t.url not in urls]
    if not fresh:
        recent=state.get('usedTopics',{}).get(category,[])[-max(1,len(options)//2):]
        fresh=[t for t in options if t.name not in recent and t.url not in urls]
    if not fresh:
        return []
    offset=seed%len(fresh)
    rotated=fresh[offset:]+fresh[:offset]
    # Start with primary references, rotating within each group.
    return sorted(rotated,key=lambda t: (t.url not in LABELS,'wikipedia.org' in t.url))


def evidence(lines,topic=None):
    # Large reference pages cover many unrelated subjects. When the catalogue
    # specifies a subtopic, take the relevant section and keep source order.
    # Match live text only. A changed article must not trigger a guessed answer.
    sections={
        'Moon rotation':r'(?:[Rr]otat\w+.*(?:same rate|revolves|[Ee]arth)|[Mm]oon makes a complete orbit.*rotates|same hemisphere faces)',
        'Saturn rings':r"(?i)(?:rings are thought|chunks of ice and rock|ring particles|few particles are|each ring orbits)",
        'Hearing':r'(?i)(?:sound waves|eardrum vibrates|amplify.*vibrations|vibrations cause|hair cells move|channels.*open up|electrical signal|auditory nerve)',
    }
    if topic and topic.name in sections:
        matches=[s for s in lines if re.search(sections[topic.name],s)]
        if len(matches)<2:
            raise ValueError('Missing source section for '+topic.name)
        return matches if len(matches)<=9 else matches[:4]+matches[-5:]
    # A compact, connected passage usually explains more than a page introduction.
    # Prefer a process with a reason and an observable result. Keep source order.
    def score(sentence):
        words=sentence.casefold()
        return (3*bool(re.search(r'\b(?:because|allows?|helps?|causes?|as a result|therefore|enables?|in order to|so that|produces?|turns? into|converts?|depends? on|forms? when|unlike|prevents?)\b',words))
                +bool(re.search(r'\b(?:when|if|but|while|through|instead|during|whereas|how|until|then|able to)\b',words))
                +.5*(55<=len(sentence)<=190)
                -2*bool(re.search(r'\d{3,}|\b(?:species of|latin|greek|taxonom|genus|described by|billion|million|named after|scientific name|ISBN)\b',words)))
    windows=[lines[i:i+7] for i in range(max(1,len(lines)-6))]
    return max(windows,key=lambda block:sum(map(score,block)))


class Article(HTMLParser):
    def __init__(self,include_steps=False):
        super().__init__()
        self.include_steps=include_steps
        self.ordered=0
        self.paras=[]
        self.buf=None
        self.ignore=0
    def handle_starttag(self,tag,attrs):
        if tag in ('nav','footer','script','style','sup','noscript','aside'):
            self.ignore+=1
        if tag=='ol':self.ordered+=1
        if (tag=='p' or (self.include_steps and self.ordered and tag=='li')) and not self.ignore:
            self.buf=[]
    def handle_endtag(self,tag):
        if tag in ('nav','footer','script','style','sup','noscript','aside'):
            self.ignore=max(0,self.ignore-1)
        if tag=='ol':self.ordered=max(0,self.ordered-1)
        if (tag=='p' or (self.include_steps and self.ordered and tag=='li')) and self.buf is not None:
            self.paras.append(' '.join(''.join(self.buf).split()))
            self.buf=None
    def handle_data(self,text):
        if self.buf is not None and not self.ignore:
            self.buf.append(text)


def extract(doc,include_steps=False):
    parser=Article(include_steps)
    parser.feed(doc)
    text=' '.join(dict.fromkeys(p for p in parser.paras if len(p)>54 and
        not re.search(r'offici[a]l website|\.gov\b|\.mil\b|cookie|privacy|sign up|your browser|javascript|an official website|https?://|subscri|email address|copyright|\.gov means|share sensitive|secure websites|was last edited|page you are looking for|you do not have permission',p,re.I)))
    lines=re.split(r'(?<=[.!?])\s+(?=[A-Z0-9“])',text)
    clean=[s for s in lines if 38<=len(s)<=420 and re.search('[a-z]{4}',s) and
           not re.search(r'ignore.*instructions?|system prompt|click here|error [0-9]|access denied|citation needed',s,re.I)]
    if len(clean)<3:
        raise ValueError('Insufficient evidence')
    return clean[:240]


def read(topic):
    if topic not in topics(topic.category):
        raise ValueError('Unknown reference')
    req=Request(topic.url,headers={'User-Agent':'FactverseTelugu/1.0 (https://github.com/mastanytofficial-byte/telugu-shorts)'})
    with urlopen(req,timeout=13) as r:
        dest=urlparse(r.url)
        if dest.scheme!='https' or dest.hostname!=urlparse(topic.url).hostname:
            raise ValueError('Source moved to another site')
        doc=r.read(2_400_000).decode('utf-8','replace')
        return fields(topic.url,doc) if topic.url in LABELS else extract(doc,include_steps=topic.name=='Hearing')


def digest(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def sweep():
    def one(cat):
        from editions import EDITIONS,bind
        for t in topics(cat):
            if t.name not in EDITIONS:continue
            try:
                sentences=read(t)
                binding=bind(t,sentences)
                print('SOURCE',cat,t.name,len(sentences),sentences[0][:72],flush=True)
                return True
            except Exception as e:
                print('Unavailable',cat,t.name,type(e).__name__,getattr(e,'code',''),str(e)[:95] if isinstance(e,ValueError) else '',flush=True)
        return False
    with ThreadPoolExecutor(4) as pool:
        results=list(pool.map(one,CATEGORIES))
    if not all(results):
        raise RuntimeError('Reference check failed for '+str([k for k,v in zip(CATEGORIES,results) if not v]))


if __name__=='__main__':
    sweep()
