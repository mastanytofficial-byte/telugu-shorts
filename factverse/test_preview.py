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
from counting import GROUPS, schedule, visible, MIN_STEP, MAX_STEP
from comparison import geometry, pullback
from discovery import discover, build, GIANTS
from evidence import check, report
import preview
from render import timeline, inspect_picture, render, RATE, FPS, subtitles, timestamp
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
    def test_end_of_every_recording_survives_the_mix(self):
        from ending_audio import check_ending_audio
        for story in ALL:
            with self.subTest(story=story.slug):
                spans,mix,_,reference=timeline(story,list(tracks(story)),include_voice=True)
                start=spans[-1][1]*(RATE//FPS)
                self.assertGreater(check_ending_audio(reference,mix,start)['last_word_match'],.8)
                altered=mix.copy()
                end=np.flatnonzero(abs(reference)>.012)[-1]
                altered[end-int(.4*RATE):]=0
                with self.assertRaises(ValueError):
                    check_ending_audio(reference,altered,start)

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

    def test_second_endpoint_requires_the_same_paper_and_finding(self):
        from evidence import PUB,PUB_XML
        from urllib.error import URLError
        xml=('<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>20923048</PMID><Article>'
             '<Abstract><AbstractText>Price reference. Both factors anchored evaluations.</AbstractText>'
             '</Abstract></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>')
        def verify_page(doc):
            def fetch(url):
                if url==PUB:
                    raise URLError('offline')
                self.assertEqual(url,PUB_XML)
                return doc
            return check(PRICE,fetch)
        self.assertEqual(verify_page(xml),'live-match')
        for bad in (xml.replace('20923048','11'),xml.replace('anchored','ignored'),'<html/>'):
            with self.assertRaises(ValueError):
                verify_page(bad)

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
        result=next(c for c in s.cues if c.shot=='result')
        self.assertIn('11',result.caption)
        self.assertIn('పదకొండు',result.speech)
        self.assertIn('2,700',s.cues[-1].caption)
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
            spans,mix,hits=timeline(story,list(tracks(story)))
            for cue,a,b in spans:
                for p in (0,.6,.99):
                    self.assertEqual(frame(story,cue,p,(a+p*(b-a))/FPS,p,VALUES,
                                           hits.get(cue.shot,()),round(p*(b-a))).size,(720,1280))
            last,start,end=spans[-1]
            self.assertLessEqual(spans[0][-1],2*FPS)
            self.assertEqual(len(mix)*FPS,end*RATE)
            self.assertEqual(last.shot,'payoff' if hits else 'subscribe')
            self.assertGreater(end-start,FPS*2)
            self.assertLess(np.max(abs(mix)),1)

    def test_count_sync_and_proportions(self):
        for name in GIANTS:
            cut=build(name,VALUES)
            ratio=VALUES[name]/VALUES['Earth']
            spans,_,hits=timeline(cut,list(tracks(cut)))
            all_hits=[]
            for cue,a,b in spans:
                for number,at in hits.get(cue.shot,()):
                    earlier=number-((round(ratio)-1)//2 if cue.shot=='batch' else 1)
                    self.assertEqual(visible(hits[cue.shot],at-1)[0],earlier)
                    self.assertEqual(visible(hits[cue.shot],at)[0],number)
                    all_hits.append(a+at)
                    # Allow the new Earth to settle, then verify the actual draw calls.
                    with patch('comparison.globe') as draw:
                        frame(cut,cue,(at+6)/(b-a),(a+at+6)/FPS,.8,VALUES,hits[cue.shot],at+6)
                        world,*earths=[c.args for c in draw.call_args_list]
                        self.assertEqual(world[1],name)
                        self.assertEqual(len(earths),number)
                        for e in earths:
                            self.assertEqual(e[1],'earth')
                            self.assertAlmostEqual(world[4]/e[4],ratio)
                            self.assertGreaterEqual(e[2]-e[4],0)
                            self.assertLessEqual(e[2]+e[4],670)
            if round(ratio)>4:
                half=(round(ratio)-1)//2
                self.assertEqual([k for k,f in hits['batch']],[half,2*half])
                self.assertEqual(len(all_hits),3)
                self.assertLessEqual((all_hits[1]-all_hits[0])/FPS,2.1)
                self.assertLess(spans[-1][2]/FPS,21)
            else:
                self.assertEqual(len(all_hits),round(ratio))
            steps=np.diff(all_hits)/FPS
            self.assertTrue((steps>=MIN_STEP).all())
            self.assertTrue((steps[:-1]<=(2.1 if 'batch' in hits else MAX_STEP)).all())
            self.assertGreater(steps[-1],1.5)

    def test_challenge_and_non_repeating_ending(self):
        s=ALL[2]
        for bad in (edit(s,0,speech='మన భూమి ఇంత చిన్నదా?'),
                    edit(s,3,speech='ఒకటి, మూడు, నాలుగు...'),
                    edit(s,3,speech='ఇటు ఐదు భూములు, పక్కనే ఇంకో నాలుగు!'),
                    edit(s,-1,speech='అదీ ఒక్క వరుసలోనే!')):
            with self.assertRaises(ValueError):
                validate_copy(bad)
        for name in GIANTS:
            story=build(name,VALUES)
            n=round(VALUES[name]/VALUES['Earth'])
            remainder=VALUES[name]-n*VALUES['Earth']
            self.assertIn(f'{n-1} భూములు',story.cues[0].caption)
            self.assertIn(f'{remainder:+,} km',story.finding)
            self.assertIn(f'{round(abs(remainder)/100)*100:,}',story.cues[-1].caption)
            self.assertNotIn('సబ్',story.cues[-1].speech)

    def test_distance_cannot_end_on_a_number_or_reverse_the_result(self):
        for name in GIANTS:
            story=build(name,VALUES)
            final=story.cues[-1]
            ending='అంచు దాటుతుంది' if name=='Neptune' else 'ఖాళీ మిగులుతుంది'
            self.assertTrue(final.speech.endswith(ending+'.'))
            self.assertTrue(final.caption.endswith(ending))
            for old in ('దాదాపు రెండు వేల ఏడు వందల కిలోమీటర్లు!',
                        final.speech.replace(ending,'ఉంటుంది')):
                with self.assertRaises(ValueError):
                    validate_copy(edit(story,-1,speech=old))
            parts=list(tracks(story))
            spans,_,_=timeline(story,parts)
            _,a,b=spans[-1]
            self.assertGreaterEqual((b-a)/FPS-len(parts[-1])/RATE,.64)
        with self.assertRaises(ValueError):
            validate_copy(edit(VENUS,-2,speech='సుమారు పద్దెనిమిది రోజులు!'))

    def test_crowded_or_missing_numbers_stop_the_render(self):
        s=build('Uranus',VALUES)
        parts=list(tracks(s))
        spans,_,_=timeline(s,parts)
        i=next(i for i,c in enumerate(s.cues) if c.shot=='first')
        for offsets in ((0,.85),(0,.35,.7),(0,.75,1.3,1.9)):
            clips=parts.copy()
            clips[i]=np.zeros_like(parts[i])
            for sec in offsets:
                clips[i][round(RATE*sec):round(RATE*(sec+.14))]=.2
            with self.assertRaises(ValueError):
                schedule(s,clips,spans,FPS)

    def test_batch_needs_two_spoken_groups(self):
        for name in ('Saturn','Jupiter'):
            story=build(name,VALUES)
            parts=list(tracks(story))
            spans,_,_=timeline(story,parts)
            pos=next(i for i,c in enumerate(story.cues) if c.shot=='batch')
            for gap in (0,.3,2.4):
                broken=parts.copy()
                silence=np.zeros_like(parts[pos])
                silence[:round(.18*RATE)]=.2
                silence[round(gap*RATE):round((gap+.12)*RATE)]=.2
                broken[pos]=silence
                with self.assertRaises(ValueError):
                    schedule(story,broken,spans,FPS)

    def test_closeup_tracks_both_endpoints_through_last_frame(self):
        for name in GIANTS:
            ratio=VALUES[name]/VALUES['Earth']
            n=round(ratio)
            for progress in np.linspace(0,1,51):
                x,y,r=geometry(ratio,n,'payoff',progress)
                earth_edge=x+2*r*n/ratio
                planet_edge=x+2*r
                self.assertAlmostEqual((planet_edge+earth_edge)/2,342)
                self.assertTrue(165<abs(planet_edge-earth_edge)<254)
                self.assertEqual(planet_edge<earth_edge,name=='Neptune')

    def test_size_reference_stays_clear_of_planet_and_text(self):
        for name in GIANTS:
            ratio=VALUES[name]/VALUES['Earth']
            for u in np.linspace(0,1,101):
                x,y,r,ex,ey=pullback(name,ratio,u)
                self.assertGreater(np.hypot(x-ex,y-ey)-r-r/ratio,10)
                self.assertLess(ey+r/ratio,900)

    def test_subtitles_follow_each_spoken_number(self):
        for s in ALL:
            spans,_,hits=timeline(s,list(tracks(s)))
            rows=subtitles(spans,hits).strip().split('\n\n')
            lines=[row.splitlines() for row in rows]
            self.assertEqual(' '.join(line for _,_,line in lines),
                             ' '.join(c.speech for c,a,b in spans))
            for cue,a,b in spans:
                if cue.shot in GROUPS:
                    for (n,f),word in zip(hits[cue.shot],cue.speech.split(),strict=True):
                        self.assertIn((timestamp((a+f)/FPS),word),
                                      [(time.split()[0],line) for _,time,line in lines])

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
