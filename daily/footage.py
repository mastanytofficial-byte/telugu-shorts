"""Plan the six shots from visible content, then recheck the actual cut."""
import io,json,subprocess,re
from urllib.parse import urlencode,urlparse
from urllib.request import Request,urlopen
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageOps
import numpy as np
from vision import matcher,assign


def download(url,limit):
    parsed=urlparse(url)
    if parsed.scheme!='https' or parsed.hostname not in ('images.pexels.com','videos.pexels.com'):
        raise ValueError('Only Pexels media files are allowed')
    with urlopen(Request(url,headers={'User-Agent':'FactverseTelugu/1.0'}),timeout=22) as r:
        if int(r.headers.get('Content-Length') or 0)>limit:
            raise ValueError('Media over size limit')
        body=r.read(limit+1)
    if not body or len(body)>limit:
        raise ValueError('Empty or oversize media')
    return body


def search(phrase):
    qs=urlencode(dict(query=phrase,per_page=30))
    req=Request('https://api.pexels.com/videos/search?'+qs,
                headers={'User-Agent':'FactverseTelugu/1.0 (https://github.com/mastanytofficial-byte/telugu-shorts)','Authorization':os.environ['PEXELS_API_KEY'].strip()})
    with urlopen(req,timeout=18) as r:
        return json.load(r)['videos']


def select_file(item):
    # A frame-preserving landscape layout leaves room for the Telugu captions.
    files=[f for f in item['video_files'] if f.get('file_type')=='video/mp4' and
           f.get('height') and f.get('width') and 610<=min(f['height'],f['width'])<=1440 and
           urlparse(f['link']).hostname=='videos.pexels.com']
    if files:
        return min(files,key=lambda f:abs(min(f['height'],f['width'])-820))['link']


def tile(item):
    try:
        raw=download(item['image'].split('?')[0]+'?auto=compress&fit=crop&w=360&h=320',2_000_000)
        return ImageOps.fit(Image.open(io.BytesIO(raw)).convert('RGB'),(248,208))
    except (ValueError,KeyError,OSError) as e:
        print('Skipped preview',urlparse(item.get('image','')).hostname,getattr(e,'code',type(e).__name__))
        return None


def assemble(topic,shots,used,omit):
    # Reserve search capacity for the answer before the query limit is reached.
    queries=list(dict.fromkeys([topic.subject,shots[-1]['visual'].lower()]+[s['visual'].lower() for s in shots[:-1]]))
    if shots[-1]['visual']=='human brain':
        queries[2:2]=['brain 3d','brain animation','human brain model','brain anatomy']
    if shots[-1]['visual']=='ice floating in water':
        queries=['floating ice','ice floating in water','iceberg floating','ice cubes water','ice melting','ice water','iceberg']
    if shots[-1]['visual']=='river flowing into ocean':
        queries=[topic.subject,shots[-1]['visual'],'river mouth ocean','river stream rocks',
                 'rain falling on stones','river rocks','rocks in stream']
    if any(s.get('detail')=='calf' for s in shots):
        queries=list(dict.fromkeys(['baby '+topic.subject,topic.subject+' calf',topic.subject+' family']+queries))
    seen=set(used)|set(omit)
    pool=[]
    for query in queries[:7]:
        try:
            results=search(query)
        except (OSError,KeyError,ValueError) as e:
            print('Stock search unavailable',getattr(e,'code',type(e).__name__))
            if getattr(e,'code',None) in (401,403,429):raise RuntimeError('Media service unavailable') from None
            continue
        if results and not pool:print('Video host',urlparse(results[0]['video_files'][0]['link']).hostname,flush=True)
        picked=0
        if query in ('river flowing into ocean','river mouth ocean','human brain','brain animation','human brain model','brain scan'):
            results.sort(key=lambda item:not depicts(shots[-1],item.get('url','')))
        for item in results:
            if not species_ok(topic.subject,item.get('url','')):continue
            if item['id'] in seen or item.get('duration',0)<5:
                continue
            link=select_file(item)
            if not link: continue
            pool.append(dict(id=item['id'],image=item['image'],clip=link,url=item['url'],by=item['user']['name']))
            seen.add(item['id'])
            picked+=1
            if picked>=(16 if query in (topic.subject,shots[-1]['visual'].lower()) or query.startswith('baby ') or 'brain' in query else 8):break
    print("CANDIDATES",len(pool),flush=True)
    # Preserve coverage of each subject when there are many visual queries.
    with ThreadPoolExecutor(5) as workers:
        pairs=list(zip(pool,workers.map(tile,pool)))
    items=[]
    pics=[]
    samples=[]
    for item,pic in pairs:
        if pic is None:continue
        small=np.array(pic.convert('L').resize((16,16)),float)
        if small.std()<9 or any(abs(small-s).mean()<6 for s in samples):continue
        items.append(item)
        pics.append(pic)
        samples.append(small)
    print('Usable candidate frames',topic.name,len(pics),flush=True)
    if len(items)<6:
        raise ValueError('Insufficient distinct footage')
    return items,pics



class ReplaceClip(ValueError):
    def __init__(self,index,message):
        self.index=index
        super().__init__(f'Shot {index+1}. {message}')


def fetch(item,folder):
    path=folder/f"stock-{int(item['id'])}.mp4"
    if path.exists():return path
    try:
        path.write_bytes(download(item['clip'],65_000_000))
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-protocol_whitelist','file,pipe',
            '-select_streams','v:0','-show_streams','-of','json',str(path)]))['streams'][0]
        if min(meta['width'],meta['height'])<610 or float(meta['duration'])<5:
            raise ValueError('Footage is too short or small')
        return path
    except (ValueError,IndexError,KeyError,OSError,subprocess.CalledProcessError) as e:
        print('Skipped media',item['id'],type(e).__name__)
        path.unlink(missing_ok=True)
        return None


def species_ok(subject,url):
    forbidden={
        'blue whale':('humpback','killer-whale','dolphin','orca','whale-shark','sperm-whale'),
        'humpback whale':('killer-whale','dolphin','orca','whale-shark','sperm-whale','blue-whale'),
        'orca':('humpback','dolphin','whale-shark','sperm-whale','blue-whale')}
    slug=urlparse(url).path.lower()
    return not any(term in slug for term in forbidden.get(subject,()))


def calf_clip(url):
    words=set(re.findall(r'[a-z]+',urlparse(url).path.lower()))
    return bool(words & {'baby','babies','calf','calves','newborn','cria','juvenile','young','little','infant'})


def depicts(shot,url):
    # A match for "water" alone cannot establish a river mouth. Check stock
    # descriptions as well as visual similarity for easily confused subjects.
    cue=shot.get('visual','').lower()
    words=set(re.findall(r'[a-z]+',urlparse(url).path.lower()))
    if shot.get('detail')=='calf' and not calf_clip(url):
        return False
    if 'brain' in cue.split():
        return bool(words & {'brain','brains','cerebrum'}) and not words.intersection(
            {'heart','hearts','cardiac','lungs','liver','love','versus','question','balance','gut','gloves','nasal','nose','surgeon','surgery','dissection','skull','puzzle','zombie','preserved','tissue','jar','specimen','blood','cadaver','laboratory','sliced','slice'})
    if cue in ('ice floating in water','ice water','ice cubes water','floating ice','ice melting'):
        if words & {'drink','drinks','bar','cocktail','cocktails','alcohol','coffee','juice','tea','red','whisky','whiskey','wine','lemonade','soda'}:
            return False
        if cue=='ice floating in water':
            return bool(words & {'ice','iceberg','icebergs','glacier','glaciers','icefloes'}) and bool(
                words & {'floating','afloat','drifting','float','water','ocean','lake','sea','river'})
    if cue in ('human eye','eye macro','iris eye','pupil eye','eye anatomy'):
        return bool(words & {'eye','eyes','iris','eyelashes','pupil'}) and not words.intersection(
            {'dog','cat','bird','snake','owl','animal','puppy','horse','makeup','mascara','painting','crying','lash','surgery'})
    if cue=='river flowing into ocean':
        return bool(words & {'estuary','delta'}) or bool(
            words & {'river','stream','rivers'} and words & {'sea','ocean','mouth','coast','beach'})
    if cue in ('water over rocks','rocks in stream','river rocks'):
        return bool(words & {'rock','rocks','rocky','pebble','pebbles','boulders','stones','stone','mossy'}) and not words.intersection(
            {'ocean','sea','coast','shore','waves','beach','seaside'})
    if cue=='bee collecting pollen':
        return bool(words & {'flower','flowers','pollen','nectar','blossom','bloom','lavender','sunflower'})
    if cue in ('bees on honeycomb','honeybees honeycomb'):
        return not words.intersection({'harvesting','collecting','taking','person','inspecting'})
    return True


def render_with_replacements(topic,shots,items,pics,folder,spans,v,render):
    scores=matcher().score(topic,shots,pics)
    for i,shot in enumerate(shots):
        for j,item in enumerate(items):
            if not depicts(shot,item['url']):
                scores[0][i,j]=-1
            elif shot.get('visual')=='human brain' and re.search(
                    r'-(?:model|diagram|animation|animated|3d|digital|rendering|projection|hologram|illustration)-',
                    '-'+urlparse(item['url']).path.lower()+'-'):
                # Preference among already valid candidates, never a boost
                # that could carry an unsuitable clip through either check.
                from vision import valid
                if valid(scores[0][i,j],scores[0][i,j],scores[2][j]):
                    scores[0][i,j]+=.035
    blocked=set()
    renders=0
    if shots and shots[-1].get('visual')=='human brain':
        print('Brain candidates',[item['url'].split('/')[-2] for j,item in enumerate(items)
              if scores[0][5,j]>.21],flush=True)
    for attempt in range(14):
        ids=assign(*scores,blocked=blocked)
        chosen=[items[i] for i in ids]
        print('Selected clips',[x['url'].split('/')[-2] for x in chosen],flush=True)
        with ThreadPoolExecutor(3) as workers:
            paths=list(workers.map(lambda item:fetch(item,folder),chosen))
        if None in paths:
            blocked.update(i for i,path in zip(ids,paths) if path is None)
            continue
        try:
            renders+=1
            return chosen,render(folder,topic,shots,paths,spans,v)
        except ReplaceClip as exc:
            print('Replace clip after decode',exc,flush=True)
            if renders>=6:raise
            blocked.add(ids[exc.index])
    raise ValueError('No complete set of suitable clips')
