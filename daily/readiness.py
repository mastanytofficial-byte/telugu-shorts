"""Preflight the daily generator without access to channel credentials."""
from sources import *
from editor import compose
from pathlib import Path
from providers import ask,VISION
from speech import voice,write
import io
from PIL import Image, ImageDraw

Path('takes').mkdir(exist_ok=True)
pic=Image.new('RGB',(232,160),'black')
ImageDraw.Draw(pic).ellipse((54,24,177,147),fill='yellow')
data=io.BytesIO()
pic.save(data,format='JPEG')
print(ask('Return JSON with keys color and shape for the foreground object.',VISION,[('image/jpeg',data.getvalue())],limit=210))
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
