"""Join preview sections, retaining the exact story clock and provenance."""
import subprocess as sp
from pathlib import Path
import json
import sys
from verify import edit_checks
from timing import D, F
SOURCES=('https://www.fao.org/4/y1187e/y1187e30.htm',
         'https://www.fao.org/4/a0823e/a0823e.pdf',
         'https://www.fao.org/4/y1187e/y1187e27.htm')
def finish(dest):
    edit_checks()
    n=int((D/'time.txt').read_text().split()[-1])
    mix=D/'mix.wav'
    assert mix.is_file()
    files=[D/entry.split("'")[1] for entry in (D/'clips.txt').read_text().splitlines()]
    assert len(files)==len(set(files))>0 and all(f.stat().st_size>20000 for f in files)
    sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-threads','3','-f','concat','-safe','1','-i',str(D/'clips.txt'),'-i',str(mix),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-vf','setpts=N/(30*TB)','-r',str(F),'-fps_mode','cfr','-c:v','libx264','-preset','fast','-crf','20.2','-maxrate','3350k','-bufsize','4800k','-pix_fmt','yuv420p','-threads','7','-profile:v','high','-level:v','3.1','-g','60','-c:a','aac','-b:a','148k','-ar','48000','-movflags','+faststart','-metadata','title=వరిపొలంలో తాడుతో చేపలకి మేత ఎలా వేస్తారు?','-metadata','comment=Original Telugu 3D illustration. Fish and insects enlarged for clarity. Sources: '+' | '.join(SOURCES),str(dest)],check=True)
    streams=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(dest)]))['streams']
    video,audio=streams
    assert video['width']==720 and video['height']==1280 and video['codec_name']=='h264'
    assert int(video['nb_frames'])==n and video['r_frame_rate']=='30/1'
    assert abs(float(audio['duration'])-n/F)<.04 and audio['codec_name']=='aac'
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
    print('Checked',n,'frames and both streams.',dest.stat().st_size,'bytes')
if __name__=='__main__':finish(Path(sys.argv[1]))
