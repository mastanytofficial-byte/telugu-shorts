'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const authors = new Map([
  ['source-bound-te', 'source-rules-v6'],
  ['live-fields-te', 'range-and-unit-check'],
  ['reviewed-phrases-te', 'openai/gpt-oss-120b'],
  ['openai/gpt-oss-120b', 'openai/gpt-oss-20b']
]);
const origins = new Set([
  'www.usgs.gov','en.wikipedia.org','science.nasa.gov','content.ces.ncsu.edu','www.bep.gov',
  'www.nei.nih.gov','www.nist.gov','ag.purdue.edu','oceanservice.noaa.gov','scijinks.gov',
  'www.nhlbi.nih.gov','www.nigms.nih.gov','www.nidcd.nih.gov','animals.sandiegozoo.org','www.fisheries.noaa.gov','www.federalreserve.gov'
]);

function verifyAudit(r,state) {
  assert.equal(r.version,6);
  assert.equal(r.requires_editor,false);
  assert.ok(authors.has(r.writer));
  assert.equal(r.reviewer,authors.get(r.writer));
  assert.ok(origins.has(new URL(r.source).hostname));
  assert.ok(typeof r.topic==='string' && r.topic.trim());
  assert.ok(!Object.values(state.usedTopics).flat().includes(r.topic));
  assert.ok(!state.recentRuns.some(x=>x.source===r.source||x.topic===r.topic));
  const last=r.shots[5];
  const quoted=x=>typeof x==='string' && x.trim().split(/\s+/).length>=2 && last.line.includes(x);
  if (r.writer==='live-fields-te') {
    assert.ok(r.records.length===2 && r.records.every(x=>typeof x==='string'&&x.length));
  } else if (r.writer!=='source-bound-te') {
    assert.equal(r.planned,r.writer==='reviewed-phrases-te');
    assert.ok(quoted(r.answer));
    assert.ok(r.translation.length===6 && r.translation.every(x=>typeof x==='string'&&x.trim().split(/\s+/).length>=2));
    assert.ok(r.focus && r.focus===last.focus && last.visual.toLowerCase().split(' ').includes(r.focus));
  }
  const {speech,captions,editor}=r.audit;
  const score=(x,min)=>Number.isFinite(x)&&x>=min&&x<=1;
  assert.ok(captions.length===7 && captions.every(x=>score(x,.91)));
  assert.equal(speech.engine,'whisper-large-v3');
  assert.ok(score(speech.overall,.80) && score(speech.ending,.65));
  assert.ok(speech.lines.length===6 && speech.lines.every((x,i)=>score(x,i===5 ? .77 : .63)));
  assert.equal(editor.model,'qwen/qwen3.8-27b');
  assert.equal(editor.answer,last.line);
  for(const k of ['facts','natural_telugu','complete_answer','safe'])assert.equal(editor[k],true);
  assert.ok(editor.matches.length===6 && editor.matches.every(x=>x===true));
  assert.ok(editor.pictures.length===6 && editor.pictures.every(x=>typeof x==='string' && x.trim()));
}

// A runner can die after sending bytes but before receiving a YouTube ID.
// Quarantine that one story persistently. Other topics can still be scheduled.
function reservation(root,r) {
  assert.match(r.run,/^\d+$/);
  const {run,title,topic,source}=r;
  return {path:path.join(root,'daily-pending',run+'.json'),
    record:{run,title,topic,source,movie:r.hashes['short.mp4'],media:r.shots.map(s=>s.media.id),
            digests:r.references.map(item=>item.digest)}};
}
function rejectPending(root,r) {
  const dir=path.join(root,'daily-pending');
  if (!fs.existsSync(dir)) return;
  const {record}=reservation(root,r);
  for(const name of fs.readdirSync(dir).filter(n=>n.endsWith('.json'))) {
    const old=JSON.parse(fs.readFileSync(path.join(dir,name),'utf8'));
    for (const key of ['run','title','topic','source','movie'])assert.notEqual(old[key],record[key],'Unresolved upload');
    assert.ok(!old.digests.some(x=>record.digests.includes(x)) && !old.media.some(x=>record.media.includes(x)));
  }
}

module.exports={verifyAudit,reservation,rejectPending};
