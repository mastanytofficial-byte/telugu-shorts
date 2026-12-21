"""Match real footage and decoded frames locally. Same pinned model for both passes."""
import os,hashlib
from pathlib import Path
from urllib.request import urlopen
from functools import lru_cache
import numpy as np
from PIL import ImageOps

REV='6b7c523703ae26e39be4b03774966f8571c7f523'
ROOT=Path.home()/'.cache'/'factverse'/REV
WEIGHTS={
    'onnx/vision_model_quantized.onnx':'583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299',
    'onnx/text_model_quantized.onnx':'73baab855d406190da9faa498cfedf65f15cf309f4cc7385b7b032e6d08e5c3a',
    'tokenizer.json':'f7f3b7af117d467b58374797691a6438d3e6b9e9cef800dfd5dced7f697a90cd',
}
DISTRACTORS=['a random unrelated object','an advertisement with text','a screen full of text',
             'a blank background','a person talking to the camera','a closeup selfie',
             'a video game','a watermark or corporate logo','a generic computer screen']


def prepare():
    ROOT.mkdir(exist_ok=True,parents=True)
    for name,sha in WEIGHTS.items():
        path=ROOT/Path(name).name
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==sha: continue
        with urlopen('https://huggingface.co/Xenova/clip-vit-base-patch32/resolve/'+REV+'/'+name,
                     timeout=60) as r:
            blob=r.read(100_000_000)
        if hashlib.sha256(blob).hexdigest()!=sha:
            raise ValueError('Visual model mismatch')
        path.write_bytes(blob)


def unit(x):
    return x/np.maximum(1e-7,np.linalg.norm(x,axis=1,keepdims=True))


class Matcher:
    def __init__(self):
        import onnxruntime as runtime
        from tokenizers import Tokenizer
        prepare()
        self.tok=Tokenizer.from_file(str(ROOT/'tokenizer.json'))
        options=runtime.SessionOptions()
        options.intra_op_num_threads=2
        options.inter_op_num_threads=1
        def session(stream):
            return runtime.InferenceSession(str(ROOT/(stream+'_model_quantized.onnx')),options,
                                            providers=['CPUExecutionProvider'])
        self.text=session('text')
        self.vision=session('vision')
        self.tok.enable_truncation(77)
        self.tok.enable_padding(pad_id=49407,pad_token='<|endoftext|>')

    def encode_text(self,phrases):
        tokens=self.tok.encode_batch(phrases)
        inputs={'input_ids':np.array([t.ids for t in tokens],np.int64),
                'attention_mask':np.array([t.attention_mask for t in tokens],np.int64)}
        feeds={k.name:inputs[k.name] for k in self.text.get_inputs()}
        return unit(self.text.run(['text_embeds'],feeds)[0])

    def images(self,pics):
        crop=np.stack([np.asarray(ImageOps.fit(img.convert('RGB'),(224,224))) for img in pics])
        data=(crop/255-[.48145466,.4578275,.40821073])/[.26862954,.26130258,.27577711]
        out=[]
        for start in range(0,len(pics),4):
            tensor=data[start:start+4].transpose(0,3,1,2).astype(np.float32)
            out.append(self.vision.run(['image_embeds'],{'pixel_values':tensor})[0])
        return unit(np.concatenate(out))

    def score(self,topic,shots,pics):
        # Rate the closing image on its own query. The opening subject (e.g.
        # an eye) cannot substitute for the answer (e.g. a brain).
        focus=shots[-1].get('focus')
        labels=[s['visual'] for s in shots]+[topic.subject]+DISTRACTORS
        if focus:
            labels.append(focus)
        labels=['a clear photo of '+s for s in labels]
        vectors=self.images(pics)
        scores=self.encode_text(labels)@vectors.T
        direct,subject=scores[:6],scores[6]
        other=scores[7:7+len(DISTRACTORS)].max(axis=0)
        if focus:
            direct[5,scores[-1]<np.maximum(.20,other+.01)]=-1
        if 'brain' in shots[-1]['visual'].split() and 'eye' in topic.subject:
            direct[5,direct[5]<=subject+.012]=-1
        # Fresh footage queries include the exact main subject. A generic detail
        # (a road for 'perspective', a toy for 'skeleton') cannot pass on its own.
        import re
        prefix=' '.join(re.sub('[^A-Za-z -]',' ',topic.subject).lower().split())
        if all(s['visual'].lower().startswith(prefix) for s in shots[:5]):
            stop=6 if shots[-1]['visual'].lower().startswith(prefix) else 5
            direct[:stop,(subject<.218)|(subject<other+.018)]=-1
        return direct,subject,other,vectors


@lru_cache(maxsize=1)
def matcher():
    return Matcher()


def valid(direct,subject,other):
    # The subject alone must never rescue an unrelated visual cue.
    return (direct>=.196) & (np.maximum(direct,subject)>=np.maximum(.210,other+.010))


def assign(shots,subject,other,vectors,blocked=()):
    # Hardest shot first. Do not silently shift later shots to fill a gap.
    matches=valid(shots,subject,other)
    matches[5]&=valid(shots[5],shots[5],other)
    matches[:,list(blocked)]=False
    ranking=1.22*shots+.14*subject-.24*other
    ranking[5]=1.36*shots[5]-.24*other
    chosen=[None]*6
    taken=[]
    for i in sorted(range(6),key=lambda k: (int(matches[k].sum()), k)):
        for j in np.argsort(-ranking[i]):
            if (not matches[i,j] or j in taken or
                any(vectors[j]@vectors[k]>.967 for k in taken)):
                continue
            chosen[i]=int(j)
            taken.append(j)
            break
        if chosen[i] is None:
            raise ValueError('No distinct matching footage for shot '+str(i+1))
    return chosen


if __name__=='__main__':
    model=matcher()
    print('Visual model ready',model.encode_text(['a mountain','an ocean']).shape,flush=True)
