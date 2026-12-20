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
    expected = json.loads(Path(__file__).with_suffix('.json').read_text())
    (folder/'CREDITS.txt').write_text(CREDIT+'\n')
    for name in MAPS:
        url = ORIGIN+'2k_'+name+'.jpg'
        path = folder/(name+'.jpg')
        for i in range(3):
            try:
                if not path.exists():
                    with urlopen(url,timeout=20) as response:
                        data = response.read(4_000_000)
                    if hashlib.sha256(data).hexdigest() != expected[name]:
                        raise ValueError('Planet texture changed, check the source and its credit')
                    path.write_bytes(data)
                if hashlib.sha256(path.read_bytes()).hexdigest() != expected[name]:
                    raise OSError('Cache mismatch')
                with Image.open(path) as im:
                    if im.format!='JPEG' or im.size!=(2048,1024):
                        raise ValueError('Expected a 2k planet texture')
                    im.load()
                print(name, 'map verified', flush=True)
                break
            except OSError as error:
                path.unlink(missing_ok=True)
                print(name,type(error).__name__,str(error)[:100],flush=True)
                if i == 2:
                    raise
                time.sleep(i+1)


if __name__=='__main__':
    prepare()
