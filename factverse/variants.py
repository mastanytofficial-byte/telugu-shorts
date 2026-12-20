"""Compare versions of the Saturn name in Telugu without requesting a new episode."""
from pathlib import Path
from speech import voice, write
target=Path('previews/variants')
target.mkdir(parents=True,exist_ok=True)
for i,line in enumerate(['మన భూమి పక్కన, శనిగ్రహాన్ని చూడండి!', '', 'మన భూమి పక్కన శని గ్రహాన్ని చూడండి!', 'ఇదిగో మన భూమి. దాని పక్కన శనిగ్రహం!']):
    if i==1:
        continue
    write(target/f'option{i}.wav',voice(line,artist='Fenrir',pace=1.08))
