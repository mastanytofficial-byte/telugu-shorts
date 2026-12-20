'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const quality = require('./preview-quality.js');

test('Markdown headings do not leak SUBJECT or KEYWORDS into SCENES', () => {
  const reply = '**SUBJECT**\n1. shirt\n**KEYWORDS**\n1. price tag\n2. store\n**SCENES**\n1. shirt with tag\n2. shopper compares prices';
  assert.deepEqual(quality.section(reply,'SCENES:',2),['shirt with tag','shopper compares prices']);
  assert.deepEqual(quality.section(reply,'KEYWORDS:',2),['price tag','store']);
  assert.throws(()=>quality.section(reply,'KEYWORDS:',3));
  assert.throws(()=>quality.section(reply,'ABSENT:',1));
});

test('Follow and subscribe both get the full closing audio duration', () => {
  for(const end of ['ఇలాంటి మరిన్ని amazing facts కోసం మన ఛానల్ ని ఫాలో చేయండి!',
                    'ఇలాంటి మరిన్ని విశేషాల కోసం సబ్‌స్క్రైబ్ చేయండి!']){
    const times=[5,7,3.32], captions=['a','b',end];
    assert.equal(quality.takeClosing(captions,times),3.32);
    assert.deepEqual(captions,['a','b']);
    assert.deepEqual(times,[5,10.32]);
  }
  assert.throws(()=>quality.takeClosing(['a','b'],[1,1]));
});

test('Keep the query clean and bound history even after 200 uploads',()=>{
  const outline='**హుక్:** ధర ఎంత?\nవివరణ: '+'ఉదాహరణ '.repeat(400);
  assert.equal(quality.hook(outline),'ధర ఎంత');
  assert.ok(quality.history(Array(200).fill(outline)).length<610);
});

test('Block board game and food delivery clips, preserve order on ties',()=>{
  const batch=[{id:1,url:'https://example.org/tabletop-board-game/'},
               {id:2,url:'https://example.org/food-delivery/'},
               {id:3,alt:'Shopping for shirts with a price tag'}];
  assert.deepEqual(quality.relevant(batch,'psychology experiment tabletop',new Set()),[]);
  assert.deepEqual(quality.relevant(batch,'shirt price tag',new Set()),[batch[2]]);
  assert.deepEqual(quality.relevant(batch,'shirt price tag',new Set([3])),[]);
});

test('Classify both JSON errors but do not retry unrelated 400s',()=>{
  assert.ok(quality.jsonIssue(400,'Failed to generate JSON'));
  assert.ok(quality.jsonIssue(400,'Failed to validate JSON'));
  assert.equal(quality.jsonIssue(400,'invalid model'),false);
});

test('Narration guard accepts a short connected script after a JSON failure',async t=>{
  const beats = {
    hook:'ఈ షర్టుకి ఇంత డబ్బు ఇవ్వడం సరైనదే అనిపిస్తోందా',
    buildup:'దాని పక్కనే పాత ధర కూడా రాసి ఉందనుకోండి',
    reveal:'ఇప్పుడు అదే షర్టు చవకగా అనిపించవచ్చు',
    detail:'మనం ముందు చూసిన ధరతో ఇప్పటి ధరను పోల్చి చూస్తాం',
    twist:'కొనే వస్తువులో మాత్రం ఎలాంటి తేడా ఉండదు',
    ending:'అయినా పాత ధర మన అంచనాను ప్రభావితం చేయవచ్చు'
  };
  const old=global.fetch;
  t.after(()=>{global.fetch=old;});
  const models=[];
  global.fetch=async (url,opts)=>{
    const body=JSON.parse(opts.body);
    models.push(body.model);
    if(models.length===1)return Response.json({error:{message:'Failed to generate JSON'}},{status:400});
    return Response.json({choices:[{message:{content:JSON.stringify(beats)}}]});
  };
  require('./narration_quality_guard_v14.js');
  const source=Object.values(beats).join(' ');
  const response=await fetch('https://api.groq.com/openai/v1/chat/completions',{
    method:'POST',body:JSON.stringify({messages:[{role:'user',content:'VERIFIED FACT — ACCURACY GROUNDING:\n'+source}]})
  });
  assert.equal(models.length,2);
  assert.notEqual(models[0],models[1]);
  const text=(await response.json()).choices[0].message.content;
  assert.ok(text.includes(beats.reveal));
  assert.ok(text.split(/\s+/).length<85);
});
