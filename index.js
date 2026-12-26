'use strict';
// Test-branch entry point. Run the daily producer without a YouTube client.
const {execFileSync}=require('node:child_process');
const path=require('node:path');
const release=require('./daily/release.js');
async function run(args=process.argv.slice(2)) {
  const env=process.env;
  if(args[0]!=='--preview'||args.length<2)throw new Error('Unknown mode. Use --preview CATEGORY');
  const isolated={...env};
  for(const name of Object.keys(isolated)){
    if(name.startsWith('YT_') || name==='GITHUB_TOKEN')delete isolated[name];
  }
  execFileSync(path.join(__dirname,'.venv','bin','python'),['-u','daily/prepare.py',...args],
    {cwd:__dirname,stdio:'inherit',env:isolated});
  const state=path.join(__dirname,'state.json');
  const prefix=args.includes('--fresh')?'fresh-':'';
  const folders=args.slice(1).filter(s=>s!=='--fresh').map(cat=>path.join(__dirname,'samples',prefix+cat));
  for (const folder of folders){
    const {report}=release.validate(folder,state,env);
    if(report.mode!=='preview')throw new Error('Mismatched run type');
    release.body(report);
    console.log('Verified the final output',report.category,report.seconds+'s');
  }
}
function entry(){
  run().catch(e=>{
    // Avoid logging requests that might include credentials.
    console.error('Preview stopped.',e.name,e.code||'',e.name==='AssertionError'?e.message.slice(0,140):'');
    process.exitCode=1;
  });
}
if(require.main===module)entry();
module.exports={run,entry};
