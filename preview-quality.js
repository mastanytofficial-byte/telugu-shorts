'use strict';

// Common helpers for the original generator. These are independent of the preview renderer.
function section(text, key, count) {
  const out = Array(count).fill(null);
  let active = false;
  for (let line of text.split(/\r?\n/)) {
    line = line.replace(/[*_#]/g, '').trim();
    const header = /^(subject|keywords|scenes)\s*[:：]?\s*$/i.exec(line);
    if (header) {
      if (active) break;
      active = header[1].toUpperCase() === key.replace(':','').toUpperCase();
      continue;
    }
    const m = active && line.match(/^[-\s]*(\d+)\s*[.):]\s*(.+)$/);
    if (!m) continue;
    const idx = Number(m[1]) - 1;
    if (idx < 0 || idx >= count || out[idx]) throw new Error('Ambiguous scene numbering');
    out[idx] = m[2].replace(/\s*\(15[-–‑]25 words\)\s*$/i, '').trim();
  }
  if (out.some(x => !x)) throw new Error('Missing '+key+' entry, refusing unrelated footage');
  return out;
}

function hook(s) {
  return s.replace(/[*_#]/g,'').replace(/^\s*హుక్\s*[:：]\s*/,'')
    .split(/[\r\n]|వివరణ\s*[:：]|[?]/)[0].trim().slice(0,95);
}

function history(outlines) {
  return outlines.slice(-6).map(hook).join(' | ');
}

function closing(s) {
  return /(?:ఫాలో|సబ్‌స్క్రైబ్|subscribe|follow)\s*(?:చేయండి|చెయ్యండి)?[.!?।\s]*$/iu.test(s);
}

function takeClosing(sentences, durations) {
  const i = sentences.length - 1;
  if (i < 1 || i !== durations.length-1 || !closing(sentences[i])) {
    throw new Error('Missing timed closing line');
  }
  if (durations.some(t => !Number.isFinite(t) || t <= 0) ||
      sentences.slice(0,i).some(closing)) {
    throw new Error('Invalid scene length or duplicate closing line');
  }
  const seconds = durations.pop();
  sentences.pop();
  durations[i-1] += seconds;
  return seconds;
}

function keywords(query) {
  const ignore = new Set(['video','close','shot','looking','tabletop','photo','person','background','view','holding',
    'portrait','showing','image','beautiful','photography','slow','motion','vertical','footage',
    'with','from','into','their','over','through','near','under','scene','detail']);
  return [...new Set((query.toLowerCase().match(/[a-z]{4,}/g)||[]).filter(t=>!ignore.has(t)))];
}

function relevant(items, query, used) {
  const terms = keywords(query);
  if (!terms.length) return [];
  const planets = new Set(['venus','jupiter','saturn','uranus','neptune','earth','mars','mercury']);
  const named = terms.filter(t=>planets.has(t));
  return items.filter(item=>item.id!=null && !used.has(item.id)).map(item=>{
    const words = ((item.alt||'')+' '+
      (item.url||'').split('/').slice(-2).join(' ')).toLowerCase().match(/[a-z]+/g)||[];
    const has = term=>words.some(w=>w===term||w===term+'s');
    // Matching only 'planet' and 'space' can select a different planet.
    if(!named.every(has)) return {item,hits:0};
    return {item,hits:terms.filter(has).length};
  }).filter(row=>row.hits>=Math.min(2,terms.length))
    .sort((a,b)=>b.hits-a.hits).map(row=>row.item);
}

function narrationIssue(lines) {
  const plain=lines.map(s=>s.normalize('NFC').replace(/[?!.,।\u200c\u200d]/gu,'').trim().replace(/\s+/gu,' '));
  if (plain.length!==6 || plain.some(s=>!/[అ-హ]/u.test(s) || /[A-Za-z0-9౦-౯]/u.test(s))) {
    return 'Write all six sentences and all numbers in spoken Telugu';
  }
  if (/^(?:మీకు తెలుసా|మీకు తెలుసు కదా|హలో|హాయ్|ఫ్రెండ్స్|స్నేహితులారా)(?: |$)/u.test(plain[0]) ||
      plain[0].split(' ').length>9) {
    return 'Open directly with a specific question of at most nine words';
  }
  if (plain.some(s=>s.split(' ').length>16)) return 'Split long explanations into short spoken ideas';
  if (plain.some(s=>/సబ్స్క్రైబ్|ఫాలో చేయ|లైక్ చేయ|షేర్ చేయ/u.test(s))) return 'Leave the closing prompt to the editor';
  if (new Set(plain).size!==plain.length) return 'Repeated line. Add an explanation or example instead';
  return '';
}

function jsonIssue(status, msg) {
  return status===400 && /failed to (?:generate|validate) json|json_validate_failed/i.test(msg);
}

module.exports = {section,hook,history,closing,takeClosing,relevant,jsonIssue,narrationIssue};
