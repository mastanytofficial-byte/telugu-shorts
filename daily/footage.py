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
    queries=list(dict.fromkeys([topic.subject]+[s['visual'].lower() for s in shots]))
    seen=set(used)|set(omit)
    pool=[]
    for query in queries[:6]:
        try:
            results=search(query)
        except (OSError,KeyError,ValueError) as e:
            print('Stock search unavailable',getattr(e,'code',type(e).__name__))
            if getattr(e,'code',None) in (401,403,429):raise RuntimeError('Media service unavailable') from None
            continue
        if results and not pool:print('Video host',urlparse(results[0]['video_files'][0]['link']).hostname,flush=True)
        picked=0
        for item in results:
            if item['id'] in seen or item.get('duration',0)<5:
                continue
            link=select_file(item)
            if not link: continue
            pool.append(dict(id=item['id'],image=item['image'],clip=link,url=item['url'],by=item['user']['name']))
            seen.add(item['id'])
            picked+=1
            if picked>=(11 if query==topic.subject else 5):break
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


def plan(topic,shots,items,pics):
    scores=matcher().score(topic,shots,pics)
    ids=assign(*scores)
    chosen=[items[i] for i in ids]
    print('Selected clips',[x['url'].split('/')[-2] for x in chosen],flush=True)
    return chosen


def fetch_clips(chosen,folder):
    def save(pair):
        i,item=pair
        path=folder/f'clip{i}.mp4'
        path.write_bytes(download(item['clip'],65_000_000))
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-protocol_whitelist','file,pipe',
            '-select_streams','v:0','-show_streams','-of','json',str(path)]))['streams'][0]
        if min(meta['width'],meta['height'])<610 or float(meta['duration'])<4.7:
            raise ValueError('Footage is too short or small')
        return path
    with ThreadPoolExecutor(3) as workers:
        return list(workers.map(save,enumerate(chosen)))
