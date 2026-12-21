'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {publish,validate,validContext,body}=require('./release.js');
const {run}=require('../index.js');

const repo='mastanytofficial-byte/telugu-shorts';
const env={
  GITHUB_REPOSITORY:repo, GITHUB_EVENT_NAME:'schedule', GITHUB_REF:'refs/heads/main',
  GITHUB_RUN_ID:'999', GITHUB_SHA:'f'.repeat(40),
  GITHUB_WORKFLOW_REF:repo+'/.github/workflows/daily-video.yml@refs/heads/main'
};
const digest=s=>createHash('sha256').update(s).digest('hex');
function make(t) {
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'factverse-'));
  t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
  const dir=path.join(root,'work','verified');
  fs.mkdirSync(dir,{recursive:true});
  const file=name=>path.join(dir,name);
  const stateFile=path.join(root,'state.json');
  const state={runCount:211,usedTopics:{animal:['Turtle']},usedTitles:[],recentRuns:[],extra:'kept'};
  fs.writeFileSync(stateFile,JSON.stringify(state));
  const text=['చూసేది కళ్లా, మెదడా?','మొదట కాంతి కంట్లోకి వెళ్తుంది.', 'లెన్స్ కాంతిని రెటీనాపై కేంద్రీకరిస్తుంది.',
    'కణాలు దాన్ని సంకేతాలుగా మారుస్తాయి.', 'అవి మెదడుకు చేరతాయి.', 'మెదడు వాటిని దృశ్యంగా మారుస్తుంది.'];
  const shots=text.map((line,i)=>({line,visual:i===5?'human brain':'human eyes',ref:i<3?1:2,start:i*2,end:(i+1)*2,
    media:{id:i+1,url:'https://www.pexels.com/video/eyes-'+i+'/',by:'A <credit>'}}));
  const stamp=x=>'00:00:'+String(x).padStart(2,'0')+',000';
  const srt=shots.map((s,i)=>(i+1)+'\n'+stamp(s.start)+' --> '+stamp(s.end)+'\n'+s.line+'\n\n').join('');
  const files={'short.mp4':'sample bytes','short.srt':srt,'cover.jpg':'cover'};
  for(const [k,v] of Object.entries(files))fs.writeFileSync(file(k),v);
  const report={version:5,category:'human_body',run:env.GITHUB_RUN_ID,commit:env.GITHUB_SHA,ref:env.GITHUB_REF,
    title:text[0],state:digest(JSON.stringify(state)),topic:'How eyes see',seconds:12,mode:'scheduled',
    source:'https://www.nei.nih.gov/eye-health-information/healthy-vision/how-eyes-work',
    writer:'writer',reviewer:'reviewer',requires_editor:false,verified:Math.floor(Date.now()/1000),voice:'Achernar',
    closing:{question:text[0],answer:text[5],visual:'human brain',ref:2},
    shots,references:[1,2].map(index=>({index,digest:digest(String(index))})),
    hashes:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,digest(v)])),
    measurements:{ending_audio:{last_word_match:.95,hold_seconds:.74},lufs:-16,true_peak_db:-3.4,frames:300,
      pictures:Object.fromEntries(shots.map((_,i)=>['line'+(i+1),{contrast:20,motion:10}])),
      visual_match:shots.map(()=>[.27,.29,.3]),voice_match:shots.map(()=>.95)}};
  const save=()=>fs.writeFileSync(file('review.json'),JSON.stringify(report));
  save();
  return {root,dir,stateFile,file,report,save,state};
}

test('Only the scheduled or dispatched daily workflow on main may submit',async t=>{
  assert.ok(validContext(env));
  assert.ok(validContext({...env,GITHUB_EVENT_NAME:'workflow_dispatch'}));
  for(const override of [
    {GITHUB_REF:'refs/heads/test/factverse-telugu-preview'}, {GITHUB_EVENT_NAME:'push'},
    {GITHUB_REPOSITORY:'fork/unknown'}, {GITHUB_WORKFLOW_REF:'other'}, {GITHUB_RUN_ID:''}
  ]){
    const {root}=make(t);
    await assert.rejects(publish(root,{...env,...override},()=>assert.fail('no client')),/main daily workflow/);
  }
  for(const args of [[],['--publish'],['--publish','--preview']])await assert.rejects(run(args),/Unknown mode/);
});

test('A single unmodified short reaches one mocked upload and advances history once',async t=>{
  const f=make(t);
  let uploads=0;
  const mock=()=>({videos:{async insert(req,opts){
    uploads++;
    assert.equal(req.requestBody.snippet.defaultAudioLanguage,'te');
    assert.ok(req.requestBody.snippet.description.includes(f.report.source));
    assert.ok(!req.requestBody.snippet.description.includes('<'));
    assert.equal(opts.retry,false);
    for await(const chunk of req.media.body)assert.ok(chunk.length);
    return {data:{id:'mock-video'}};
  }},thumbnails:{async set(req){for await(const chunk of req.media.body)assert.ok(chunk.length);}}});
  assert.equal(body(f.report).snippet.title,f.report.title);
  await publish(f.root,env,mock);
  const next=JSON.parse(fs.readFileSync(f.stateFile));
  assert.equal(next.runCount,212);
  assert.equal(next.recentRuns.at(-1).videoId,'mock-video');
  assert.equal(next.extra,'kept');
  assert.equal(next.sourceDigests.length,2);
  assert.equal(next.mediaIds.length,6);
  assert.deepEqual(next.usedTopics.animal,['Turtle']);
  await assert.rejects(publish(f.root,env,mock));
  assert.equal(uploads,1);
});

test('Ambiguous upload errors consume the approval and keep history unchanged',async t=>{
  const f=make(t);
  const mock=()=>({videos:{async insert(req){
    for await(const chunk of req.media.body)assert.ok(chunk.length);
    throw Error('simulated timeout');
  }}});
  await assert.rejects(publish(f.root,env,mock),/simulated timeout/);
  await assert.rejects(publish(f.root,env,mock),/ENOENT/);
  assert.deepEqual(JSON.parse(fs.readFileSync(f.stateFile)),f.state);
});

test('Broken files, approvals or mismatched subtitles never reach the client',async t=>{
  for(const name of ['short.mp4','cover.jpg','short.srt','review.json','state.json']){
    const f=make(t);
    if(name==='state.json')fs.appendFileSync(f.stateFile,' ');
    else fs.writeFileSync(f.file(name),'tampered');
    if(name==='short.srt'){f.report.hashes[name]=digest('tampered');f.save();}
    let called=false;
    await assert.rejects(publish(f.root,env,()=>{called=true;}));
    assert.equal(called,false);
  }
});

test('Every quality threshold and freshness check is enforced before publication',async t=>{
  for(const change of [
    r=>delete r.closing,r=>r.version=4,r=>r.closing.answer=r.shots[3].line,
    r=>r.shots[5].visual='eye',r=>r.closing.ref=1,r=>r.measurements.ending_audio.last_word_match=.3,
    r=>r.measurements.ending_audio.hold_seconds=.2,r=>r.measurements.visual_match[5][2]=.19,
    r=>r.category='other',r=>r.requires_editor=true,r=>delete r.requires_editor,r=>r.verified-=4000,r=>r.verified+=100,r=>r.writer=r.reviewer,
    r=>r.run='old',r=>r.ref='refs/heads/test',r=>r.commit='bad',r=>r.mode='preview',
    r=>r.shots[1].media.id=1,r=>r.shots[2].start+=.2,r=>r.references.pop(),
    r=>r.shots[1].ref=40,r=>r.shots[3].line='English',r=>r.shots[1].line=r.shots[0].line,
    r=>r.measurements.frames--,r=>r.measurements.voice_match[3]=.5,
    r=>r.measurements.visual_match[2][1]=.19,r=>r.measurements.lufs=-35,
    r=>r.measurements.true_peak_db=0,r=>r.measurements.pictures.line2.motion=0,
    r=>r.measurements.pictures.line3.contrast=0,r=>r.shots.pop()
  ]){
    const f=make(t);
    change(f.report);f.save();
    let called=false;
    await assert.rejects(publish(f.root,env,()=>{called=true;}));
    assert.equal(called,false,String(change));
    assert.deepEqual(JSON.parse(fs.readFileSync(f.stateFile)),f.state);
  }
});

test('A repeated title, source, clip or run is blocked even with current state hash',t=>{
  for(const init of [
    (s,r)=>s.usedTitles.push(r.title),(s,r)=>s.sourceDigests=[r.references[0].digest],
    (s,r)=>s.mediaIds=[r.shots[0].media.id],(s,r)=>s.recentRuns.push({run:r.run})
  ]){
    const f=make(t);
    init(f.state,f.report);
    const str=JSON.stringify(f.state);
    fs.writeFileSync(f.stateFile,str);
    f.report.state=digest(str);
    f.save();
    assert.throws(()=>validate(f.dir,f.stateFile,env));
  }
});
