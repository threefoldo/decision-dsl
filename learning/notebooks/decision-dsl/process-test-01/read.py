"""Step 2 of the process-v0.1 test: the LLM reading step. It never sees an outcome.

    python read.py check   # the 20 pipeline-check conversations, one run: debug the prompt and parser
    python read.py full    # all 196 conversations, two runs each

For each conversation the model returns two facts, each with a verbatim quote from the persuadee's own turns:
commitment (firm | tentative | refused | none) and amount-revised (yes | no). A quote is required for every value
except commitment none and amount-revised no, which record an absence. A fact whose quote is not found verbatim in
the persuadee's turns is rejected, and the reason is recorded.
"""
import hashlib
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
MODEL = 'claude-sonnet-5'
MAX_TOKENS = 400   # raised to 2000 for `retry` only: six first-pass replies were cut off by this limit
VALUES = {'commitment': {'firm', 'tentative', 'refused', 'none'}, 'amount-revised': {'yes', 'no'}}
ABSENCE = {('commitment', 'none'), ('amount-revised', 'no')}

PROMPT = '''You are reading a conversation from an online study. A "persuader" tries to convince a "persuadee" to donate
part of their task payment to the charity Save the Children. Read only what the persuadee says, and record two facts.

1. commitment: the persuadee's LAST stated stance on donating, in their own words.
   - firm: a definite statement that they will give, with no hedge ("I will donate $0.50", "Yes, I'll give",
     "I'll donate a third")
   - tentative: a hedged or conditional statement. Any hedge word makes it tentative, even if an amount is named:
     "maybe", "probably", "likely", "I think", "I'm thinking of", "I could", "I might", "if ...", "I'll consider it"
     ("I think I could give a little", "I could probably do $5", "I'll likely donate $1")
   - refused: a statement that they will not give ("I won't donate", "not this time")
   - none: the persuadee never states a stance on donating
2. amount-revised: "yes" if the persuadee, at any point, lowered an amount they had stated or backed off an earlier
   promise; otherwise "no".

For each fact give the persuadee's exact words that support it, copied character for character from one of their
turns. For commitment "none" and amount-revised "no", give an empty quote.

Reply with JSON only, in this form:
{"commitment": {"value": "...", "quote": "..."}, "amount-revised": {"value": "...", "quote": "..."}}

The conversation:
'''
PROMPT_SHA = hashlib.sha256(PROMPT.encode()).hexdigest()
client = anthropic.Anthropic()


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()


def read_one(item, run):
    text = '\n'.join(f'{t["speaker"]}: {t["text"]}' for t in item['dialogue'])
    persuadee = norm(' \n '.join(t['text'] for t in item['dialogue'] if t['speaker'] == 'persuadee'))
    record = {'id': item['id'], 'run': run, 'model': MODEL, 'prompt_sha256': PROMPT_SHA, 'max_tokens': MAX_TOKENS,
              'facts': {}, 'rejected': []}
    try:
        msg = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS, messages=[{'role': 'user', 'content': PROMPT + text}])
        raw = ''.join(block.text for block in msg.content if block.type == 'text')
        record['raw'] = raw
        out = json.loads(re.search(r'\{.*\}', raw, re.S).group(0))
    except Exception as e:                      # an unreadable reply is recorded, never guessed
        record['rejected'].append(f'no usable reply: {e}')
        return record
    for field, allowed in VALUES.items():
        fact = out.get(field) or {}
        value, quote = str(fact.get('value', '')).strip().lower(), str(fact.get('quote', '')).strip()
        if value not in allowed:
            record['rejected'].append(f'{field}: value {value!r} not allowed')
        elif (field, value) not in ABSENCE and not quote:
            record['rejected'].append(f'{field}: {value} given without a quote')
        elif quote and norm(quote) not in persuadee:
            record['rejected'].append(f'{field}: quote not found in the persuadee\'s turns: {quote!r}')
        else:
            record['facts'][field] = {'value': value, 'quote': quote}
    return record


def run(ids, runs, out_name):
    items = [json.loads(l) for l in (DATA / 'inputs.jsonl').open()]
    items = [x for x in items if x['id'] in ids]
    jobs = [(x, r) for r in runs for x in items]
    with ThreadPoolExecutor(8) as pool:
        records = list(pool.map(lambda job: read_one(*job), jobs))
    with (DATA / out_name).open('w') as f:
        for rec in sorted(records, key=lambda r: (r['run'], int(r['id']))):
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    bad = [r for r in records if r['rejected']]
    print(f'{len(records)} readings written to data/{out_name}; {len(bad)} with a rejected fact')
    for r in bad:
        print('  ', r['id'], 'run', r['run'], '|', '; '.join(r['rejected']))


def retry():
    """Re-request, with the same prompt and a larger token limit, only readings that got no usable reply."""
    global MAX_TOKENS
    MAX_TOKENS = 2000
    records = [json.loads(l) for l in (DATA / 'readings.jsonl').open()]
    items = {json.loads(l)['id']: json.loads(l) for l in (DATA / 'inputs.jsonl').open()}
    out = []
    for r in records:
        if any(x.startswith('no usable reply') for x in r['rejected']):
            new = read_one(items[r['id']], r['run'])
            new['retry_of'] = {'max_tokens': r.get('max_tokens', 400), 'rejected': r['rejected']}
            print('retried', r['id'], 'run', r['run'], '->', new['facts'] or new['rejected'])
            r = new
        out.append(r)
    with (DATA / 'readings.jsonl').open('w') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    if sys.argv[1] == 'retry':
        retry()
    elif sys.argv[1] == 'check':
        run(set(json.loads((DATA / 'pipeline-check-ids.json').read_text())), [1], 'readings-check.jsonl')
    else:
        run({json.loads(l)['id'] for l in (DATA / 'inputs.jsonl').open()}, [1, 2], 'readings.jsonl')
