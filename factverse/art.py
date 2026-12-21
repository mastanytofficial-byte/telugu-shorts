"""Each cue is responsible for one animation and one caption. Measurements close on the answer."""
from design import W,H,ICE,GOLD,caption,endcard,imprint,vignette
from cosmos import venus
from comparison import width

def frame(story,cue,p,clock,progress,values=None,markers=(),local=0):
    if cue not in story.cues or not (0<=p<=1 and 0<=progress<=1):
        raise ValueError('Unexpected cue or clock')
    if story.slug=='price':
        from store import shop
        im=shop(cue.shot,p,clock)
    elif story.slug=='venus':
        im=venus(cue.shot,p,clock)
    elif story.slug.startswith('width-') and values:
        return width(story,cue,p,clock,values,markers,local)
    else:
        raise ValueError('Unmatched storyboard')
    accent=ICE if story.slug.startswith('width-') else GOLD
    mask=vignette()
    im.paste(mask,(0,0),mask)
    imprint(im,accent)
    if cue.shot=='subscribe':
        endcard(im,p,accent,story.category=='earth_space')
    else:
        caption(im,cue,p,accent)
    return im
