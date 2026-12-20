// NARRATION_QUALITY_GUARD_V14 — authoritative final fact narration boundary.
const PREVIOUS = global.fetch;
const GUARD_MARKER = 'NARRATION_QUALITY_GUARD_V14';
const PRIMARY_MODEL = 'openai/gpt-oss-120b';
const FALLBACK_MODEL = 'openai/gpt-oss-20b';
if (!PREVIOUS || PREVIOUS.__NARRATION_QUALITY_GUARD_V14__) { module.exports = { enabled:true, marker:GUARD_MARKER, styleErrors:styleErrors, hasBareDigits:hasBareDigits, extractBareDigitNumbers:extractBareDigitNumbers, teluguTextContainsNumber:teluguTextContainsNumber, nums:nums, parseTeluguNumbers:parseTeluguNumbers }; return; }
function isGroq(url,options){return String(url).includes('api.groq.com/openai/v1/chat/completions')&&String(options?.method||'GET').toUpperCase()==='POST';}
function isNarrationPrompt(p){return /VERIFIED FACT\s*[—-]\s*ACCURACY GROUNDING:/i.test(String(p||''));}
function sourceFrom(p){const m='VERIFIED FACT — ACCURACY GROUNDING:',s=String(p||''),i=s.indexOf(m);if(i<0)return '';const a=i+m.length,b=s.indexOf('\n\nనీ ROLE:',a);return s.slice(a,b<0?s.length:b).trim();}
function clean(s){return String(s||'').replace(/\s+/g,' ').replace(/^["“”'`]+|["“”'`]+$/g,'').replace(/[.!?।]+$/g,'').trim();}
function words(s){return String(s||'').split(/\s+/).filter(Boolean).length;}
// Each JSON field must represent exactly one narration beat. Terminal punctuation is stripped before this
// check; punctuation anywhere else means the model produced multiple beats inside one field. A '.' sitting
// directly between two digits is a decimal point (e.g. "3.5"), not a beat break, and "..." is a suspense
// pause WITHIN one beat (retention pacing), not a beat break either — both are excluded.
function oneSentence(s){s=String(s||'').trim();if(!s)return false;const t=s.replace(/(\d)\.(\d)/g,'$1$2').replace(/\.{2,}|…/g,'');return !/[.!?।]/.test(t);}
function nums(s){return (String(s||'').match(/\b\d+(?:\.\d+)?\b/g)||[]).map(Number);}

// Deterministic Telugu number-word -> numeric value parser. grounded()'s
// number check below only ever looked at ASCII digits, but the guard now
// requires every number in the script to be spelled out in Telugu words —
// which made that check permanently blind to a script inventing or
// misremembering a number, as long as it spelled the wrong number out
// correctly. Real bug this exists to catch: a script stated the speed of
// light as "మూడు వందల తొంభై తొమ్మిది వేల ఏడు వందల తొంభై రెండు" (399,792)
// when the true value is 299,792 — and the figure wasn't even in that run's
// verified source at all (the model added it from general knowledge and
// misremembered it).
//
// Scope is DELIBERATELY narrow: only phrases with an explicit place-value
// marker (వందల/వేల/వెయ్యి/లక్ష/కోటి) are reported. A bare small number
// (1-99, no marker) is never reported — words like "ఒక"/"ఒకటి" (a/one),
// "రెండు" etc. are extremely common ordinary Telugu words outside numeric-
// fact contexts (indefinite articles, idioms like "ఒకటి రెండు రోజుల్లో" =
// "in a day or two"). Flagging every such word as "a number requiring
// grounding" would false-positive constantly and risk exactly the kind of
// hard-reject regression already hit once this session (run #285: a
// validator that fires too often burns the whole bounded retry budget). A
// fully marker-scaled phrase like "మూడు వందల ..." is essentially never
// accidental, so it's safe to treat as a real, confidently-parsed number.
const TELUGU_UNITS={'సున్నా':0,'ఒకటి':1,'ఒక':1,'రెండు':2,'మూడు':3,'నాలుగు':4,'ఐదు':5,'ఆరు':6,'ఏడు':7,'ఎనిమిది':8,'తొమ్మిది':9};
const TELUGU_TEENS={'పది':10,'పదకొండు':11,'పన్నెండు':12,'పదమూడు':13,'పద్నాలుగు':14,'పదిహేను':15,'పదిహేనూ':15,'పదహారు':16,'పదిహేడు':17,'పద్దెనిమిది':18,'పందొమ్మిది':19,'పంతొమ్మిది':19};
const TELUGU_TENS={'ఇరవై':20,'ముప్పై':30,'నలభై':40,'యాభై':50,'అరవై':60,'డెబ్బై':70,'ఎనభై':80,'తొంభై':90};
const HUNDRED_WORDS=new Set(['వందల','వందలు','వంద']);
const THOUSAND_MULT_WORDS=new Set(['వేల','వేలు']);
const LAKH_MULT_WORDS=new Set(['లక్షల','లక్షలు']);
const CRORE_MULT_WORDS=new Set(['కోట్ల','కోట్లు']);
const BARE_HUNDRED=new Set(['వంద']);
const BARE_THOUSAND=new Set(['వెయ్యి']);
const BARE_LAKH=new Set(['లక్ష']);
const BARE_CRORE=new Set(['కోటి']);
// Telugu case markers attach directly onto a word with no space (e.g.
// "1920లో" = "in 1920", spoken "...ఇరవైలో" — a real example seen in
// production). Without stripping these the trailing word of a phrase
// silently fails to match. Kept to a small set of common, unambiguous
// 2-character markers so an unrelated word can't coincidentally lose a
// syllable and match a number by accident.
const CASE_SUFFIXES=['లో','కి','కు','ని','గా','తో'];
function teluguDictHas(dict,w){return dict instanceof Set?dict.has(w):Object.prototype.hasOwnProperty.call(dict,w);}
function teluguResolve(token,dict){if(teluguDictHas(dict,token))return token;for(const suf of CASE_SUFFIXES){if(token.length>suf.length&&token.endsWith(suf)){const base=token.slice(0,-suf.length);if(teluguDictHas(dict,base))return base;}}return null;}
function teluguTokens(text){return String(text||'').replace(/[.,!?।…"'“”]/g,' ').split(/\s+/).filter(Boolean);}
function parseSmallNumber(tokens,i){if(i>=tokens.length)return null;const w=tokens[i];let base=teluguResolve(w,TELUGU_TEENS);if(base)return{value:TELUGU_TEENS[base],next:i+1};base=teluguResolve(w,TELUGU_TENS);if(base){const tensVal=TELUGU_TENS[base],nextW=tokens[i+1],unitBase=nextW?teluguResolve(nextW,TELUGU_UNITS):null;if(unitBase&&TELUGU_UNITS[unitBase]!==0)return{value:tensVal+TELUGU_UNITS[unitBase],next:i+2};return{value:tensVal,next:i+1};}base=teluguResolve(w,TELUGU_UNITS);if(base)return{value:TELUGU_UNITS[base],next:i+1};return null;}
function parseHundredGroup(tokens,i){if(i>=tokens.length)return null;if(teluguResolve(tokens[i],BARE_HUNDRED))return{value:100,next:i+1};const base=teluguResolve(tokens[i],TELUGU_UNITS);if(base&&TELUGU_UNITS[base]>=1&&TELUGU_UNITS[base]<=9){const markerBase=tokens[i+1]?teluguResolve(tokens[i+1],HUNDRED_WORDS):null;if(markerBase)return{value:TELUGU_UNITS[base]*100,next:i+2};}return null;}
// A full 1-999 count: optional hundred-group + optional tens/units remainder
// (e.g. "మూడు వందల తొంభై తొమ్మిది" = 399) — the multiplier count that can
// precede వేల/లక్షల/కోట్ల. A plain 0-99 count alone isn't enough: the real
// speed-of-light bug this parser exists to catch is exactly a 3-digit count
// before వేల ("399 వేల").
function parseUpToThousand(tokens,i){let idx=i,value=0,matched=false;const hundred=parseHundredGroup(tokens,idx);if(hundred){value+=hundred.value;idx=hundred.next;matched=true;}const small=parseSmallNumber(tokens,idx);if(small){value+=small.value;idx=small.next;matched=true;}if(!matched)return null;return{value,next:idx};}
function parseScaleGroup(tokens,i,markerWords,scale,bareWords){if(i>=tokens.length)return null;if(teluguResolve(tokens[i],bareWords))return{value:scale,next:i+1};const count=parseUpToThousand(tokens,i);if(count&&count.value>=1){const markerBase=tokens[count.next]?teluguResolve(tokens[count.next],markerWords):null;if(markerBase)return{value:count.value*scale,next:count.next+1};}return null;}
// Walks place-value tiers strictly in descending order (crore -> lakh ->
// thousand -> hundred -> tens/units), each optional but consumed at most
// once. Returns null if nothing matched, or if the match never included an
// explicit scale marker (see module comment on why bare tens/units alone
// are never confident enough to report).
// Real user correction (after the 1974->1904 conversion bug): a 4-digit
// YEAR in Telugu is naturally read as a "century pair" — "పందొమ్మిది వందల
// డెబ్బై నాలుగు" (nineteen-hundred seventy-four) for 1974 — mirroring how
// English says "nineteen seventy-four", not "one thousand nine hundred
// seventy-four". This is a DIFFERENT reading from the normal thousand-based
// form (parseHundredGroup only accepts a single unit digit 1-9 before
// వందల, giving 100-900) — here the teens word itself (11-19) sits before
// వందల, giving 1100-1900. Deliberately scoped to years/dates only in the
// prompt rules; this parser addition just makes the grounding check able to
// recognize that reading too, wherever it legitimately appears.
function parseCenturyPair(tokens,i){if(i>=tokens.length)return null;const base=teluguResolve(tokens[i],TELUGU_TEENS);if(!base||TELUGU_TEENS[base]<11)return null;const markerBase=tokens[i+1]?teluguResolve(tokens[i+1],HUNDRED_WORDS):null;if(!markerBase)return null;let idx=i+2,value=TELUGU_TEENS[base]*100;const small=parseSmallNumber(tokens,idx);if(small){value+=small.value;idx=small.next;}return{value,next:idx};}
function parseNumberAt(tokens,i){const centuryPair=parseCenturyPair(tokens,i);if(centuryPair)return{value:centuryPair.value,next:centuryPair.next};let idx=i,value=0,hasScaleMarker=false;const crore=parseScaleGroup(tokens,idx,CRORE_MULT_WORDS,10000000,BARE_CRORE);if(crore){value+=crore.value;idx=crore.next;hasScaleMarker=true;}const lakh=parseScaleGroup(tokens,idx,LAKH_MULT_WORDS,100000,BARE_LAKH);if(lakh){value+=lakh.value;idx=lakh.next;hasScaleMarker=true;}const thousand=parseScaleGroup(tokens,idx,THOUSAND_MULT_WORDS,1000,BARE_THOUSAND);if(thousand){value+=thousand.value;idx=thousand.next;hasScaleMarker=true;}const hundred=parseHundredGroup(tokens,idx);if(hundred){value+=hundred.value;idx=hundred.next;hasScaleMarker=true;}const small=parseSmallNumber(tokens,idx);if(small){value+=small.value;idx=small.next;}if(idx===i||!hasScaleMarker)return null;return{value,next:idx};}
function parseTeluguNumbers(text){const tokens=teluguTokens(text);const results=[];let i=0;while(i<tokens.length){const m=parseNumberAt(tokens,i);if(m){results.push(m.value);i=m.next;}else{i++;}}return results;}
// Like parseNumberAt, but without requiring a crore/lakh/thousand/hundred
// scale marker — used only by teluguTextContainsNumber() below, where the
// caller already knows the exact target value it's looking for (e.g. "does
// this text really say 1974 somewhere"), so the false-positive risk from
// common bare words like "ఒక"/"రెండు" that parseNumberAt avoids (see the
// module comment above) doesn't apply: a coincidental match of an unrelated
// small number to the target is vanishingly unlikely for values that came
// from a real digit run (years, counts, percentages), and matters far less
// than reliably confirming a real conversion did NOT change the value.
function parseAnyNumberAt(tokens,i){const centuryPair=parseCenturyPair(tokens,i);if(centuryPair)return{value:centuryPair.value,next:centuryPair.next};let idx=i,value=0;const crore=parseScaleGroup(tokens,idx,CRORE_MULT_WORDS,10000000,BARE_CRORE);if(crore){value+=crore.value;idx=crore.next;}const lakh=parseScaleGroup(tokens,idx,LAKH_MULT_WORDS,100000,BARE_LAKH);if(lakh){value+=lakh.value;idx=lakh.next;}const thousand=parseScaleGroup(tokens,idx,THOUSAND_MULT_WORDS,1000,BARE_THOUSAND);if(thousand){value+=thousand.value;idx=thousand.next;}const hundred=parseHundredGroup(tokens,idx);if(hundred){value+=hundred.value;idx=hundred.next;}const small=parseSmallNumber(tokens,idx);if(small){value+=small.value;idx=small.next;}if(idx===i)return null;return{value,next:idx};}
// Real bug this exists to catch (run #294): the digit-optimizer pass in
// index.js asked Groq to convert a bare ASCII year ("1974") into Telugu
// words, and the conversion silently came back wrong ("వెయ్యి తొమ్మిది
// వందల నాలుగు" = 1904) — a transcription slip nothing verified, since the
// existing word-count/notation checks on that pass only confirm the SHAPE
// of the output, never that the converted number's VALUE is unchanged.
function teluguTextContainsNumber(text,target){const tokens=teluguTokens(text);for(let i=0;i<tokens.length;i++){const m=parseAnyNumberAt(tokens,i);if(m&&m.value===target)return true;}return false;}

function grounded(script,source){const allowed=new Set(nums(source));for(const n of nums(script))if(!allowed.has(n))return 'unsupported number introduced';for(const n of parseTeluguNumbers(script))if(!allowed.has(n))return `unsupported number introduced (Telugu word-form: ${n})`;if(/(?:^|\s)कि(?:\s|$)|\b(?:hook|buildup|reveal|detail|twist|ending)\s*:/i.test(script))return 'language or structural contamination detected';const tokens=(source.toLowerCase().match(/[a-z0-9]{4,}|[ఀ-౿]{4,}/g)||[]),low=script.toLowerCase(),hits=tokens.filter(t=>low.includes(t));if(tokens.length>=3&&new Set(hits).size<2)return 'script is insufficiently grounded in verified source';return '';}
// Retention-critical clickbait clichés only — genuine suspense connectors (అసలు విషయం ఏంటంటే etc.) are now allowed and expected by makePrompt's storyteller flow, so they are NOT banned here.
function clickbait(script){return /నమ్మలేకపోతారు|లైక్ చేయండి|సబ్‌స్క్రైబ్/i.test(script)?'generic clickbait cliché detected':'';}
// Two concrete mistakes observed in a real generated script: (1) 'వక్రీభవించడం' is an optical-refraction-only term, wrongly used for a physical/orbital path bending; (2) mid-script direct viewer address ('నువ్వు...తున్నావు') breaking the third-person narrator voice the rest of the script uses.
// Real production run (#284) got past every existing check with "1920లో" and "24 శాతం" both left
// as bare ASCII digits despite makePrompt's own instruction to spell every number out in Telugu
// words. A hard-reject-and-retry attempt at this (run #285) turned out unsafe: under real Groq
// rate-limit pressure only 1-2 of the 6 bounded attempts ever reach content validation at all, so
// a model that keeps writing one persistent fact's year/count as digits burns the whole retry
// budget and the run fails outright — worse than the original silent-mispronunciation bug. Kept
// as an exported helper instead: index.js runs a dedicated, non-blocking correction pass after
// acceptance (mirrors the existing punctuation-optimizer pattern) that always falls back to the
// original script on any doubt, so a failed correction is never worse than the pre-existing
// warn-only behavior. A 2+ digit run counts UNLESS a Latin-letter name/version token sits
// immediately before it, separated by a space (never a hyphen there — that's its own hard-reject
// now, below) — the documented exception for things like 'AES 256', 'iOS 15'.
function hasBareDigits(s){const re=/\d{2,}/g;let m;while((m=re.exec(s))){const before=s.slice(Math.max(0,m.index-2),m.index);if(/[A-Za-z] ?$/.test(before))continue;return true;}return false;}
// Same digit-run detection and model/version-name exception as hasBareDigits
// above, but returns the actual numeric values instead of a boolean — used
// to verify a digit-to-Telugu-word conversion didn't silently change a
// number's value (see teluguTextContainsNumber's comment for the real bug).
function extractBareDigitNumbers(s){const re=/\d{2,}/g;let m;const out=[];while((m=re.exec(s))){const before=s.slice(Math.max(0,m.index-2),m.index);if(/[A-Za-z] ?$/.test(before))continue;out.push(Number(m[0]));}return out;}
function styleErrors(script){if(/వక్రీభవించ/.test(script))return "wrong terminology — వక్రీభవించడం means optical refraction, not physical/orbital bending";if(/(?:^|\s)నువ్వు(?:\s|$)|తున్నావు|తున్నారు(?=\s|$)/.test(script))return 'second-person direct address broke third-person narrator voice';if(/[\u2070\u00B9\u00B2\u00B3\u2074-\u2079]/.test(script))return 'scientific notation (superscript exponent) present — TTS reads it as two separate numbers, spell the magnitude out in words instead';if(/[\u00BC\u00BD\u00BE\u2150-\u215E]/.test(script))return 'fraction symbol present — TTS cannot read it, spell it out in words (ఉదా. సగం, పావు వంతు)';if(/[%₹$°×÷±√π≈≤≥]/.test(script))return 'math/currency/percent symbol present — TTS cannot pronounce it, spell it out in words (ఉదా. % → శాతం, ₹ → రూపాయలు)';if(/[ఀ-౿][-‐‑‒–—][ఀ-౿]/.test(script))return 'hyphen/dash glued between Telugu script characters (likely a transliterated English compound term, e.g. "నాన్-లోకల్") — TTS word-boundary detection breaks on this, drop the hyphen and either fuse into one Telugu word, separate with a space, or keep the term in plain English';if(/\d[-‐‑‒–—]|[-‐‑‒–—]\d/.test(script))return 'hyphen/dash glued directly to a digit (e.g. "ఒమెగా-3", "AES-256") — TTS reads this as "minus", confirmed by a real listen ("ఒమెగా-3" played back as "omega minus 3"); replace the hyphen with a space (ఒమెగా 3, AES 256) or write the number out in Telugu words';if(/అంతే కాకుండా|అందువల్ల|తత్ఫలితంగా|దీనివల్ల/.test(script))return 'banned formal written-Telugu connective used (అంతే కాకుండా/అందువల్ల/తత్ఫలితంగా/దీనివల్ల) — the prompt already explicitly forbids these (real example: run #297 shipped "...పనిచేస్తుంది అందువల్ల టైటాన్ పై..."); rewrite without it, using natural spoken Telugu flow instead';return '';}
// Real, twice-recurring bug (runs #321 and #328): the model keeps writing
// English compound terms (rhythmite-adjacent physics/finance jargon like
// "circuit-breaker") transliterated with a hyphen glued directly between
// two Telugu words (e.g. "సర్క్యూట్‑బ్రేకర్"), which styleErrors() below
// correctly rejects — but the prompt instruction alone never stopped the
// model from doing it again on retry, even across a model switch, burning
// the entire 6-attempt budget on both real runs. Since the fix the reject
// message itself asks for (replace the hyphen with a space) is completely
// mechanical and never changes meaning, apply it automatically here before
// any check runs, rather than only ever rejecting and hoping a retry does
// better.
function parse(data,status,source){if(data?.error)return{api:true,reason:`Groq API error ${status}: ${data.error.message||data.error.code||'unknown'}`};const c=data?.choices?.[0],m=c?.message,r=m?.content;if(!r)return{reason:`model returned empty content (finish_reason=${c?.finish_reason||'unknown'})`};let o;try{o=JSON.parse(String(r).replace(/^```(?:json|text)?\s*/i,'').replace(/```$/i,'').trim());}catch{return{reason:'model returned non-JSON content'}}const k=['hook','buildup','reveal','detail','twist','ending'];if(!k.every(x=>typeof o[x]==='string'&&o[x].trim()))return{reason:'six-part field missing'};if(!k.every(x=>oneSentence(clean(o[x]))))return{reason:'field contains multiple beats'};const p=k.map((x,i)=>i?clean(o[x])+'.':clean(o[x])+'?'),script=p.join(' ').replace(/([ఀ-౿])[-‐‑‒–—]([ఀ-౿])/g,'$1 $2'),wc=words(script);const issue=require('./preview-quality.js').narrationIssue(p);if(issue)return{reason:issue,rejectedScript:script};if(wc<24||wc>105)return{reason:`word count ${wc} outside 24-105`,rejectedScript:script};if((script.match(/\?/g)||[]).length!==1)return{reason:'expected exactly one hook question',rejectedScript:script};const cb=clickbait(script);if(cb)return{reason:cb,rejectedScript:script};const se=styleErrors(script);if(se)return{reason:se,rejectedScript:script};const g=grounded(script,source);if(g)return{reason:g,rejectedScript:script};for(let i=0;i<p.length;i++)for(let j=i+1;j<p.length;j++){const a=p[i].toLowerCase().split(/\s+/),b=new Set(p[j].toLowerCase().split(/\s+/));const overlap=a.filter(x=>x.length>=4&&b.has(x)).length;if(a.length>=8&&overlap/a.length>.65)return{reason:'repetitive beats detected',rejectedScript:script};}return{script};}
function makePrompt(original, repairReason = '') {
  const source = sourceFrom(original);
  if (source.length > 1800) throw new Error('Outline too long for accurate narration. Re-select.');
  return `దిగువ సమాచారాన్ని ఫ్రెండ్‌తో మాట్లాడుతున్నట్టు తెలుగులో చెప్పు.
${source}

నియమాలు
- hook, buildup, reveal, detail, twist, ending అనే ఆరు JSON fields. ఒక్కో దానికి ఒక చిన్న వాక్యం.
- ఒక్కో వాక్యం 16 పదాల్లోపు. మొత్తం కనీసం 24 పదాలు. ఒకే మాట మళ్ళీ చెప్పకు.
- హుక్‌లో తొమ్మిది పదాల్లోపు నేరుగా ప్రశ్న అడుగు. 'మీకు తెలుసా' లాంటి ముందుమాట వద్దు.
- reveal లో ఆ ప్రశ్నకు జవాబు చెప్పు. తర్వాత అదే విషయాన్ని సులభంగా వివరించు.
- కొత్త పరిశోధన, పోలిక, శాతం, పేరు, సలహా, ఊహించిన ఫలితాలు కలపకు.
- సంఖ్యలను తెలుగు పదాల్లో రాయి. అనువాదంలా రాయకుండా సహజంగా చదివి సరిచూడు.
- చివర్లో విరామ చిహ్నాలు, CTA, లేబుళ్లు వద్దు. JSON మాత్రమే.
${repairReason ? 'Correct this validation failure: '+repairReason.slice(0,170) : ''}`;
}

async function request(url,options,original,model,repairReason=''){let b=JSON.parse(String(options.body||'{}'));b.model=model;b.messages=[{role:'user',content:makePrompt(original,repairReason)}];b.temperature=.15;b.reasoning_effort='low';b.include_reasoning=false;b.max_completion_tokens=2500;delete b.max_tokens;b.response_format={type:'json_schema',json_schema:{name:'telugu_fact_narration',strict:true,schema:{type:'object',properties:{hook:{type:'string'},buildup:{type:'string'},reveal:{type:'string'},detail:{type:'string'},twist:{type:'string'},ending:{type:'string'}},required:['hook','buildup','reveal','detail','twist','ending'],additionalProperties:false}}};const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),45000);let r;try{r=await PREVIOUS(url,{...options,signal:controller.signal,body:JSON.stringify(b)});}catch(e){if(e.name==='AbortError'){const te=new Error('Groq request timed out after 45000ms (per-attempt cap, independent of the outer request-level timeout)');te.status=598;throw te;}throw e;}finally{clearTimeout(timer);}let d;try{d=await r.clone().json();}catch{throw new Error(`Groq returned non-JSON response (HTTP ${r.status})`);}if(!r.ok||d?.error){const e=new Error(`Groq API error ${r.status}: ${d?.error?.message||d?.error?.code||'unknown'}`);e.status=r.status;e.retryAfter=Number(r.headers.get('retry-after')||0);throw e;}return{r,d};}
const sleep=ms=>new Promise(x=>setTimeout(x,ms));
async function guardedFetch(url,options={}){if(!isGroq(url,options))return PREVIOUS(url,options);let b;try{b=JSON.parse(String(options.body||'{}'));}catch{return PREVIOUS(url,options);}const last=Array.isArray(b.messages)?b.messages[b.messages.length-1]:null,original=last?.content||'';if(!isNarrationPrompt(original))return PREVIOUS(url,options);const source=sourceFrom(original);if(!source)throw new Error('Clean fact narration failed — verified source missing');console.log(`${GUARD_MARKER}: intercepted final narration request.`);let model=PRIMARY_MODEL,lastReason='unknown';for(let attempt=0;attempt<6;attempt++){try{const x=await request(url,options,original,model,lastReason==='unknown'?'':lastReason),v=parse(x.d,x.r.status,source);if(v.script){x.d.choices[0].message.content=v.script;x.d.choices[0].finish_reason='stop';console.log(`${GUARD_MARKER}: FINAL FACT NARRATION accepted — ${words(v.script)} words, 6-beat retention arc, model=${model}.`);return new Response(JSON.stringify(x.d),{status:x.r.status,statusText:x.r.statusText,headers:x.r.headers});}lastReason=v.reason;console.log(`${GUARD_MARKER}: validation ${attempt+1}/6 rejected — ${lastReason}${v.rejectedScript?` | rejected script: ${v.rejectedScript.slice(0,400)}`:''}`);}catch(e){lastReason=e.message;const transient=[429,498,500,502,503,504,598].includes(e.status)||(require('./preview-quality.js').jsonIssue(e.status,lastReason));if(!transient||/request too large/i.test(lastReason))throw new Error(`Clean fact narration failed — ${lastReason}`);if(attempt===5)break;if(model===PRIMARY_MODEL&&(attempt>=1||e.status===400)){model=FALLBACK_MODEL;console.log(`${GUARD_MARKER}: switching to ${model}.`);}const delay=e.retryAfter?Math.min(e.retryAfter*1000,60000):Math.min(8000*Math.pow(2,attempt),30000);if(e.retryAfter>60)break;await sleep(delay);}}throw new Error(`Clean fact narration failed after bounded attempts — ${lastReason}`);}
global.fetch=guardedFetch;guardedFetch.__NARRATION_QUALITY_GUARD_V14__=true;module.exports={enabled:true,marker:GUARD_MARKER,styleErrors:styleErrors,hasBareDigits:hasBareDigits,extractBareDigitNumbers:extractBareDigitNumbers,teluguTextContainsNumber:teluguTextContainsNumber,nums:nums,parseTeluguNumbers:parseTeluguNumbers};console.log(`${GUARD_MARKER}: enabled — strict grounded six-beat retention-style fact narration guard loaded.`);
