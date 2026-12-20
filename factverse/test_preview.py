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
