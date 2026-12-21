"""One-off listening samples for the width comparisons. No network other than Telugu speech."""
from pathlib import Path
import json
from speech import RATE,voice,write

lines=[
  ('ten','పది భూములు సరిపోతాయా?',1.075),
  ('jupiter','గురుగ్రహం వెడల్పుని మన భూమితో కొలుద్దాం!',1.08),
  ('side','ఇలా పక్కపక్కన పెడదాం. లెక్కపెట్టండి!',1.075),
  ('first','ఒకటి, రెండు, మూడు...',1.01),
  ('middle','నాలుగు, ఐదు, ఆరు, ఏడు...',1.02),
  ('last','ఎనిమిది, తొమ్మిది... పది!',1.035),
  ('pause','అరే! ఇంకా చోటుందే!',1.06),
  ('eleven','పదకొండు భూములు పెట్టినా, కాస్త ఖాళీ మిగిలింది!',1.05),
  ('tiny','ఆ కాస్తా ఎంతో తెలుసా?',1.07),
  ('payoff','దాదాపు రెండు వేల ఏడు వందల కిలోమీటర్లు!',1.04),
  ('tight','ఇంకో భూమి కూడా పట్టేసింది!',1.055),
  ('after','పదకొండు భూములు పెట్టాక కూడా, ఆ చిన్న ఖాళీ చూశారా?',1.08),
  ('eight','ఎనిమిది భూములు సరిపోతాయా?',1.105),
  ('saturn','వలయాల్ని పక్కన పెట్టి, శని గ్రహం వెడల్పు కొలుద్దాం!',1.08),
  ('satlast','ఎనిమిది... తొమ్మిది!',1.02),
  ('satend','తొమ్మిది భూములు పెట్టినా, కాస్త ఖాళీ మిగిలింది!',1.08),
  ('satgap','దాదాపు ఐదు వేల ఏడు వందల కిలోమీటర్లు!',1.04),
  ('three','మూడు భూములు సరిపోతాయా?',1.085),
  ('uranus','యురేనస్ వెడల్పుని మన భూమితో కొలుద్దాం!',1.08),
  ('neptune','నెప్ట్యూన్ వెడల్పుని మన భూమితో కొలుద్దాం!',1.08),
  ('uranend','నాలుగు భూములు పెట్టినా, కాస్త ఖాళీ మిగిలింది!',1.08),
  ('urangap','దాదాపు వంద కిలోమీటర్లు!',1.035),
  ('nepend','నాలుగో భూమి కొంచెం బయటకి వచ్చేసింది!',1.055),
  ('nepgap','దాదాపు పదిహేను వందల కిలోమీటర్లు!',1.045),
  ('nepask','ఎంత బయటకి వచ్చిందో తెలుసా?',1.065),
]
if __name__=='__main__':
    out=Path('previews/listen')
    out.mkdir(parents=True,exist_ok=True)
    (out/'lines.json').write_text(json.dumps(lines,ensure_ascii=False))
    for artist in ['Puck','Leda','Sadachbia']:
        for name,text,rate in lines:
            try:
                snd=voice(text,artist=artist,pace=rate)
                write(out/f'{artist}-{name}.wav',snd)
                print(artist,name,round(len(snd)/RATE,3),flush=True)
            except (ValueError,RuntimeError) as err:
                print(artist,name,str(err)[:50],flush=True)
                if 'HTTP 400' in str(err) or 'HTTP 403' in str(err) or 'HTTP 429' in str(err):
                    break
