"""Failures must block submission, including on the final frame."""
import json, os, unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from PIL import Image

import prepare
import cut,inspect_cut,schedule,sources,footage
from editions import EDITIONS
from measurements import LABELS


def story():
    return [dict(line=line,visual=cue) for _,group in EDITIONS['Popcorn kernel'] for line,cue in group]


def history(count=8):
    return dict(runCount=count,recentRuns=[],usedTopics={},usedTitles=[])


class Schedule(unittest.TestCase):
    def test_rotation_and_subsequent_sources(self):
        for n,category in enumerate(sources.CATEGORIES):
            state=history(n)
            options=list(schedule.choices(state,8))
            self.assertEqual(options[0].category,category)
            self.assertEqual(len({item.category for item in options}),10)
            self.assertEqual(len({item.url for item in options}),len(options))
            state['usedTopics'][category]=[options[0].name]
            self.assertNotEqual(next(schedule.choices(state,8)).name,options[0].name)
        state=history(3)
        state['usedTopics']={'animal':['Bee Waggle Dance'],'earth_space':["Saturn's Rings"]}
        options=list(schedule.choices(state,25))
        self.assertTrue(options[0].url in LABELS)
        self.assertFalse(any(t.name in ['Honey bee communication','Saturn rings'] for t in options))

    def test_real_rejections_cannot_leave_a_release(self):
        with TemporaryDirectory() as d:
            out=Path(d)
            state=out/'state.json'
            state.write_text(json.dumps(history()))
            (out/'review.json').write_text('stale')
            with patch('schedule.candidate',side_effect=ValueError('unsuitable')) as attempt:
                with self.assertRaisesRegex(RuntimeError,'Nothing passed'):
                    schedule.run(state,out,1)
                self.assertEqual(attempt.call_count,14)
            self.assertFalse((out/'review.json').exists())
            self.assertEqual(json.loads(state.read_bytes()),history())

    def test_pending_story_is_quarantined_and_bad_candidate_replaced(self):
        with TemporaryDirectory() as d:
            out=Path(d)
            state=out/'state.json'
            state.write_text(json.dumps(history()))
            (out/'daily-pending').mkdir()
            (out/'daily-pending'/'123.json').write_text(json.dumps(
                dict(source=sources.PAGES['food'][2],topic='Popcorn kernel',run='123',media=[88])))
            with patch.dict(os.environ,{'GITHUB_RUN_ID':'123'}):
                with self.assertRaisesRegex(RuntimeError,'Unresolved'):schedule.run(state,out,1)
            with patch.dict(os.environ,{'GITHUB_RUN_ID':'124'}),patch('schedule.candidate',side_effect=[ValueError('bad audio'),'pass']) as attempt:
                self.assertEqual(schedule.run(state,out,1),'pass')
                self.assertEqual(attempt.call_count,2)
                for call in attempt.call_args_list:
                    self.assertNotEqual(call.args[0].category,'food')
                    self.assertIn(88,call.args[2])

    def test_independent_readback_rejects_missing_line_or_clipped_answer(self):
        shots=story()
        lines=[s['line'] for s in shots]
        self.assertEqual(inspect_cut.alignment(shots,' '.join(lines))['overall'],1)
        for i in range(6):
            with self.assertRaises(ValueError):
                inspect_cut.alignment(shots,' '.join(lines[:i]+lines[i+1:]))
        with self.assertRaises(ValueError):inspect_cut.alignment(shots,' '.join(lines).rsplit(' ',1)[0])
        self.assertEqual(inspect_cut.spoken_key('12'),inspect_cut.spoken_key('పన్నెండు'))

    def test_split_readback_covers_the_entire_original_cut(self):
        shots=story()
        spans=[(None,i*75,(i+1)*75) for i in range(6)]
        text=[' '.join(s['line'] for s in group) for group in (shots[:3],shots[3:])]
        with patch('inspect_cut.transcribe',side_effect=text) as listen:
            self.assertEqual(inspect_cut.readback('cut',spans,shots)['overall'],1)
            self.assertEqual([x.args for x in listen.call_args_list],[('cut',0,225),('cut',225,450)])
        with patch('inspect_cut.transcribe',side_effect=[text[0],'']):
            with self.assertRaises(ValueError):inspect_cut.readback('cut',spans,shots)

    def test_ice_and_eye_queries_reject_misleading_stock(self):
        for cue,slug in [('ice floating in water','drinks-bar-20350304'),('ice floating in water','ice-cubes-in-empty-glass'),
                         ('ice water','a-person-pouring-red-liquid-in-the-glass'),('iris eye','a-person-crying'),
                         ('human eye','cat-with-yellow-eyes')]:
            self.assertFalse(footage.depicts({'visual':cue},slug))
        self.assertTrue(footage.depicts({'visual':'ice floating in water'},'icebergs-floating-in-the-sea'))
        self.assertTrue(footage.depicts({'visual':'iris eye'},'close-up-of-eye'))

    def test_burned_caption_must_match_exact_cue(self):
        im=Image.new('RGB',(cut.W,cut.H),'#c0c0c0')
        a,b=(cut.Cue('line6',s['line'],s['line']) for s in story()[-2:])
        pic=cut.overlay(im,b,5,.5)
        self.assertGreater(inspect_cut.check_caption(pic,b,5),.95)
        with self.assertRaises(ValueError):inspect_cut.check_caption(pic,a,5)
        with self.assertRaises(ValueError):inspect_cut.check_caption(im,b,5)

    def test_no_ambiguous_editorial_results(self):
        line=story()[-1]['line']
        evidence=dict(answer=line,pictures=['visible subject']*6,matches=[True]*6,issue='',
                      facts=True,natural_telugu=True,safe=True,complete_answer=True)
        inspect_cut.check_review(evidence,line)
        for k,v in [('pictures',[]),('matches',[True]*5),('matches',[True]*5+[False]),('facts',1),
                    ('natural_telugu','yes'),('answer',story()[1]['line']),('answer',' '.join(line.split()[:2])),('safe',None),
                    ('issue','wrong subject'),('complete_answer',False)]:
            with self.assertRaises(ValueError):inspect_cut.check_review({**evidence,k:v},line)

    def test_live_step_isolated(self):
        workflow=(prepare.ROOT/'.github'/'workflows'/'daily-video.yml').read_text()
        before,after=workflow.split('      - name: Submit the checked short')
        for text in ('daily/schedule.py','node daily/ship.js check',"github.run_attempt == '1'"):
            self.assertIn(text,before)
        self.assertNotIn('YT_',before)
        self.assertNotIn('npm start',workflow)
        self.assertNotIn('push:',workflow)
        self.assertIn("steps.review.outputs.digest != ''",after)
        self.assertEqual(workflow.count('node daily/ship.js submit'),1)
        self.assertEqual(workflow.count('secrets.YT_REFRESH_TOKEN'),1)
        self.assertIn('persist-credentials: false',before)
