"""Step 2 of process test 03: for each person, the LLM writes an account, three what-ifs, and the DSL program.

    python generate.py check   # 20 pipeline-check conversations, run 1
    python generate.py full    # all 789 test conversations, run 1
    python generate.py run2    # the 200 run-2 conversations, run 2

Checks, recorded but never repaired: the program parses and runs in grammar v0.4; every fact value is allowed;
every quote `(FIELD-words "...")` occurs verbatim in the persuadee's turns; a quote is present unless the value
records an absence; each what-if names a field and an allowed value. Only replies with no usable text (a technical
failure) are re-requested, once.
"""
import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[3] / 'lib/representation/search-v0.4'
MODEL = 'claude-sonnet-5'
VOCAB = json.loads((HERE / 'data' / 'vocabulary.json').read_text())
ALLOWED = {v['field']: set(v['values']) for v in VOCAB}
ABSENCE = {'unstated', 'absent', 'neutral', 'unmentioned', 'none', 'no', 'mixed'}
LIBRARY_TEXT = (LIB / 'library' / 'donation-illustrative-v1.dsl').read_text()
RULES = re.findall(r'\(rule ([\w-]+)', LIBRARY_TEXT)
GROUP = ('(group "all persuadees in the corpus (disclosed aggregate)" (people 1017)\n'
         '    (share donate 0.536) (share give-nothing 0.464))')

PROMPT = f'''You are modelling how one person reached a decision, in a small decision language. The setting: in an
online study, a "persuader" asks a "persuadee" to donate part of their task payment to the charity Save the
Children. Afterwards the persuadee either actually donates or gives nothing. You do not know which. Read the
conversation and describe this persuadee's decision.

The shared rule library (you may only use these rules; do not write new ones):
{LIBRARY_TEXT}

The facts you must record for the persuadee (every field, one allowed value each):
{json.dumps(VOCAB, indent=1)}

Write, in this order:
1. "account": 2-4 sentences in plain words: how you think this person reached their decision, citing their words.
2. "whatifs": exactly 3 what-ifs. Each changes ONE fact to another allowed value and states which choice your
   account says the person would then make: {{"field": "...", "value": "...", "expect": "donate" or "give-nothing"}}.
   Write these from your account, before writing the program.
3. "program": the DSL program, exactly in this form:

(decision donation
  (uses donation-illustrative-v1)
  (asks "After the conversation, did the persuadee donate, or give nothing?")
  (options donate give-nothing)
  (person (FIELD VALUE) (FIELD-words "QUOTE")
          ... one pair per field ...)
  {GROUP}
  (try RULE
       RULE
       ...
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))

- QUOTE: the persuadee's exact words supporting the value, copied character for character from one of their turns.
  Use an empty quote "" only when the value records an absence ({", ".join(sorted(ABSENCE))}). Do not use the
  character " inside a quote; cut the quote short instead.
- (try ...): the library rules that apply to this person, ordered by what you think weighs most in THEIR decision,
  always ending with side-with-the-group. The first rule in the list that gives an answer decides.
- Copy the group clause exactly.

Reply with JSON only: {{"account": "...", "whatifs": [...], "program": "..."}}

The conversation:
'''
PROMPT_SHA = hashlib.sha256(PROMPT.encode()).hexdigest()
client = anthropic.Anthropic()


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()


def validate(program, persuadee_text):
    problems = []
    facts = dict(re.findall(r'\(([\w-]+) ([\w-]+)\)', program.split('(person', 1)[-1].split('(group', 1)[0]))
    quotes = dict(re.findall(r'\(([\w-]+)-words "((?:[^"\\]|\\.)*)"\)', program))
    for field, allowed in ALLOWED.items():
        v = facts.get(field)
        if v is None:
            problems.append(f'missing fact {field}')
        elif v not in allowed:
            problems.append(f'{field}: value {v} not allowed')
        else:
            q = quotes.get(field)
            if q is None:
                problems.append(f'{field}: no quote field')
            elif not q and v not in ABSENCE:
                problems.append(f'{field}: {v} given without a quote')
            elif q and norm(q) not in persuadee_text:
                problems.append(f'{field}: quote not found: {q!r}')
    if GROUP.split('\n')[0] not in program:
        problems.append('group clause changed')
    tried = re.search(r'\(try ([^)]*)\)', program)
    if not tried or tried.group(1).split()[-1:] != ['side-with-the-group']:
        problems.append('try does not end with side-with-the-group')
    return facts, problems


def run(program):
    out = subprocess.run(['racket', str(LIB / 'run.rkt')], input=program, capture_output=True, text=True, cwd=HERE).stdout
    return json.loads(out) if out.strip() else {'status': 'rejected', 'reason': 'no output'}


def generate_one(item, run_no):
    text = '\n'.join(f'{t["speaker"]}: {t["text"]}' for t in item['dialogue'])
    persuadee = norm(' \n '.join(t['text'] for t in item['dialogue'] if t['speaker'] == 'persuadee'))
    rec = {'id': item['id'], 'run': run_no, 'model': MODEL, 'prompt_sha256': PROMPT_SHA, 'problems': []}
    for attempt in (1, 2):
        try:
            msg = client.messages.create(model=MODEL, max_tokens=16000, messages=[{'role': 'user', 'content': PROMPT + text}])
            raw = ''.join(b.text for b in msg.content if b.type == 'text')
        except Exception as e:
            raw, rec['api_error'] = '', str(e)
        if raw.strip():
            break
        rec['retried'] = True
    rec['raw'] = raw
    try:
        out = json.loads(re.search(r'\{.*\}', raw, re.S).group(0))
        rec.update(account=out['account'], whatifs=out['whatifs'], program=out['program'])
    except Exception as e:
        rec['problems'].append(f'no usable reply: {e}')
        return rec
    rec['facts'], problems = validate(rec['program'], persuadee)
    rec['problems'] += problems
    for w in rec['whatifs']:
        if w.get('field') not in ALLOWED or w.get('value') not in ALLOWED.get(w.get('field'), ()) or w.get('expect') not in ('donate', 'give-nothing'):
            rec['problems'].append(f'what-if not well formed: {w}')
    r = run(rec['program'])
    rec['status'] = r['status']
    if r['status'] != 'ok':
        rec['problems'].append('program rejected: ' + r.get('reason', ''))
    return rec


def generate(ids, run_no, out_name):
    items = {json.loads(l)['id']: json.loads(l) for l in (HERE / 'data' / 'inputs.jsonl').open()}
    with ThreadPoolExecutor(12) as pool:
        recs = list(pool.map(lambda i: generate_one(items[i], run_no), ids))
    with (HERE / 'data' / out_name).open('w') as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    bad = [r for r in recs if r['problems']]
    print(f'{len(recs)} programs written to data/{out_name}; {len(bad)} with a problem')
    for r in bad[:40]:
        print('  ', r['id'], '|', '; '.join(r['problems'])[:300])


if __name__ == '__main__':
    subsets = json.loads((HERE / 'data' / 'subsets.json').read_text())
    mode = sys.argv[1]
    if mode == 'check':
        generate(subsets['pipeline_check'], 1, 'programs-check.jsonl')
    elif mode == 'full':
        generate(subsets['test'], 1, 'programs-run1.jsonl')
    elif mode == 'run2':
        generate(subsets['run2'], 2, 'programs-run2.jsonl')
