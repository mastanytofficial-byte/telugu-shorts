import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import time
import unittest
from dataclasses import replace
from unittest.mock import patch
from urllib.error import HTTPError

import numpy as np

from art import frame
from cosmos import row_times
from discovery import discover, build, GIANTS
from evidence import check, report
import preview
from render import timeline, inspect_picture, render, RATE, FPS
from speech import voice, tracks, TAKES
from stories import PRICE, VENUS, STORIES, validate, validate_copy, choose

VALUES = {'Earth':12756,'Jupiter':142984,'Uranus':51118,'Neptune':49528,'Saturn':120536}
ALL = (*STORIES,*(build(n,VALUES) for n in GIANTS))
HTML = ('Earth is the fifth planet. Its equatorial diameter of about 7,926 miles (12,756 kilometers). '
        'Jupiter is the largest. Its equatorial diameter of 88,846 miles (about 142,984 kilometers).')


def edit(s,i,**fields):
    cues=list(s.cues)
    cues[i]=replace(cues[i],**fields)
    return replace(s,cues=tuple(cues))


class PreviewTests(unittest.TestCase):
    def test_editorial_changes_need_review(self):
        approved = preview.reviews()
        for story in ALL:
            validate(story,approved)
        for bad in (replace(PRICE,title='తప్పు'), replace(PRICE,cues=PRICE.cues[:-1]),
                    replace(PRICE,source=''),edit(PRICE,0,speech='డాక్టర్లు ముప్పై శాతం'),
                    build('Jupiter',dict(VALUES,Jupiter=143020))):
            with self.assertRaises(ValueError):
                validate(bad,approved)

    def test_no_repeat_or_generic_fallback(self):
        state = {'usedTopics':{'psychology':[' anchoring  BIAS! ']}}
        self.assertEqual(choose(STORIES,state),VENUS)
        self.assertIsNone(choose(STORIES,state,['venus']))
        state['usedTitles']=[VENUS.title+' 🌎']
        self.assertIsNone(choose(STORIES,state))

    def test_keep_telugu_answer_and_cta_in_place(self):
        for bad in (edit(PRICE,0,speech='మీకు తెలుసా?'),edit(PRICE,2,speech='ధర 999 రూపాయలు!'),
                    edit(PRICE,2,caption='యాంకరింగ్'),edit(VENUS,4,caption='ఇంకా 18 రోజులు'),
                    edit(ALL[2],1,caption='మొత్తం 11 భూములు'),edit(VENUS,4,shot='unrelated'),
                    edit(VENUS,0,caption=VENUS.cues[2].caption),
                    edit(PRICE,2,speech=PRICE.cues[-1].speech),
                    edit(VENUS,-1,speech='మరిన్ని చక్కటి కథలు!')):
            with self.assertRaises(ValueError):
                validate_copy(bad)

    def test_evidence(self):
        self.assertEqual('live-match',check(VENUS,lambda _: '243 Earth days, one trip around the Sun, 225 Earth days'))
        with self.assertRaises(ValueError):
            check(VENUS,lambda _: '225 Earth days, one trip around the Sun, 243 Earth days')
        with self.assertRaises(ValueError):
            check(PRICE,lambda _: '{"resultList":{"result":[{"pmid":99,"abstractText":"another study"}]}}')
        def offline(_):
            raise TimeoutError()
        self.assertFalse(report(PRICE,offline)['publish'])
        self.assertNotEqual(report(PRICE,offline)['status'],'live-match')

    def test_failed_source_clears_pending_render(self):
        with TemporaryDirectory() as tmp, patch.object(preview,'PLAN',Path(tmp)/'plan'), \
                patch.object(preview,'get',return_value=HTML), \
                patch.object(preview,'report',return_value={'status':'reviewed-copy-only'}):
            preview.PLAN.write_text('{}')
            with self.assertRaises(ValueError):
                preview.verify('suite',[])
            self.assertFalse(preview.PLAN.exists())

    def test_tampered_or_expired_plans(self):
        story=ALL[2]
        data=preview.source_for(story,VALUES)
        plan=dict(verified=time.time(),mode='next',episodes={story.slug:data})
        self.assertEqual(list(preview.checked_episodes(plan))[0][0],story)
        for change in ({'source':'unreviewed'},{'widths':dict(VALUES,Jupiter=142988)},
                       {'publish':True},{'status':'reviewed-copy-only'},{'finding':'changed'}):
            with self.assertRaises(ValueError):
                list(preview.checked_episodes(dict(plan,episodes={story.slug:dict(data,**change)})))
        for change in ({'verified':0},{'mode':'suite'},{'episodes':{}}):
            with self.assertRaises(ValueError):
                list(preview.checked_episodes(dict(plan,**change)))

    def test_next_reads_previous_previews_without_touching_production(self):
        with TemporaryDirectory() as tmp, patch.object(preview,'PLAN',Path(tmp)/'plan'), \
                patch.object(preview,'STATE',Path(tmp)/'state'),patch.object(preview,'OUT',Path(tmp)), \
                patch.object(preview,'get',return_value=HTML):
            actual='{"usedTopics":{"psychology":["Anchoring Bias"]}}'
            preview.STATE.write_text(actual)
            (Path(tmp)/'venus.json').write_text('{}')
            preview.verify('next',[])
            self.assertEqual(list(json.loads(preview.PLAN.read_text())['episodes']),['width-jupiter'])
            with self.assertRaises(ValueError):
                preview.verify('next',['width-jupiter'])
            self.assertEqual(preview.STATE.read_text(),actual)

    @patch.dict(os.environ,GOOGLE_TTS_API_KEY='local-test')
    def test_rate_limits_bounded(self):
        for code,attempts in [(400,1),(429,3),(503,3)]:
            calls=[]
            def fail(req,**kwargs):
                calls.append(req.data)
                raise HTTPError('',code,'test',{},None)
            with self.assertRaises(RuntimeError):
                voice(PRICE.cues[0].speech,fail,lambda _:None)
            self.assertEqual(len(calls),attempts)

    def test_generated_measurements_follow_source(self):
        _,s=discover({},fetch=lambda _:HTML)
        self.assertIn('11',s.cues[5].caption)
        self.assertIn('పదకొండు',s.cues[5].speech)
        self.assertIsNone(discover({},[s.slug],fetch=lambda _:HTML)[1])
        for bad in (HTML.replace('142,984','21'),HTML.replace('12,756','999'),
                    HTML.replace('kilometers','miles'),HTML+HTML.replace('142,984','142,777')):
            with self.assertRaises(ValueError):
                discover({},fetch=lambda _:bad)

    def test_preview_workflow_isolated(self):
        job=(preview.HERE.parent/'.github/workflows/factverse-preview.yml').read_text()
        self.assertIn("github.ref == 'refs/heads/test/factverse-telugu-preview'",job)
        self.assertIn('contents: read',job)
        self.assertIn('persist-credentials: false',job)
        for forbidden in ('secrets.', 'schedule:', 'node index.js', 'git push', 'variants.py'):
            self.assertNotIn(forbidden,job)


class RenderTests(unittest.TestCase):
    def test_all_six_timelines_and_caption_bounds(self):
        for story in ALL:
            spans,mix=timeline(story,list(tracks(story)))
            for cue,a,b in spans:
                for p in (0,.6,.99):
                    self.assertEqual(frame(story,cue,p,(a+p*(b-a))/FPS,p,VALUES).size,(720,1280))
            last,start,end=spans[-1]
            self.assertLessEqual(spans[0][-1],2*FPS)
            self.assertEqual(len(mix)*FPS,end*RATE)
            self.assertEqual(last.shot,'subscribe')
            self.assertGreater(end-start,FPS*2)
            self.assertLess(np.max(abs(mix)),1)

    def test_count_sync_and_proportions(self):
        for name in GIANTS:
            cut=build(name,VALUES)
            n=round(VALUES[name]/VALUES['Earth'])
            onsets=row_times(n,name)
            self.assertEqual(len(onsets),n)
            self.assertTrue(.8<onsets[-1]<.93)
            self.assertTrue(all(a<b for a,b in zip(onsets,onsets[1:])))
            for shot in ('guess','pullback','row','result','scale'):
                cue=next(c for c in cut.cues if c.shot==shot)
                with patch('cosmos.globe') as draw:
                    frame(cut,cue,.99,1,.8,VALUES)
                    world,*earths=[c.args for c in draw.call_args_list]
                    self.assertEqual(world[1],name)
                    self.assertEqual(len(earths),1 if shot in ('guess','pullback') else n)
                    for e in earths:
                        self.assertAlmostEqual(world[4]/e[4],VALUES[name]/VALUES['Earth'])

    def test_no_wrong_or_missing_voice(self):
        with self.assertRaises(ValueError):
            list(tracks(edit(PRICE,0,speech='ఇది ఎంత ఖరీదు?')))
        clips=list(tracks(PRICE))
        for bad in (clips[:-1],[np.zeros(RATE)]+clips[1:],[np.ones(RATE*3)]+clips[1:]):
            with self.assertRaises(ValueError):
                timeline(PRICE,bad)

    def test_corrupt_recording_or_reassigned_line_is_rejected(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            shutil.copyfile(TAKES/'lines.json',folder/'lines.json')
            (folder/'price.opus').write_bytes(b'wrong audio')
            with self.assertRaisesRegex(ValueError,'Recording changed'):
                list(tracks(PRICE,folder))
            (folder/'lines.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'voice mapping'):
                list(tracks(PRICE,folder))

    def test_blank_missing_or_frozen_picture(self):
        spans=[(PRICE.cues[0],0,25)]
        x=np.zeros((25,64,64))
        with self.assertRaises(ValueError):
            inspect_picture(x,spans)
        x[:,:32]=180
        with self.assertRaises(ValueError):
            inspect_picture(x,spans)
        x[10:,:32]=140
        with self.assertRaises(ValueError):
            inspect_picture(x[:-1],spans)
        self.assertIn('choice',inspect_picture(x,spans))

    def test_unrelated_footage_or_wrong_scale(self):
        with self.assertRaises(ValueError):
            frame(PRICE,replace(PRICE.cues[0],shot='unrelated'),0,0,0)
        s=ALL[2]
        with self.assertRaises(ValueError):
            render(s,[],'.',preview.source_for(s,dict(VALUES,Jupiter=141000)))
