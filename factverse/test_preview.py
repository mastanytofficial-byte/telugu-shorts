import json
import os
import unittest
from dataclasses import replace
from unittest.mock import patch
from urllib.error import HTTPError
from stories import PRICE, VENUS, STORIES, validate, choose
from preview import HERE
from speech import voice
from evidence import check, report


class PreviewTests(unittest.TestCase):
    def test_editorial_changes_need_review(self):
        approved = json.loads((HERE / 'reviewed.json').read_text())
        for story in STORIES:
            validate(story, approved)
        for bad in (replace(PRICE, title='తప్పు'),
                    replace(PRICE, cues=PRICE.cues[:-1]),
                    replace(PRICE, source=''),
                    replace(PRICE, cues=(replace(PRICE.cues[0], speech='డాక్టర్లు ముప్పై శాతం'),)+PRICE.cues[1:])):
            with self.assertRaises(ValueError):
                validate(bad, approved)

    def test_no_repeat_or_generic_fallback(self):
        state = {'usedTopics':{'psychology':['Anchoring Bias']}}
        self.assertEqual(choose(STORIES, state), VENUS)
        self.assertIsNone(choose(STORIES, state, ['venus']))

    def test_evidence(self):
        self.assertEqual('live-match', check(VENUS, lambda _: '243 Earth days, one trip around the Sun, 225 Earth days'))
        with self.assertRaises(ValueError):
            check(VENUS, lambda _: '225 Earth days, one trip around the Sun, 243 Earth days')
        with self.assertRaises(ValueError):
            check(PRICE, lambda _: '{"resultList":{"result":[{"pmid":99,"abstractText":"another study"}]}}')
        def offline(_):
            raise TimeoutError()
        self.assertFalse(report(PRICE, offline)['publish'])
        self.assertIn('reviewed-copy-only', report(PRICE, offline)['status'])

    @patch.dict(os.environ, GOOGLE_TTS_API_KEY='local-test')
    def test_rate_limits_bounded(self):
        for code, attempts in [(400,1), (429,3), (503,3)]:
            calls = []
            def fail(req, **kwargs):
                calls.append(req.data)
                raise HTTPError('', code, 'test', {}, None)
            with self.assertRaises(RuntimeError):
                voice(PRICE.cues[0].speech, fail, lambda _: None)
            self.assertEqual(len(calls), attempts)

from art import frame
from discovery import discover, build, GIANTS
from stories import validate_copy
from render import timeline, RATE, FPS
import numpy as np


class RenderTests(unittest.TestCase):
    def test_scaled_art_and_telugu(self):
        values = {'Earth':12756,'Jupiter':142984,'Uranus':51118,'Neptune':49528,'Saturn':120536}
        for name in GIANTS:
            story = build(name,values)
            validate_copy(story)
            for cue in story.cues:
                self.assertEqual(frame(story,cue,.5,1,.3,values).size,(720,1280))

    def test_generated_measurements_follow_source(self):
        html = ('Earth is the fifth planet. Its equatorial diameter of about 7,926 miles (12,756 kilometers). '
                'Jupiter is the largest. Its equatorial diameter of 88,846 miles (about 142,984 kilometers).')
        _,s = discover({},fetch=lambda _:html)
        self.assertIn('11',s.cues[5].caption)
        self.assertIn('పదకొండు',s.cues[5].speech)
        self.assertIsNone(discover({},[s.slug],fetch=lambda _:html)[1])
        with self.assertRaises(ValueError):
            discover({},fetch=lambda _:html.replace('142,984','21'))
        with self.assertRaises(ValueError):
            discover({},fetch=lambda _:html.replace('12,756','999'))

    def test_caption_shot_and_cta_coverage(self):
        for story in STORIES:
            clips = [np.sin(440*np.arange(RATE*2)*2*np.pi/RATE)*.17 for _ in story.cues]
            spans,mix = timeline(story, clips)
            for cue,a,b in spans:
                for p in (0,.6,.99):
                    self.assertEqual(frame(story,cue,p,a/FPS,.2).size,(720,1280))
            last,start,end = spans[-1]
            self.assertEqual(len(mix)*FPS, end*RATE)
            self.assertEqual(last.shot,'subscribe')
            self.assertGreater(end-start,FPS*2)
            with self.assertRaises(ValueError):
                timeline(story, clips[:-1])
            clips[0] *= 0
            with self.assertRaises(ValueError):
                timeline(story, clips)

    def test_no_wrong_footage(self):
        with self.assertRaises(ValueError):
            frame(PRICE,replace(PRICE.cues[0],shot='unrelated'),0,0,0)

