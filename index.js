'use strict';
// Both the rehearsal and the scheduled workflow run the same producer.
// Upload is a separate step. It receives no text, speech, or footage API keys.
const {execFileSync}=require('node:child_process');
const path=require('node:path');
const release=require('./daily/release.js');
function client(){
  const {google}=require('googleapis');
  const get=name=>{
    const value=process.env[name]?.trim();
    if(!value)throw new Error('Missing '+name);
    return value;
  };
  const auth=new google.auth.OAuth2(get('YT_CLIENT_ID'),get('YT_CLIENT_SECRET'));
  auth.setCredentials({refresh_token:get('YT_REFRESH_TOKEN')});
  return google.youtube({version:'v3',auth});
}
async function run(args=process.argv.slice(2)) {
  const env=process.env;
  if(args.length===1 && args[0]==='--publish'){
    return release.publish(__dirname,env,client);
  }
  if(args.length && args[0]!=='--preview')throw new Error('Unknown mode');
  const preview=args[0]==='--preview';
  if(!preview && !release.validContext(env))throw new Error('Outside the daily workflow use --preview CATEGORY');
  const isolated={...env};
  for(const name of Object.keys(isolated)){
    if(name.startsWith('YT_') || name==='GITHUB_TOKEN')delete isolated[name];
  }
  execFileSync(path.join(__dirname,'.venv','bin','python'),['-u','daily/prepare.py',...args],
    {cwd:__dirname,stdio:'inherit',env:isolated});
  const state=path.join(__dirname,'state.json');
  const prefix=args.includes('--fresh')?'fresh-':'';
  const folders=preview?args.slice(1).filter(s=>s!=='--fresh').map(cat=>path.join(__dirname,'samples',prefix+cat)):[path.join(__dirname,'work','verified')];
  for (const folder of folders){
    const {report}=release.validate(folder,state,env);
    if(report.mode!==(preview?'preview':'scheduled'))throw new Error('Mismatched run type');
    release.body(report);
    console.log('Verified the final output',report.category,report.seconds+'s');
  }
}
function entry(){
  run().catch(e=>{
    // A failed Google API client may attach request credentials to the original exception.
    console.error('Stopped without retrying the upload.',e.name,e.code||'',e.name==='AssertionError'?e.message.slice(0,140):'');
    process.exitCode=1;
  });
}
if(require.main===module)entry();
module.exports={run,entry};
