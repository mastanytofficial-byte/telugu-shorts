"""Audition delivery and syllables using a short shared Telugu excerpt."""
from pathlib import Path
import numpy as np
from speech import voice, RATE, write

def audition(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for name in ('Puck','Fenrir','Sadachbia','Leda'):
        clips=[]
        for text,pace in [('శుక్రుడికి ఏడాది గడిచిపోయింది. మరి తన చుట్టూ తాను తిరిగాడా?',1.06),
                          ('ఒక్క వరుసలో దాదాపు పదకొండు భూములు!',1.01)]:
            try:
                clips.extend([voice(text, artist=name, pace=pace), np.zeros(int(RATE*.24))])
            except (RuntimeError, ValueError) as e:
                print(name, str(e), flush=True)
                break
        if clips:
            write(folder/(name+'.wav'),np.concatenate(clips))

if __name__=='__main__':
    audition(Path('previews/audition'))
