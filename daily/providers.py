"""Bounded retries, no provider replies, keys, or user data in errors."""
import os, time, json, re
from urllib.error import HTTPError, URLError
from urllib.request import Request,urlopen


def api(url, body, headers, attempts=3):
    req=Request(url, data=json.dumps(body).encode(), headers={'Content-Type':'application/json','User-Agent':'FactverseTelugu/1.0 (https://github.com/mastanytofficial-byte/telugu-shorts)',**headers})
    for attempt in range(attempts):
        try:
            with urlopen(req,timeout=55) as r:
                return json.load(r)
        except HTTPError as e:
            code=''
            error_data=e.read(30000)
            if b'1010' in error_data or b'Cloudflare' in error_data:
                print('Request denied by provider gateway')
            else:
                try:
                    code=json.loads(error_data)['error'].get('code','unknown')
                    print('Provider error category',re.sub('[^a-zA-Z_0-9]','',str(code))[:40])
                except Exception: pass
            if e.code==400 and code=='json_validate_failed':
                raise ValueError('Incomplete structured response') from None
            delay=e.headers.get('Retry-After','')
            seconds=float(delay) if re.fullmatch(r'\d+(?:\.\d+)?',delay) else 3
            # Honour the service's retry window. A long quota reset must hold
            # the story, never trigger a stream of requests or a weaker review.
            if e.code not in (408,429,500,502,503,504) or seconds>65 or attempt==attempts-1:
                raise RuntimeError(f'API HTTP {e.code}') from None
            if e.code==429:
                seconds=max(seconds+2,15*(attempt+1))
            time.sleep(max(2,seconds))
        except (URLError,TimeoutError):
            if attempt==attempts-1:
                raise RuntimeError('API timeout') from None
            time.sleep(2)


def obj(text):
    value=json.loads(re.sub('^' + r'\s*' + chr(96)*3 + r'(?:json)?\s*|' + chr(96)*3 + r'\s*$','',text.strip()))
    if not isinstance(value,dict):
        raise ValueError('Expected JSON object')
    return value


def groq(prompt,model='openai/gpt-oss-120b',limit=1700,schema=None):
    content=prompt
    body={'model':model,'messages':[{'role':'user','content':content}],
          'response_format':{'type':'json_object'},'temperature':.22,'max_completion_tokens':limit}
    if schema:
        body['response_format']={'type':'json_schema','json_schema':{
            'name':'telugu_editor','strict':True,'schema':{
                'type':'object','properties':schema,'required':list(schema),'additionalProperties':False}}}
    if 'gpt-oss' in model:
        body.update(reasoning_effort='low',include_reasoning=False)
    data=api('https://api.groq.com/openai/v1/chat/completions',body,
        {'Authorization':'Bearer '+os.environ['GROQ_API_KEY'].strip()})
    return obj(data['choices'][0]['message']['content'])


WRITER=('openai/gpt-oss-120b',)
READER=('openai/gpt-oss-20b','openai/gpt-oss-120b')


def ask(prompt,models,exclude='',limit=1700,schema=None):
    failures=[]
    for model in models:
        if model==exclude:continue
        try:
            try:
                result=groq(prompt,model=model,limit=limit,schema=schema)
            except (ValueError,IndexError,TypeError):
                # Re-request a complete object. Never salvage a partial script.
                result=groq(prompt+'\nStrict JSON only. Check that every object and array closes.',
                            model=model,limit=limit+800,schema=schema)
            print('Editorial model',model,flush=True)
            return result,model
        except (ValueError, RuntimeError, KeyError, IndexError, TypeError) as err:
            reason=str(err) if type(err)==RuntimeError else type(err).__name__
            failures.append(model+' '+reason)
            print('Provider unavailable',failures[-1],flush=True)
    raise RuntimeError('No usable response '+', '.join(failures))
