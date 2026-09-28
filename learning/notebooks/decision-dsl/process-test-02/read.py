"""Step 1 of process test 02: the LLM reads the 50 IPIP statements (texts only, no respondent data), two runs.

For each statement the model names the one other statement whose answer best predicts it, the relation
(opposite-of | same-meaning-as), and quotes the partner verbatim. Checks: the partner exists and is not the
statement itself; the quote equals the partner's text; the relation is allowed. Writes data/statements.json and
data/readings.jsonl.
"""
import hashlib
import importlib.util
import json
import re
import zipfile
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('b1', HERE.parent / 'batch-01' / 'prepare_batch.py')
b1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b1)
MODEL, MAX_TOKENS = 'claude-sonnet-5', 16000

codebook = zipfile.ZipFile(b1.SURVEYS / 'ipip.zip').read('IPIP-FFM-data-8Nov2018/codebook.txt').decode()
STATEMENTS = dict(re.findall(r'^((?:EXT|EST|AGR|CSN|OPN)\d+)\t(.+)$', codebook, re.M))

PROMPT = '''Below are 50 statements from a personality questionnaire. Each person rated every statement on a scale from
1 (disagree) to 5 (agree).

For EACH statement, name the ONE other statement whose rating best predicts how the same person would rate it, and
say how they relate:
- opposite-of: someone who agrees with one would tend to disagree with the other
- same-meaning-as: someone who agrees with one would tend to agree with the other
Copy the partner statement's text exactly as written.

Reply with JSON only: a list of 50 objects, one per statement, in this form:
[{"code": "EXT1", "partner": "EXT4", "relation": "opposite-of", "quote": "I keep in the background."}, ...]

The statements:
''' + '\n'.join(f'{k}\t{v}' for k, v in STATEMENTS.items())
PROMPT_SHA = hashlib.sha256(PROMPT.encode()).hexdigest()


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()


def read(run):
    msg = anthropic.Anthropic().messages.create(model=MODEL, max_tokens=MAX_TOKENS, messages=[{'role': 'user', 'content': PROMPT}])
    raw = ''.join(b.text for b in msg.content if b.type == 'text')
    rows = json.loads(re.search(r'\[.*\]', raw, re.S).group(0))
    readings, rejected = {}, []
    for r in rows:
        code, partner, rel, quote = r.get('code'), r.get('partner'), r.get('relation'), r.get('quote', '')
        if code not in STATEMENTS or code in readings:
            rejected.append(f'{code}: unknown or repeated statement')
        elif partner not in STATEMENTS or partner == code:
            rejected.append(f'{code}: partner {partner!r} not another statement')
        elif rel not in ('opposite-of', 'same-meaning-as'):
            rejected.append(f'{code}: relation {rel!r} not allowed')
        elif norm(quote) != norm(STATEMENTS[partner]):
            rejected.append(f'{code}: quote {quote!r} is not the text of {partner}')
        else:
            readings[code] = {'partner': partner, 'relation': rel, 'quote': quote}
    missing = [k for k in STATEMENTS if k not in readings]
    return {'run': run, 'model': MODEL, 'prompt_sha256': PROMPT_SHA, 'readings': readings, 'rejected': rejected,
            'missing': missing, 'raw': raw}


if __name__ == '__main__':
    (HERE / 'data' / 'statements.json').write_text(json.dumps(STATEMENTS, indent=1) + '\n')
    with (HERE / 'data' / 'readings.jsonl').open('w') as f:
        for run in (1, 2):
            rec = read(run)
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            print(f'run {run}: {len(rec["readings"])} readings, {len(rec["rejected"])} rejected, missing {rec["missing"]}')
            for x in rec['rejected']:
                print('   ', x)
