'use strict';
// Only this entry point constructs a YouTube client. No generation or fallback.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {setTimeout:sleep}=require('node:timers/promises');
const {publish,validate,validContext,body,hash,thumbnail}=require('./release.js');
const {rejectPending,reservation}=require('./guard.js');
const root=path.join(__dirname,'..');

function check(root,env) {
  assert.ok(validContext(env),'Expected main daily workflow on first attempt');
  const folder=path.join(root,'work','verified');
  const {report,state}=validate(folder,path.join(root,'state.json'),env);
  assert.equal(report.mode,'scheduled');
  rejectPending(root,report);
  body(report);
  // Check the state schema before submitting anything.
  require('./release.js').history(state,report,'preflight');
  return hash(path.join(folder,'review.json'));
}

function journal(root,env) {
  const config={PATH:process.env.PATH,HOME:process.env.HOME,GIT_TERMINAL_PROMPT:'0'};
  if(env.GITHUB_TOKEN){
    config.GIT_CONFIG_COUNT='1';
    config.GIT_CONFIG_KEY_0='http.https://github.com/.extraheader';
    config.GIT_CONFIG_VALUE_0='AUTHORIZATION: basic '+Buffer.from('x-access-token:'+env.GITHUB_TOKEN).toString('base64');
  }
  const git=(...args)=>execFileSync('git',args,{cwd:root,env:config,encoding:'utf8',stdio:'pipe'}).trim();
  let marker;
  const fetch=()=>git('fetch','--no-tags','origin','refs/heads/main:refs/remotes/origin/main');
  const push=()=>git('push','origin','HEAD:refs/heads/main');
  const commit=(files,message)=>{
    git('add','--',...files);
    git('-c','user.name=github-actions[bot]','-c','user.email=github-actions[bot]@users.noreply.github.com',
        'commit','-m',message+' [skip ci]','--',...files);
  };
  return {
    reserve(report){
      fetch();
      assert.equal(git('rev-parse','HEAD'),env.GITHUB_SHA);
      assert.equal(git('rev-parse','origin/main'),env.GITHUB_SHA,'Newer channel state or code exists');
      assert.equal(git('status','--porcelain','--untracked-files=no'),'');
      const item=reservation(root,report);
      marker=path.relative(root,item.path);
      fs.mkdirSync(path.dirname(item.path),{recursive:true});
      fs.writeFileSync(item.path,JSON.stringify(item.record,null,2)+'\n',{flag:'wx'});
      commit([marker],'Reserve checked short for run '+report.run);
      push(); // Any uncertainty here prevents the external write.
    },
    async finish(id){
      assert.ok(marker);
      fs.unlinkSync(path.join(root,marker));
      commit([marker,'state.json'],'Record confirmed YouTube upload '+id);
      for(let i=0;i<4;i++){
        try{
          if(i){
            fetch();
            // A lost response may follow a successful push. Never re-send video.
            if(git('rev-list','--count','origin/main..HEAD')==='0')return;
            git('-c','user.name=github-actions[bot]','-c','user.email=github-actions[bot]@users.noreply.github.com',
                'rebase','origin/main');
          }
          push();
          return;
        }catch{
          if(i===3)throw Error('State commit failed');
          await sleep((i+1)*1500);
        }
      }
    }
  };
}

async function submit(root,env,getClient){
  assert.equal(check(root,env),env.REVIEW_DIGEST);
  const log=journal(root,env);
  const receipt=await publish(root,env,getClient,log.reserve);
  await log.finish(receipt.id);
  console.log('Saved history for',receipt.id);
  await thumbnail(receipt);
  return receipt.id;
}

async function client(){
  const {google}=require('googleapis');
  const env=process.env;
  for(const name of ['YT_CLIENT_ID','YT_CLIENT_SECRET','YT_REFRESH_TOKEN','GITHUB_TOKEN']){
    assert.ok(env[name]?.trim(),'Missing publishing credential');
  }
  const auth=new google.auth.OAuth2(env.YT_CLIENT_ID.trim(),env.YT_CLIENT_SECRET.trim());
  auth.setCredentials({refresh_token:env.YT_REFRESH_TOKEN.trim()});
  const token=await auth.getAccessToken();
  assert.ok(token.token,'YouTube credentials unavailable');
  return google.youtube({version:'v3',auth});
}

async function main(){
  const env=process.env;
  if(process.argv[2]==='check'){
    const digest=check(root,env);
    fs.appendFileSync(env.GITHUB_OUTPUT,'digest='+digest+'\n');
  }else if(process.argv[2]==='submit'){
    const id=await submit(root,env,client);
    fs.appendFileSync(env.GITHUB_STEP_SUMMARY,'Confirmed YouTube upload [watch short](https://youtu.be/'+id+')\n');
  }else throw Error('Unexpected command');
}
if(require.main===module)main().catch(err=>{
  // Never log API bodies, token headers or subprocess arguments.
  console.error('Release stopped.',err.name,Number.isInteger(err.code)?err.code:'',
    err.name==='AssertionError'?err.message.slice(0,150):'');
  if(fs.existsSync(path.join(root,'daily-pending',process.env.GITHUB_RUN_ID+'.json')) ||
     fs.existsSync(path.join(root,'work','verified','submitted.json'))){
    console.error('Check YouTube and the reservation for this run before reconciling. Do not retry the upload.');
  }
  process.exitCode=1;
});
module.exports={check,submit};
