'use strict';
// Offline delivery rehearsal only. No credentials, network client or disk writes.
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const assert = require('node:assert/strict');
const {hash} = require('../daily/release.js');
const index = require('./catalogue.json');
const root = path.join(__dirname,'..');
const read = file => JSON.parse(fs.readFileSync(file,'utf8'));
const names = Object.keys(index);

function story(name) {
  assert.ok(Object.hasOwn(index,name));
  const file = path.join(__dirname,'episodes',name+'.json');
  assert.equal(hash(file),index[name].definition,'Review changed episode text and sources');
  return read(file);
}
const key = str => str.normalize('NFC').toLowerCase().replace(/[^\p{L}\p{N}\p{M}]+/gu,'');
function fresh(s,state) {
  assert.ok(Array.isArray(state.usedTitles) && Array.isArray(state.recentRuns));
  assert.ok(state.usedTopics && Number.isSafeInteger(state.runCount));
  return !(state.studioIds||[]).includes(s.id) &&
    !state.usedTitles.some(t=>key(t)===key(s.title)) &&
    !Object.values(state.usedTopics).flat().some(t=>key(t)===key(s.topic)) &&
    !state.recentRuns.some(r=>r.source===s.source || key(r.topic||'')===key(s.topic)
        || key(r.title||'')===key(s.title));
}
function next(state) {
  if (state.pendingStudio) return null;
  return names.find(n=>fresh(story(n),state)) || null;
}
function evidence(name,r,env) {
  const s=story(name);
  assert.equal(r.mode,'preview');
  assert.equal(r.name,name);
  assert.equal(r.edition,1);
  assert.equal(r.script,index[name].script);
  assert.equal(r.title,s.title);
  assert.equal(r.commit,env.GITHUB_SHA||'local');
  assert.equal(r.run,env.GITHUB_RUN_ID||'local');
  assert.deepEqual(r.sources,[s.source,s.extra]);
  for (const url of r.sources) assert.equal(new URL(url).protocol,'https:');
  assert.ok(r.seconds>=90 && r.seconds<180);
  assert.ok(Number.isInteger(r.frames) && r.frames===Math.round(r.seconds*24));
  assert.equal(r.voice.length,s.beats.length);
  assert.equal(r.captions.length,s.beats.length+1);
  assert.ok([...r.voice,...r.captions,r.ending.last_word_match].every(
    v=>Number.isFinite(v) && v>=.90 && v<=1));
  assert.ok(r.ending.hold_seconds>=.60 && r.ending.hold_seconds<=1.02);
  return s;
}
function validate(name,state,env=process.env) {
  assert.ok(Object.hasOwn(index,name));
  const folder=path.join(root,'work','preview',name);
  const r=read(path.join(folder,'review.json'));
  const s=evidence(name,r,env);
  assert.ok(!state.pendingStudio && fresh(s,state),'Pending or repeated episode');
  for (const file of ['short.mp4','short.srt','cover.jpg']) {
    assert.equal(hash(path.join(folder,file)),r.files[file],'File changed after verification');
  }
  assert.ok(!state.recentRuns.some(q=>q.movie===r.files['short.mp4']));
  return {r,s,folder};
}
function request(s) {
  const description=[s.title,'ఆధారాలు',s.source,s.extra,
    'దృశ్యాలు · Factverse 3D','#shorts #telugufacts #amazingfacts'].join('\n');
  assert.ok(s.title.length<=100 && description.length<=4800);
  return {snippet:{title:s.title,description,categoryId:'27',defaultLanguage:'te',
      defaultAudioLanguage:'te',tags:['shorts','telugu facts','amazing facts','3d animation']},
    status:{privacyStatus:'private',containsSyntheticMedia:true}};
}

async function rehearse(name,state,interrupt=false) {
  const {r,s,folder}=validate(name,state);
  // The only receiver is this local in-memory double. Read the full stream,
  // including the very last bytes, and simulate the response or an interruption.
  const simulated = {videos:{async insert({part,requestBody,media},options) {
    assert.deepEqual(part,['snippet','status']);
    assert.equal(options.retry,false);
    assert.equal(requestBody.snippet.title,s.title);
    assert.equal(requestBody.status.privacyStatus,'private');
    const hasher=createHash('sha256');
    for await (const buf of media.body) hasher.update(buf);
    assert.equal(hasher.digest('hex'),r.files['short.mp4']);
    if (interrupt) throw new Error('Unknown result');
    return {data:{id:'dry-run-'+s.id}};
  }}};
  state.pendingStudio=s.id;
  const {data}=await simulated.videos.insert({part:['snippet','status'],requestBody:request(s),
    media:{body:fs.createReadStream(path.join(folder,'short.mp4'))}},{retry:false});
  assert.equal(data.id,'dry-run-'+name);
  state.studioIds=[...(state.studioIds||[]),s.id];
  state.runCount++;
  delete state.pendingStudio;
  return data.id;
}

async function test(name) {
  const file=path.join(root,'state.json');
  const original=hash(file);
  const state=read(file);
  const {r,s}=validate(name,state);
  const env=process.env;
  for (const patch of [{mode:'scheduled'},{commit:'stale'},{script:'bad'},{run:'old'},
    {sources:[]},{captions:r.captions.slice(1)},{voice:r.voice.map((v,i)=>i===3?0:v)},
    {ending:{...r.ending,hold_seconds:0}},{ending:{...r.ending,last_word_match:0}}]) {
    assert.throws(()=>evidence(name,{...r,...patch},env));
  }
  for (const patch of [{usedTitles:[s.title]},{usedTopics:{technology:[s.topic]}},
     {recentRuns:[{source:s.source}]},{studioIds:[name]}]) assert.ok(!fresh(s,{...state,...patch}));
  const interrupted=read(file);
  await assert.rejects(rehearse(name,interrupted,true),/Unknown result/);
  assert.equal(next(interrupted),null);
  await assert.rejects(rehearse(name,interrupted),/Pending/);
  assert.equal(await rehearse(name,state),'dry-run-'+name);
  await assert.rejects(rehearse(name,state),/repeated/);
  assert.equal(next({...state,studioIds:names}),null);
  assert.equal(hash(file),original);
  console.log('Offline rehearsal passed for',name,'including duplicates, interruption and exhaustion');
}

if (require.main===module) (async()=>{
  const args=process.argv.slice(2);
  if (args[0]==='--next') {
    console.log(next(read(path.join(root,'state.json')))||'skip');
    return;
  }
  for (const name of args.length?args:names) await test(name);
})().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={story,validate,next,rehearse};
