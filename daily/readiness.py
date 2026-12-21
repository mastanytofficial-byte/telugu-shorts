"""One-time check of source availability and voice options. No uploads or state access."""
import urllib.request as http
import json, os, base64, wave
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def request(url,headers=None,data=None):
    h={'User-Agent':'FactverseTelugu/1.0 (https://github.com/mastanytofficial-byte/telugu-shorts)'}
    if headers:h.update(headers)
    if data:h['Content-Type']='application/json'
    with http.urlopen(http.Request(url,headers=h,data=json.dumps(data).encode() if data else None),timeout=15) as r:
        return r.read(3000000)
def test(url):
    try:
        r=request(url)
        print('reference',url,len(r),flush=True)
    except Exception as e: print('reference',url,type(e).__name__,getattr(e,'code',0))
def service(n,path,headers):
    try:
        r=json.loads(request(path,headers))
        if n=='images':
            print('assets',[(s['id'],s['url'].split('/')[-2]) for s in r['videos'][:3]])
        else:
            models=[(s.get('id') or s.get('name')) for s in (r.get('data') or r['models'])]
            print(n,[x for x in models if any(s in x for s in ('gpt-oss','llama','qwen','whisper','flash'))][:24])
    except Exception as e: print(n,type(e).__name__,getattr(e,'code',0))
urls=['https://en.wikipedia.org/wiki/Honey_bee','https://en.wikipedia.org/api/rest_v1/page/summary/Honey_bee','https://oceanservice.noaa.gov/facts/coral.html','https://science.nasa.gov/solar-system/moon/facts/','https://www.loc.gov/everyday-mysteries/food-and-nutrition/item/why-does-popcorn-pop/','https://kids.nationalgeographic.com/animals/mammals/facts/giraffe','https://www.nps.gov/articles/bats-in-bridges.htm','https://www.usgs.gov/special-topics/water-science-school/science/why-ocean-salty']
with ThreadPoolExecutor(3) as pool:list(pool.map(test,urls))
service('speech & editorial','https://api.groq.com/openai/v1/models',{'Authorization':'Bearer '+os.getenv('GROQ_API_KEY','').strip()})
service('images','https://api.pexels.com/videos/search?query=honeybee&per_page=4',{'Authorization':os.getenv('PEXELS_API_KEY','').strip()})
if os.getenv('GEMINI_API_KEY'):service('vision','https://generativelanguage.googleapis.com/v1beta/models',{'x-goog-api-key':os.getenv('GEMINI_API_KEY','').strip()})
s='తేనెటీగలు డాన్స్ చేస్తాయా? ఇక్కడే అసలు మలుపు! అవి పూల దారి చెబుతున్నాయి.'
Path('takes').mkdir(exist_ok=True)
for name in ['gemini-2.5-flash-tts','te-IN-Chirp3-HD-Achernar','te-IN-Chirp3-HD-Algieba','te-IN-Chirp3-HD-Sadachbia']:
    v={'languageCode':'te-IN','name':name}
    body=dict(voice=v,input={'text':s},audioConfig={'audioEncoding':'LINEAR16','sampleRateHertz':24000,'speakingRate':1.05})
    if name.startswith('gemini'):
        v.update(name='Puck',modelName=name)
        body['input']['prompt']='Speak colloquial Telugu to a friend, intrigued, quick and warm.'
        del body['audioConfig']['speakingRate']
    try:
        data=json.loads(request('https://texttospeech.googleapis.com/v1/text:synthesize',
            {'x-goog-api-key':os.getenv('GOOGLE_TTS_API_KEY','').strip()},body))
        out=Path('takes')/(name+'.wav')
        out.write_bytes(base64.b64decode(data['audioContent']))
        print(name,out.stat().st_size)
    except Exception as e: print('voice',name,type(e).__name__,getattr(e,'code',0))
