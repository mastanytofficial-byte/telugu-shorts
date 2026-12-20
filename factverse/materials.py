"""Planetary maps for the 3D shader. No speech or production keys required."""
from pathlib import Path
from urllib.request import urlopen
import hashlib
import json
import time
from PIL import Image

ORIGIN = 'https://www.solarsystemscope.com/textures/download/'
CREDIT = ('Planet textures by Solar System Scope (https://www.solarsystemscope.com/textures/), '
          'CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Projected, lit and animated by Factverse Telugu.')
MAPS = ('earth_daymap', 'earth_clouds', 'jupiter', 'venus_atmosphere', 'saturn', 'uranus', 'neptune')
ROOT = Path(__file__).parent / 'maps'


def prepare(folder=ROOT):
    folder.mkdir(parents=True, exist_ok=True)
    digests = {}
    (folder/'CREDITS.txt').write_text(CREDIT+'\n')
    for name in MAPS:
        url = ORIGIN+'2k_'+name+'.jpg'
        path = folder/(name+'.jpg')
        for i in range(3):
            try:
                if not path.exists():
                    with urlopen(url,timeout=20) as response:
                        data = response.read(4_000_000)
                    path.write_bytes(data)
                with Image.open(path) as im:
                    assert im.format=='JPEG' and im.size==(2048,1024), (im.size, im.format)
                    im.load()
                digests[name]=hashlib.sha256(path.read_bytes()).hexdigest()
                print(name, digests[name], flush=True)
                break
            except (OSError, AssertionError) as error:
                path.unlink(missing_ok=True)
                print(name,type(error).__name__,str(error)[:100],flush=True)
                time.sleep(i+1)
    (folder/'sources.json').write_text(json.dumps(digests,indent=2)+'\n')


if __name__=='__main__':
    prepare(Path('previews/maps'))
