"""Run before rendering. Tests exercise the same renderer and audio gates."""
from pathlib import Path
import struct
import subprocess as sp
import unittest
from types import SimpleNamespace
import numpy as np
from edit import BASE, RATE, graphics, load_story, timeline
from review import check_flow
from ending_audio import check_ending_audio


class StudioTest(unittest.TestCase):
    def test_captions(self):
        for name in ('float', 'siphon'):
            s=load_story(name)
            self.assertTrue(s['source'].startswith('https://'))
            self.assertNotEqual(s['source'],s['extra'])
            self.assertEqual(len(set(b['caption'] for b in s['beats'])),35)
            for i in range(35):
                self.assertEqual(graphics(s,i).size,(720,1280))

    def test_shifted_story(self):
        for name in ('float','siphon'):
            takes=Path('work/takes')/name
            if not takes.is_dir(): continue
            s=load_story(name)
            s['beats'][0]['caption']=s['beats'][1]['caption']
            with self.assertRaisesRegex(ValueError,'edition'):
                timeline(s,takes)

    def test_engine(self):
        for name in ('float','siphon'):
            s=load_story(name)
            spans=[(SimpleNamespace(**b),i*5,(i+1)*5) for i,b in enumerate(s['beats'])]
            data=sp.check_output([str(BASE/'scene'),name,'180'],
                input=''.join(f'{i} 1 {i*3}\n' for i in range(35)).encode())
            frame=180*320*3+4
            self.assertEqual(len(data),frame*35)
            flow=np.repeat([struct.unpack_from('f',data,i*frame)[0] for i in range(35)],5)
            check_flow(name,spans,flow)
            for invalid in (np.zeros_like(flow),np.ones_like(flow)):
                with self.assertRaisesRegex(ValueError,'disagree'):
                    check_flow(name,spans,invalid)
            for j in range(35):
                rgb=np.frombuffer(data,'uint8',frame-4,j*frame+4)
                self.assertGreater(rgb.std(),16)
        for bad in ('35 .5 1','-1 0 0','4 1.01 1'):
            self.assertNotEqual(sp.run([str(BASE/'scene'),'float','180'],input=bad.encode()).returncode,0)

    def test_ending(self):
        voice=np.zeros(2*RATE)
        voice[:RATE]=np.sin(np.arange(RATE)*.12)*.14
        check_ending_audio(voice,voice,0)
        for bad in [np.zeros_like(voice),voice[:RATE-20],voice.copy()]:
            bad[RATE//2:]=0
            with self.assertRaises(ValueError):
                check_ending_audio(voice,bad,0)
        with self.assertRaises(ValueError):
            check_ending_audio(voice[:RATE],voice[:RATE],0)


if __name__=='__main__':unittest.main()
