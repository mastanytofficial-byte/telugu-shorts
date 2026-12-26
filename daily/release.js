'use strict';

const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const assert = require('node:assert/strict');
const {verifyAudit,rejectPending} = require('./guard.js');
const categories = {
  mindblowing:'amazingfacts', psychology:'psychologyfacts', earth_space:'spacefacts', animal:'animalfacts',
  money:'moneyfacts', history:'historyfacts', human_body:'humanbodyfacts', technology:'techfacts',
  food:'foodfacts', ocean:'oceanfacts'
};
function hash(file) {
  return createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}
function validContext(env) {
  return env.GITHUB_RUN_ATTEMPT==='1' && env.GITHUB_REF === 'refs/heads/main' && env.GITHUB_REPOSITORY === 'mastanytofficial-byte/telugu-shorts'
    && ['schedule','workflow_dispatch'].includes(env.GITHUB_EVENT_NAME)
    && env.GITHUB_WORKFLOW_REF === env.GITHUB_REPOSITORY+'/.github/workflows/daily-video.yml@refs/heads/main'
    && /^\d+$/.test(env.GITHUB_RUN_ID) && /^[0-9a-f]{40}$/.test(env.GITHUB_SHA);
}
function stamp(seconds) {
  return new Date(Math.round(seconds*1000)).toISOString().slice(11,23).replace('.',',');
}
function validate(folder,stateFile,env,now=Date.now()) {
  const file=name=>path.join(folder,name);
  const report=JSON.parse(fs.readFileSync(file('review.json'),'utf8'));
  const state=JSON.parse(fs.readFileSync(stateFile,'utf8'));
  if(report.mode==='preview')assert.equal(report.version,5);
  else {
    assert.ok(['scheduled','rehearsal'].includes(report.mode));
    verifyAudit(report,state);
  }
  assert.ok(Number.isSafeInteger(state.runCount) && state.runCount>=0);
  assert.ok(Number.isSafeInteger(report.verified));
  assert.equal(report.ref,env.GITHUB_REF);
  assert.equal(report.run,env.GITHUB_RUN_ID);
  assert.equal(report.commit,env.GITHUB_SHA);
  assert.equal(report.state,hash(stateFile));
  assert.ok(now/1000>=report.verified && now/1000-report.verified<=3600,'Stale review');
  assert.ok(Object.hasOwn(categories,report.category));
  assert.equal(report.title,report.shots[0].line);
  assert.ok(report.writer && report.reviewer && report.writer!==report.reviewer);
  assert.ok(!state.usedTitles.includes(report.title));
  assert.ok(!state.recentRuns.some(x=>x.run===report.run));
  assert.match(report.source,/^https:\/\/[a-z0-9.-]+\/[A-Za-z0-9._%/()-]+$/);
  assert.equal(report.shots.length,6);
  assert.equal(new Set(report.shots.map(s=>s.line)).size,6);
  assert.equal(new Set(report.shots.map(s=>s.media.id)).size,6);
  const refs=new Set(report.references.map(r=>r.index));
  assert.ok(refs.size>=2 && refs.size===report.references.length);
  assert.equal(new Set(report.shots.map(s=>s.ref)).size,refs.size);
  for (const ref of report.references) {
    assert.match(ref.digest,/^[0-9a-f]{64}$/);
    assert.ok(!(state.sourceDigests||[]).includes(ref.digest));
  }
  assert.equal(new Set(report.references.map(r=>r.digest)).size,refs.size);
  const m=report.measurements;
  assert.equal(m.visual_match.length,6);
  assert.equal(m.voice_match.length,6);
  const last=report.shots.at(-1);
  assert.deepEqual(report.closing,{question:report.title,answer:last.line,visual:last.visual,ref:last.ref});
  assert.match(last.line,/[.!]$/u);
  assert.ok(last.line.split(' ').length>=3);
  assert.ok(m.ending_audio.last_word_match>=.8 && m.ending_audio.last_word_match<=1);
  assert.ok(m.ending_audio.hold_seconds>=.60 && m.ending_audio.hold_seconds<=1.02);
  assert.ok(m.visual_match[5].length===3 && m.visual_match[5].every(x=>x>=.21));
  assert.ok(m.lufs>=-20 && m.lufs<=-13 && m.true_peak_db>=-25 && m.true_peak_db<=-.5);
  assert.ok(report.seconds>=11 && report.seconds<=28 && Number.isSafeInteger(m.frames) && Math.abs(report.seconds*25-m.frames)<1e-6);
  let at=0, captions='';
  for (const [i,s] of report.shots.entries()) {
    assert.ok(report.references.some(r=>r.index===s.ref));
    assert.ok(Number.isSafeInteger(s.media.id) && !state.mediaIds?.includes(s.media.id));
    assert.match(s.media.url,/^https:\/\/www\.pexels\.com\/video\//);
    assert.match(s.line,/^[ఀ-౿\u200c\u200d ,]+[.?!]$/u);
    assert.equal(s.start,at);
    assert.ok(s.end-s.start>=.7 && s.end-s.start<5.2);
    if(!i) assert.ok(s.end<=2.56 && s.line.endsWith('?'));
    const picture=m.pictures['line'+(i+1)];
    assert.ok(picture.contrast>=5 && picture.motion>=.45);
    const matches=m.visual_match[i];
    assert.ok(matches.length===3 && matches[1]>=.21 && matches.every(x=>x>=.18)
      && matches.filter(x=>x>=.21).length>=2);
    assert.ok(m.voice_match[i]>=.80 && m.voice_match[i]<=1);
    captions+=(i+1)+'\n'+stamp(s.start)+' --> '+stamp(s.end)+'\n'+s.line+'\n\n';
    at=s.end;
  }
  assert.equal(report.seconds,at);
  for (const name of ['short.mp4','short.srt','cover.jpg']) {
    assert.ok(fs.statSync(file(name)).size>0);
    assert.equal(report.hashes[name],hash(file(name)),'File changed since review');
  }
  assert.equal(captions,fs.readFileSync(file('short.srt'),'utf8'));
  return {report,state};
}
function history(state,report,id) {
  assert.match(id,/^[A-Za-z0-9_-]{1,64}$/);
  const {title,category,topic,source,run,voice}=report;
  const script=report.shots.map(s=>s.line).join(' ');
  const record={videoId:id,title,category,script,topic,source,run,voice,date:new Date().toISOString(),
    commit:report.commit,movie:report.hashes['short.mp4'],seconds:report.seconds,
    speechMatch:report.audit.speech.overall,ending:report.measurements.ending_audio};
  const usedTopics={...state.usedTopics,[category]:[...(state.usedTopics[category]||[]),topic].slice(-15)};
  const facts=state.discoveredFacts||{};
  return {...state,runCount:state.runCount+1,lastDate:record.date,usedTopics,
    usedTitles:[...state.usedTitles,title].slice(-50),
    recentRuns:[...state.recentRuns,record].slice(-10),
    discoveredFacts:{...facts,[category]:[...(facts[category]||[]),script]},
    mediaIds:[...(state.mediaIds||[]),...report.shots.map(s=>s.media.id)].slice(-480),
    sourceDigests:[...new Set([...(state.sourceDigests||[]),...report.references.map(r=>r.digest)])]};
}

function body(report) {
  const {title,category,source}=report;
  const tag=categories[category];
  const credits=report.shots.map(s=>String(s.media.by).replace(/[<>\r\n]/g,'').slice(0,85)+' · '+s.media.url);
  const description=[title,'ఆధారం',source,'దృశ్యాలు · Pexels',...credits,
    '#shorts #telugufacts #'+tag].join('\n');
  assert.ok(description.length<4900);
  return {snippet:{title,description,tags:['telugu','shorts','amazing facts','telugu facts',tag],
      categoryId:'27',defaultLanguage:'te',defaultAudioLanguage:'te'},
    status:{privacyStatus:'public',selfDeclaredMadeForKids:false,containsSyntheticMedia:true}};
}

async function publish(root,env,getClient,reserve) {
  assert.ok(validContext(env),'Publication is only available in the main daily workflow');
  const folder=path.join(root,'work','verified'), stateFile=path.join(root,'state.json');
  assert.match(env.REVIEW_DIGEST,/^[a-f0-9]{64}$/);
  assert.equal(hash(path.join(folder,'review.json')),env.REVIEW_DIGEST,'Review changed between jobs');
  const {report,state}=validate(folder,stateFile,env);
  rejectPending(root,report);
  assert.equal(report.mode,'scheduled');
  assert.notEqual(report.writer,'editorial-te');
  assert.equal(report.requires_editor,false,'Awaiting Telugu and picture review');
  const requestBody=body(report);
  const youtube=await getClient();
  await reserve(report);
  // Recheck the same bytes immediately after the durable reservation.
  assert.equal(hash(path.join(folder,'review.json')),env.REVIEW_DIGEST);
  validate(folder,stateFile,env);
  // Consume this release before the one external write. Never retry an ambiguous upload.
  fs.renameSync(path.join(folder,'review.json'),path.join(folder,'submitted.json'));
  const {data}=await youtube.videos.insert({part:['snippet','status'],requestBody,
    media:{body:fs.createReadStream(path.join(folder,'short.mp4'))}},{retry:false});
  const next=history(state,report,data.id);
  fs.writeFileSync(stateFile+'.next',JSON.stringify(next,null,2));
  fs.renameSync(stateFile+'.next',stateFile);
  console.log('YouTube returned ID',data.id);
  return {id:data.id,youtube,folder};
}

async function thumbnail({id,youtube,folder}) {
  try {
    await youtube.thumbnails.set({videoId:id,media:{body:fs.createReadStream(path.join(folder,'cover.jpg'))}});
  } catch (_) {console.warn('Custom thumbnail unavailable. Upload already recorded.');}
}

module.exports={thumbnail,hash,publish,validate,history,validContext,body};
