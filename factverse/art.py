"""Shot-specific motion graphics. Text, prices and labels stay editable."""
from functools import lru_cache
from math import cos, sin, pi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features
import numpy as np

W, H = 720, 1280
INK = '#102a41'
PAPER = '#fffdf1'
LIME = '#d9ff71'
CORAL = '#ffe0bc'
TEAL = '#006959'
BASE = Path('/usr/share/fonts/truetype')
if not features.check('raqm'):
    raise RuntimeError('Telugu subtitles require complex text layout')


@lru_cache(maxsize=128)
def font(size, latin=False):
    return ImageFont.truetype(str(BASE / ('dejavu/DejaVuSans-Bold.ttf' if latin
                                        else 'noto/NotoSansTelugu-Bold.ttf')), size)


def label(d, xy, s, size, color=INK, width=605, latin=False):
    while size >= 18:
        f = font(size, latin)
        left, top, right, bottom = d.textbbox((0,0),s,font=f)
        if right-left <= width:
            break
        size -= 1
    else:
        raise ValueError('Text too wide: ' + s)
    x = round(xy[0]-(left+right)/2)
    y = round(xy[1]-(top+bottom)/2)
    if x+left < 0 or x+right > W or y+top < 0 or y+bottom > H:
        raise ValueError('Text outside canvas: '+s)
    d.text((x,y),s,font=f,fill=color)
    return (x+left,y+top,x+right,y+bottom)


def box(d, x,y,w,h,r,color):
    bounds = (round(x-w/2),round(y-h/2),round(x+w/2),round(y+h/2))
    # Older Pillow rejects a rounded rectangle whose straight edges invert.
    radius = min(int(r),(min(bounds[2]-bounds[0],bounds[3]-bounds[1])-3)//2)
    if radius <= 0:
        d.rectangle(bounds,fill=color)
    else:
        d.rounded_rectangle(bounds,radius,fill=color)


def circle(d,x,y,r,col):
    d.ellipse((x-r,y-r,x+r,y+r),fill=col)


def spark(d, x,y,r,col):
    d.polygon([(x+cos(i*pi/4)*(r if i%2==0 else r*.24),
                y+sin(i*pi/4)*(r if i%2==0 else r*.24)) for i in range(8)],fill=col)


def ease(t):
    u = min(max(t,0),1)
    return 1-(1-u)**3


@lru_cache(maxsize=2)
def background(space):
    y,x = np.mgrid[0:H,0:W]
    rng = np.random.default_rng(42)
    glow = np.exp(-((x-340)/535)**2-((y-480)/526)**2)[...,None]
    low, high = (([7,13,32],[44,46,89]) if space else ([173,218,202],[255,250,221]))
    a = low + glow * np.subtract(high,low) + rng.normal(0,1.8,(H,W,1))
    im = Image.fromarray(np.clip(a,0,255).astype('uint8'))
    d = ImageDraw.Draw(im)
    if space:
        for i in range(350):
            circle(d,int(rng.integers(W)),int(rng.integers(H)),rng.choice([.4,.7,1.2]),rng.choice(['#808db1','#fffcee','#4d568b']))
    else:
        for i in (298,325,352):
            d.ellipse((348-i,508-i,348+i,508+i),outline='#ffffff',width=2)
    return im


@lru_cache(maxsize=1)
def shirt():
    im = Image.new('RGBA',(520,510))
    d = ImageDraw.Draw(im)
    # Midnight cotton, stitched hem and a three-colour sunset print.
    d.polygon([(180,26),(216,34),(300,34),(340,26),(438,69),(510,211),(411,261),
               (398,216),(406,474),(363,482),(261,490),(130,481),(112,474),(121,211),
               (108,261),(10,211),(81,70)],fill='#174099')
    d.polygon([(180,26),(218,32),(299,32),(340,26),(429,65),(389,159),(388,454),
               (236,472),(131,464),(135,157),(92,65)], fill='#2354b9')
    d.polygon([(81,70),(108,132),(121,211),(108,261),(16,214)],fill='#2f62cc')
    d.polygon([(149,127),(181,242),(165,225),(133,421)],fill='#153884')
    d.polygon([(390,144),(366,223),(377,219),(392,403)],fill='#153884')
    d.polygon([(182,40),(100,75),(125,127),(126,85)],fill='#4376df')
    d.polygon([(347,367),(366,469),(388,462)],fill='#194196')
    d.line([(125,462),(220,472),(305,472),(392,461)],'#5f89de',2)
    d.line([(18,200),(106,245)],'#85a0df',3)
    d.line([(414,245),(501,200)],'#85a0df',3)
    d.pieslice((180,-39,340,108),0,180,fill='#102e6b')
    d.pieslice((194,-27,326,89),0,180,fill='#0c2353')
    d.arc((186,-34,334,99),0,180,fill='#6b97eb',width=2)
    d.rectangle((239,35,281,52),fill=PAPER)
    circle(d,260,236,72,'#ffae59')
    for i in range(5):
        d.rectangle((180,238+i*12,340,240+i*12),fill='#2354b9')
    d.polygon([(150,304),(218,240),(244,269),(289,212),(374,304)],fill='#9ff9d7')
    d.polygon([(218,240),(252,290),(198,279)],fill='#1c397d')
    d.polygon([(289,212),(309,260),(290,252),(314,287),(236,286)],fill='#f8ffea')
    d.polygon([(150,304),(259,282),(319,254),(375,304),(249,328)],fill='#152e72')
    for i in range(3):
        d.line((194+18*i,308+10*i,327-18*i,308+10*i),fill='#65e2d2',width=4)
    spark(d,339,165,17,PAPER)
    spark(d,173,208,9,PAPER)
    return im


@lru_cache(maxsize=24)
def scaled(kind, size):
    original = shirt() if kind=='shirt' else sphere(kind)
    im = original.resize((size, int(size*original.height/original.width)),Image.Resampling.LANCZOS)
    shadow = Image.new('RGBA',im.size,'#0a172b')
    shadow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda a:a*.23))
    return im,shadow


def place(im,kind,x,y,w):
    img,shadow = scaled(kind,w)
    left,top = round(x-img.width/2),round(y-img.height/2)
    if kind=='shirt':
        im.paste(shadow,(left+5,top+13),shadow)
    im.paste(img,(left,top),img)


def badge(d, x, y, amount, small=False, color=INK):
    w,h = (245,91) if small else (401,140)
    box(d,x,y+6,w,h,28,'#81ac9f')
    box(d,x,y,w,h,28,color)
    label(d,(x,y),amount,63 if small else 100,PAPER,w-26,True)


def shop(im,d,shot,p,clock):
    drift = 7*sin(clock*2.3)
    accent='#ed573c'
    for x,y,r in [(82,356,16),(624,646,12),(613,302,17),(89,652,9)]:
        spark(d,x,y,r*(1+.25*sin(clock*4+x)),TEAL)
    if shot in ('choice','same'):
        label(d,(347,218),'ఏది తీసుకుంటారు?' if shot=='choice' else 'రెండింటికీ ఒకటే ధర!',52)
        for x in [196,492]:
            place(im,'shirt',x,487+drift,274)
            badge(d,x,730,'₹999',True,TEAL if x==492 and shot=='choice' else INK)
        if shot=='choice':
            label(d,(492,302),'₹2,000',39,INK,205,True)
            d.line((399,317,578,283),fill=accent,width=7)
            label(d,(196,302),'ధర',36,INK,120)
        else:
            circle(d,344,729,24,PAPER)
            label(d,(344,730),'=',37,TEAL,40,True)
        return
    if shot in ('anchor','compare','name'):
        label(d,(345,220),{'anchor':'మొదట చూసిన ధర','compare':'పోల్చి చూస్తే…','name':'యాంకరింగ్'}[shot],60)
        place(im,'shirt',345,436+drift,302)
        box(d,345,665,450,108,24,TEAL if shot=='anchor' else PAPER)
        label(d,(345,665),'₹2,000',69,PAPER if shot=='anchor' else INK,390,True)
        box(d,345,805,450,122,26,INK)
        label(d,(345,805),'₹999',83,LIME,370,True)
        if shot!='anchor':
            d.line((217,685,217+261*ease(p*3),685-38*ease(p*3)),fill=accent,width=9)
        return
    if shot not in ('shirt','old','offer','ask'):
        raise ValueError('Unsupported shot: '+shot)
    heading, amount = {'shirt':('కొంటారా?', '₹999'), 'old':('పాత ధర','₹2,000'),
                       'offer':('ఆఫర్ ధర','₹999'), 'ask':('మీ ధర ఎంత?','₹ ?')}[shot]
    label(d,(346,220),heading,64)
    place(im,'shirt',344,493+drift,402+2*round(18*ease(p*4)))
    if shot=='offer':
        box(d,472,612,226,84,19,'#ffda71')
        label(d,(472,612),'₹2,000',47,INK,209,True)
        d.line((378,626,378+185*ease(p*5),626-32*ease(p*5)),fill='#c52625',width=8)
    badge(d,344,794+15*(1-ease(p*7)),amount,False,TEAL if shot=='offer' else INK)

@lru_cache(maxsize=2)
def sphere(kind):
    """Cloud bands in spherical coordinates with directional lighting."""
    y,x = np.mgrid[-1:1:560j, -1:1:560j]
    r2 = x*x+y*y
    z = np.sqrt(np.maximum(0,1-r2))
    rng = np.random.default_rng(72)
    if kind == 'sun':
        light = (0.72+0.28*z) * rng.normal(1,.045,z.shape)
        rgb = np.dstack([light*312,light**2*220,light**3*116])
    else:
        lon = np.arctan2(x,z)
        lat = np.arcsin(y)
        a = lat*15+1.3*np.sin(lat*7+lon*2)+.47*np.sin(lon*4-lat*9)
        streaks = .75+.09*np.sin(a)+.09*np.cos(a*2.1)+.05*np.cos(7*a+lon*6)
        for size in (10,30,85,240):
            b = Image.fromarray(rng.normal(125,37,(size,size)).clip(0,255).astype('uint8'))
            streaks += (np.array(b.resize((560,560))).astype(float)-125)/1040
        light = (.11+.99*np.maximum(0,z*.64-x*.75-y*.23)**.48)
        rgb = np.dstack((315*streaks,241*streaks**1.5,166*streaks**2.1))*light[...,None]
        rgb += np.array([8,11,28])+np.exp(-11*z)[...,None]*[34,18,4]
    if kind in ('Jupiter','Saturn','Neptune','Uranus','earth'):
        a = np.arcsin(y)+.024*np.sin(x*9+y*5)+.073*(1-z)
        if kind=='earth':
            coast = np.sin(8*x+2*a)+np.sin(7*a-x*4)+np.cos(11*(x+a))+.32*np.cos(25*a+15*x)
            ocean = np.array([17,110,206])
            rgb = np.where((coast>.68)[...,None],np.array([113,196,120]),ocean)
            rgb = np.where((abs(a)>1.22)[...,None],np.array([234,247,249]),rgb)
            rgb = rgb+np.maximum(0,np.cos(a*21+3*x+2*np.sin(x*6))-.6)[...,None]*170
        else:
            col = {'Jupiter':[250,193,141], 'Saturn':[252,216,155],
                   'Neptune':[53,113,248], 'Uranus':[118,228,232]}[kind]
            stripe = np.sin(20*a)+.64*np.cos(35*a)+.4*np.cos(55*a)+.15*np.sin(130*a)
            rgb = np.array(col)+stripe[...,None]*(22 if kind=='Jupiter' else 9)
            if kind=='Jupiter':
                storm=((x+.33)/.20)**2+((y-.356)/.106)**2
                rgb=np.where((storm<1)[...,None],np.array([215,102,62])+storm[...,None]*27,rgb)
        rgb = rgb*(.3+.8*np.maximum(0,z*.9-x*.43-y*.21)**.55)[...,None]
    return Image.fromarray(np.dstack((rgb,(r2<1)*255)).clip(0,255).astype('uint8'))


def space_art(im,d,shot,p,clock):
    x,y = 343,511
    for a,b in [(91,357),(581,640),(509,307),(96,713)]:
        spark(d,a,b,7+3*sin(clock*3+a),PAPER)
    if shot in ('orbit','year'):
        label(d,(x,219),'సూర్యుడి చుట్టూ',50,PAPER)
        path = [(x+240*cos(t),y+174*sin(t)) for t in np.linspace(-pi/2,-pi/2-2*pi,241)]
        d.line(path,fill='#73799a',width=3)
        idx = min(240,int(p*260)) if shot=='orbit' else 240
        d.line(path[:idx+1],fill=LIME,width=5)
        place(im,'sun',x,y,173)
        place(im,'venus',*path[idx],84)
        if shot=='year':
            label(d,(x,792),'≈ 225',80,LIME,360,True)
        else:
            label(d,(x,792),'ఒక ఏడాది',55,LIME)
    elif shot=='bars':
        label(d,(x,205),'ఎంత తేడా?',64,PAPER)
        for i,(n,name,c) in enumerate([(225,'సూర్యుడి చుట్టూ','#ffc479'),(243,'తన చుట్టూ తాను',LIME)]):
            cy = 351+i*205
            label(d,(235,cy),name,37,PAPER,322)
            label(d,(553,cy),str(n),50,c,144,True)
            box(d,345,cy+78,530,42,20,'#444668')
            w = max(5,530*n/243*ease((p-.13*i)*3.2))
            box(d,80+w/2,cy+78,w,42,min(w/2,20),c)
        if p>.32:
            label(d,(x,778),'≈ 18',90,LIME,440,True)
        else:
            label(d,(x,778),'?',86,LIME,440,True)
    else:
        head = {'planet':'ఏ గ్రహం?', 'reveal':'శుక్రుడు', 'turn':'తన చుట్టూ తాను', 'spin':'ఒక భ్రమణం'}[shot]
        label(d,(x,209),head,62,PAPER)
        size = 428+2*round(20*p) if shot in ('planet','reveal') else 370
        place(im,'venus',x,y+7*sin(clock*1.9),size)
        if shot in ('turn','spin'):
            # Viewed from above the northern orbital plane, spin is retrograde.
            path = [(x+246*cos(t),y+90*sin(t)) for t in np.linspace(0,pi,121)]
            d.line(path,fill='#fff6dd',width=4)
            j = min(120,round(p*120))
            circle(d,*path[j],10,LIME)
            d.polygon([(x-245,y-10),(x-261,y+22),(x-230,y+18)],fill=LIME)
            label(d,(x,789),'≈ 243' if shot=='spin' else 'నెమ్మదిగా…',74,LIME,450,shot=='spin')
        elif shot=='planet':
            label(d,(x,805),'ఒక చుట్టు  >  ఒక ఏడాది',41,LIME)
        else:
            label(d,(x,805),'V E N U S',37,LIME,430,True)


@lru_cache(maxsize=256)
def wrap(s):
    words = s.split()
    for sz in range(42,29,-2):
        f = font(sz)
        for n in sorted(range(1,len(words)+1),key=lambda k:0 if k==len(words) else abs(len(' '.join(words[:k]))-len(s)*.48)):
            lines = [' '.join(words[:n]), ' '.join(words[n:])]
            if max(f.getlength(v) for v in lines) < 552:
                return sz,[v for v in lines if v]
    raise ValueError('Split caption before rendering: '+s)


def frame(story,cue,p,clock,progress,values=None):
    space = story.category=='earth_space'
    im = background(space).copy()
    d = ImageDraw.Draw(im)
    main = PAPER if space else INK
    box(d,143,101,189,46,23,LIME if space else INK)
    label(d,(143,101),'FACTVERSE',24,INK if space else PAPER,161,True)
    label(d,(298,101),'తెలుగు',25,main,104)
    label(d,(551,101),'SPACE' if space else 'PSYCHOLOGY',20,main,177,True)
    box(d,345,150,580,5,2,'#464961' if space else '#90b8a8')
    w = max(5,580*progress)
    box(d,55+w/2,150,w,5,2,LIME if space else TEAL)
    if cue.shot=='subscribe':
        kind = story.slug.split('-')[1].title() if values else ('venus' if space else 'shirt')
        place(im,kind,346,413+7*sin(clock*2),366)
        label(d,(346,675),'FACTVERSE TELUGU',40,main,555,True)
        box(d,345,787,454+20*ease(p*5),114,56,LIME if space else '#d5362a')
        d.polygon([(175,763),(175,811),(215,787)],fill=INK if space else PAPER)
        label(d,(379,787),'SUBSCRIBE',42,INK if space else PAPER,334,True)
    elif values:
        widths_art(im,d,story,cue.shot,p,clock,values)
    elif space:
        space_art(im,d,cue.shot,p,clock)
    elif story.slug=='price':
        shop(im,d,cue.shot,p,clock)
    else:
        raise ValueError('No matching visual plan')
    if cue.shot in ('spin','year','bars'):
        label(d,(344,865),'భూమి రోజుల్లో',27,PAPER)
    size,lines = wrap(cue.caption)
    cy = 992+round(10*(1-ease(p*9)))
    box(d,341,cy,606,164 if len(lines)==2 else 117,30,'#141e36' if not space else '#eceefb')
    for i,s in enumerate(lines):
        label(d,(341,cy+(i-(len(lines)-1)/2)*65),s,size,
              (INK if space else PAPER) if i==0 else (TEAL if space else LIME),562)
    return im


def widths_art(im,d,story,shot,p,clock,values):
    from discovery import GIANTS
    name = story.slug.split('-')[1].title()
    tel = GIANTS[name][0]
    n = round(values[name]/values['Earth'])
    size = 492
    unit = round(size*values['Earth']/values[name])
    x,y = 342,518
    def earth(x,y,w):
        place(im,'earth',x,y,w)
    if shot=='earth':
        label(d,(x,236),'భూమి',62,PAPER)
        earth(x,y,300)
        d.line((x-150,y,x+150,y),fill=PAPER,width=4)
        label(d,(x,802),f'{values["Earth"]:,} km',62,LIME,480,True)
        return
    head = {'guess':'ఎంత తేడా?', 'measure':'వ్యాసం','giant':tel,'row':'లెక్కపెట్టండి!',
            'result':f'సుమారు {n} భూములు','scale':'వెడల్పు మాత్రమే'}[shot]
    label(d,(x,211),head,50,PAPER)
    place(im,name,x,y,size)
    if shot in ('measure','giant','scale'):
        w = round(size*ease(p*3))
        d.line((x-size//2,y,x-size//2+w,y),fill=LIME,width=5)
        for i in (x-size//2,x-size//2+w):
            circle(d,i,y,8,LIME)
    if shot in ('row','result','scale'):
        count = n if shot!='row' else min(n,1+int(n*p))
        for i in range(count):
            earth(round(x+(i-(n-1)/2)*unit),y if shot!='scale' else 822,unit)
        if shot!='scale':
            label(d,(x,827),str(count),70,LIME,125,True)
    elif shot=='giant':
        label(d,(x,816),f'{values[name]:,} km',61,LIME,460,True)
    else:
        earth(x,837,unit)
        label(d,(x+120,837),'భూమి',32,LIME,155)

