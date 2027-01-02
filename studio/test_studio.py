"""Run before rendering. Tests exercise the same renderer and audio gates."""
from pathlib import Path
import struct
import subprocess as sp
import unittest
from types import SimpleNamespace
import numpy as np
from edit import BASE, RATE, N, graphics, load_story, timeline, articulation, THINK, QUESTIONS, poll, performance
from PIL import Image
from review import check_flow
from ending_audio import check_ending_audio


class StudioTest(unittest.TestCase):
    def test_captions(self):
        for name in ('float', 'siphon', 'mill'):
            s=load_story(name)
            self.assertTrue(s['source'].startswith('https://'))
            self.assertNotEqual(s['source'],s['extra'])
            self.assertEqual(len(set(b['caption'] for b in s['beats'])),35)
            for i in range(35):
                self.assertEqual(graphics(s,i).size,(720,1280))

    def test_shifted_story(self):
        for name in ('float','siphon','mill'):
            takes=Path('work/takes')/name
            if not takes.is_dir(): continue
            s=load_story(name)
            s['beats'][0]['caption']=s['beats'][1]['caption']
            with self.assertRaisesRegex(ValueError,'edition'):
                timeline(s,takes)

    def test_engine(self):
        for name in ('float','siphon','mill'):
            s=load_story(name)
            spans=[(SimpleNamespace(**b),i*5,(i+1)*5) for i,b in enumerate(s['beats'])]
            data=sp.check_output([str(BASE/'scene'),name,'180'],
                input=''.join(f'{i} 1 {i*3} 0\n' for i in range(35)).encode())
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
            self.assertNotEqual(sp.run([str(BASE/'scene'),'float','180'],input=(bad+' 0').encode()).returncode,0)

    def test_mill_guest_is_visible(self):
        # With the clock fixed, only the mouth and associated head motion
        # should change. Check the visible area, above the subtitle overlay.
        story=load_story('mill')
        shots=[i for i,b in enumerate(story['beats']) if b['speaker']=='guest']
        data=sp.check_output([str(BASE/'scene'),'mill','180'],input=''.join(
            f'{i} .5 {i*3.4:.2f} {mouth}\n' for i in shots for mouth in (0,1)).encode())
        px=np.frombuffer(data,dtype='uint8').reshape(len(shots),2,-1)[:,:,4:]
        frames=px.reshape(len(shots),2,320,180,3)[:,:,42:211]
        for i,(shut,open_) in zip(shots,frames):
            self.assertGreater(np.count_nonzero(shut!=open_),20,story['beats'][i]['key'])

    def test_turn_taking(self):
        spans=[(SimpleNamespace(speaker=actor),i*12,(i+1)*12)
               for i,actor in enumerate(('host','guest','host'))]
        audio=np.ones(36*N)*.12
        audio[16*N:21*N]=0
        result=articulation(spans,audio)
        self.assertTrue(np.all(result[:12]==0))
        self.assertTrue(np.all(result[24:]==0))
        self.assertGreater(result[14],.6)
        self.assertEqual(result[18],0)

    def test_predictions(self):
        for (name,key),(first,second,correct,reveal) in QUESTIONS.items():
            story=load_story(name)
            ids=[b['key'] for b in story['beats']]
            self.assertLess(ids.index(key),ids.index(reveal))
            self.assertNotEqual(first,second)
            self.assertIn(correct,(0,1))
            frame=Image.new('RGB',(720,1280))
            poll(frame,name,key,18,THINK+70)
            self.assertIsNone(frame.getbbox())
            poll(frame,name,key,75,THINK+70)
            box=frame.getbbox()
            self.assertGreater(box[2]-box[0],620)
            self.assertGreater(box[1],147)
            self.assertLess(box[3],280)
            win=Image.new('RGB',(720,1280))
            poll(win,name,reveal,2,62)
            self.assertIsNone(win.getbbox())
            poll(win,name,reveal,24,62)
            self.assertGreater(win.getbbox()[0],165)
            self.assertLess(win.getbbox()[2],535)

    def test_no_lost_phrases(self):
        # Two distinct frequencies with a long quiet gap between them.
        t=np.arange(2*RATE)/RATE
        a=np.sin(2*np.pi*600*t)*.12
        b=np.sin(2*np.pi*1480*t)*.12
        y=performance(np.r_[a,np.zeros(RATE),b,np.zeros(1800)])
        self.assertGreater(len(y),4*RATE)
        self.assertLess(len(y),5*RATE)
        for section,hz in ((y[:RATE],600),(y[-RATE:],1480)):
            self.assertLess(abs(np.argmax(abs(np.fft.rfft(section)))-hz),6)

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
