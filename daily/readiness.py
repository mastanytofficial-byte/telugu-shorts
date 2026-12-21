"""Preflight the daily generator without access to channel credentials."""
from sources import *
from editor import compose
from pathlib import Path
from providers import ask,VISION
from speech import voice,write
import io
from PIL import Image, ImageDraw

Path('takes').mkdir(exist_ok=True)
from urllib.request import urlopen
import hashlib
try:
    meta=json.load(urlopen("https://huggingface.co/api/models/Xenova/clip-vit-base-patch32",timeout=12))
    print("CLIP",meta["sha"],[x["rfilename"] for x in meta["siblings"] if "quantized" in x["rfilename"]])
    for name in ['onnx/vision_model_quantized.onnx','onnx/text_model_quantized.onnx','tokenizer.json']:
        with urlopen("https://huggingface.co/Xenova/clip-vit-base-patch32/resolve/"+meta["sha"]+"/"+name, timeout=40) as f:
            blob=f.read()
            print("SHA",name,hashlib.sha256(blob).hexdigest(),len(blob))
except Exception as e:print('Check CLIP',type(e).__name__,getattr(e,'code',None))
try:sweep()
except Exception as e:print('Sources',e)
for cat in ['ocean','food','animal']:
    for t in list(topics(cat))[:3]:
        try:
            lines=read(t)
            print('Reading',cat,t.name,flush=True)
            info=compose(t,lines[:15],{})
            print('STORY',t.name,[s['line'] for s in info['shots']],flush=True)
            root=Path('takes')
            (root/(cat+'.json')).write_text(json.dumps(dict(info,category=cat,topic=t.name,source=t.url),ensure_ascii=False))
            for i,s in enumerate(info['shots']):
                tr=voice(s['line'],artist={'food':'Achernar','animal':'Algieba','ocean':'Sadachbia'}[cat],
                         pace=[1.10,1.075,1.025,1.075,1.075,1.035][i])
                write(root/f'{cat}-{i}.wav',tr)
                print('Duration',s['line'],len(tr)/24000,flush=True)
            break
        except Exception as e:
            print('Try next',t.name,type(e).__name__,str(e)[:95] if isinstance(e,(RuntimeError,ValueError)) else '',flush=True)
            if isinstance(e,RuntimeError): break
