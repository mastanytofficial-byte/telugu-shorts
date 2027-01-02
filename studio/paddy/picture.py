"""Frame-exact portrait sections. Run with working directory at repository root."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import os,subprocess,sys,json,time
D=Path("work/paddy")
P=Path(__file__).resolve().parent
times=[tuple(map(int,s.split())) for s in (D/'time.txt').read_text().splitlines()]
caps=json.loads((D/'subs.json').read_text())
W=int(os.getenv('FARM_WIDTH',936))
H=W*16//9
FPS=30
EYE=int(os.getenv('FARM_SHADOW',1664))
fonts=Path(os.getenv('FARM_FONTS','/usr/share/fonts/truetype/artifacts/poppins'))
font='Poppins' if fonts.is_dir() else 'DejaVu Sans'
def stamp(i):
    a=round(i*100/FPS)
    return f'0:{a//6000:02d}:{a//100%60:02d}.{a%100:02d}'
def subtitle(path,origin,until):
    msg=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voice,{font},{45 if font=="Poppins" else 33},&H00FFFFFF,&H00FFFFFF,&H00090504,&H83000000,-1,0,0,0,100,100,0,0,1,3.7,1.9,2,22,22,181,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    for a,b,words,ends in caps:
        if a>=until or b<=origin:continue
        for j,(x,y) in enumerate(zip([0]+ends,ends)):
            u=max(0,a+x-origin)
            v=min(until-origin,a+y-origin)
            if v<=u:continue
            line=' '.join(r'{\c&H36ACFF&}'+word+r'{\c&HFFFFFF&}' if i==j else word for i,word in enumerate(words))
            msg+=f'Dialogue: 0,{stamp(u)},{stamp(v)},Voice,,0,0,0,,{line}\n'
    path.write_text(msg)
def filt(ass):
    f=f"scale=720:1280:flags=bicubic:out_color_matrix=bt709:out_range=tv,format=yuv420p,ass={ass}"
    if fonts.is_dir():f+=':fontsdir='+str(fonts)
    return f
def movie(a,b):
    start=time.time()
    out=D/f'v{a:04d}.mp4'
    ass=out.with_suffix('.ass')
    subtitle(ass,a,b)
    log=out.with_suffix('.log')
    with open(log,'w') as report:
        generator=subprocess.Popen([str(P/'farm'),str(W),str(EYE),str(D/'time.txt'),str(a),str(b)],stdout=subprocess.PIPE,stderr=report)
        try:
            cmd=['ffmpeg','-nostdin','-y','-loglevel','error','-threads','1','-filter_threads','1','-f','rawvideo','-pixel_format','rgb24','-framerate',str(FPS),'-video_size',f'{W}x{H}','-i','-','-vf',filt(ass),'-an','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17.7','-maxrate','4850k','-bufsize','4800k','-g','60','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
            subprocess.run(cmd,stdin=generator.stdout,stderr=report,check=True)
        finally:
            generator.stdout.close()
            rc=generator.wait()
            if rc:raise RuntimeError(f'Render failed, see {log}')
    print(a,b,out.stat().st_size,round(time.time()-start,1),'s',flush=True)
def tests(frame):
    ass=D/'demo.ass';subtitle(ass,frame,frame+1)
    pix=subprocess.check_output([str(P/'farm'),str(W),str(EYE),str(D/'time.txt'),str(frame),str(frame+1)])
    subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-framerate',str(FPS),'-video_size',f'{W}x{H}','-i','-','-vf',filt(ass),'-frames:v','1',str(D/f'sample{frame}.png')],input=pix,check=True)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='test':
        for f in sys.argv[2:]:tests(int(f))
    else:
        # Align each cut and split long moves to balance workers.
        cuts=[0,2,3,5,6,7,9,11,13,15,16,17,19,20,21,22,24,25,27,28,29,30,31,33,34,35,36,37,38,39,40,41]
        v=[times[i][0] for i in cuts[:-1]]+[times[-1][1]]
        (D/'clips.txt').write_text(''.join(f"file 'v{a:04d}.mp4'\n" for a in v[:-1]))
        with ThreadPoolExecutor(int(os.getenv('FARM_WORKERS','7'))) as pool:
            jobs=[pool.submit(movie,a,b) for a,b in zip(v,v[1:]) if len(sys.argv)==1 or str(a) in sys.argv[1:]]
            for future in as_completed(jobs):future.result()
