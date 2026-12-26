'use strict';
// Read-only CI exercise. Two local git repositories, no API or network remote.
// Nothing in the source checkout, proof bundle or channel history is modified.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const {execFileSync}=require('node:child_process');
const {hash,validate,body}=require('./release.js');
const {check,submit}=require('./ship.js');

async function exercise(folder,stateFile,settings,nextFile){
  assert.ok(!Object.keys(settings).some(k=>k.startsWith('YT_')));
  const {report,state}=validate(folder,stateFile,settings);
  assert.equal(report.mode,'rehearsal');
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'daily-test-'));
  try {
    const checkout=path.join(temp,'sandbox');
    const origin=path.join(temp,'origin.git');
    fs.mkdirSync(checkout);
    const git=(...args)=>execFileSync('git',args,{cwd:checkout,encoding:'utf8',stdio:'pipe'}).trim();
    const previous=path.join(checkout,'state.json');
    fs.copyFileSync(stateFile,previous);
    git('init','--bare','--initial-branch=main',origin);
    git('init','--initial-branch=main');
    git('remote','add','origin',origin);
    git('add','state.json');
    git('-c','user.email=offline@example.invalid','-c','user.name=offline','commit','-m','Private simulation');
    git('push','origin','main');
    const repo='mastanytofficial-byte/telugu-shorts';
    const env={GITHUB_RUN_ATTEMPT:'1',GITHUB_EVENT_NAME:'schedule',GITHUB_RUN_ID:settings.GITHUB_RUN_ID,
      GITHUB_REPOSITORY:repo,GITHUB_REF:'refs/heads/main',GITHUB_SHA:git('rev-parse','HEAD'),
      GITHUB_WORKFLOW_REF:repo+'/.github/workflows/daily-video.yml@refs/heads/main'};
    const stored=path.join(checkout,'work','verified');
    fs.cpSync(folder,stored,{recursive:true});
    const review=path.join(stored,'review.json');
    const mockReport={...report,ref:env.GITHUB_REF,mode:'scheduled',commit:env.GITHUB_SHA};
    fs.writeFileSync(review,JSON.stringify(mockReport));
    env.REVIEW_DIGEST=check(checkout,env);
    let inserts=0;
    const mockId='mock'+settings.GITHUB_RUN_ID;
    const client=()=>({videos:{insert:async(req,options)=>{
      assert.equal(++inserts,1);
      const pending='main:daily-pending/'+report.run+'.json';
      const record=JSON.parse(git('--git-dir='+origin,'show',pending));
      assert.equal(record.movie,report.hashes['short.mp4']);
      assert.deepEqual(req.requestBody,body(report));
      assert.equal(options.retry,false);
      let size=0;
      for await(const chunk of req.media.body)size+=chunk.length;
      assert.equal(size,fs.statSync(path.join(folder,'short.mp4')).size);
      return {data:{id:mockId}};
    }},thumbnails:{set:async req=>{for await(const chunk of req.media.body)assert.ok(chunk.length);}}});
    fs.writeFileSync(review,JSON.stringify({...mockReport,requires_editor:true}));
    await assert.rejects(submit(checkout,env,client));
    fs.writeFileSync(review,JSON.stringify(mockReport));
    assert.equal(inserts,0);
    await submit(checkout,env,client);
    await assert.rejects(submit(checkout,env,client));
    assert.equal(inserts,1);
    const next=JSON.parse(git('--git-dir='+origin,'show','main:state.json'));
    assert.equal(next.runCount,state.runCount+1);
    assert.equal(next.recentRuns.at(-1).videoId,mockId);
    assert.equal(git('--git-dir='+origin,'ls-tree','--name-only','main','daily-pending'),'');
    assert.equal(hash(stateFile),report.state);
    if(nextFile){
      // Both dry runs share a workflow ID. The simulated past record must
      // have a distinct ID to model a subsequent scheduled workflow.
      next.recentRuns.at(-1).run='simulation-'+settings.GITHUB_RUN_ID;
      fs.writeFileSync(nextFile,JSON.stringify(next,null,2),{flag:'wx'});
    }
    console.log('OFFLINE PASS',report.topic,report.seconds,'seconds. Exactly one mock insert. Replay rejected. History advanced in sandbox.');
  } finally {
    fs.rmSync(temp,{recursive:true,force:true});
  }
}
if(require.main===module)exercise(process.argv[2],process.argv[3],process.env,process.argv[4]).catch(e=>{
  console.error('Simulation failed',e.stack?.slice(0,800));
  process.exitCode=1;
});
