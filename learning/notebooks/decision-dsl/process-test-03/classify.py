"""Step 5 of process test 03: an LLM classifies each what-if disagreement (outcome-blind).

For each what-if where the executed program did not give the choice the LLM's account expected, the classifier sees
the account, the program, the what-if, and the executed result with the rule that decided. It returns one cause:
translation-error (the program does not say what the account says, though the language could), expressiveness-gap
(the account needs something the language cannot say), ambiguous-account (the account admits both results), or
other (explained). Writes data/disagreements.jsonl.
"""
import json
import random
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
MODEL = 'claude-sonnet-5'
LANGUAGE = '''The language: a program lists a person's facts, the options, and an ordered list of library rules in
(try ...). Execution applies the rules in that order; the first rule that gives an answer decides
(first-rule-that-answers). Rules are fixed library entries; a program can only choose which rules to include and
their order. The order is the same whatever the facts are.'''

PROMPT = '''An LLM wrote an ACCOUNT of how a person decided whether to donate, a WHAT-IF (one fact changed) with the
choice the account expects, and a PROGRAM meant to represent the account. Running the changed program gave a
different choice. Decide why.

''' + LANGUAGE + '''

Causes:
- translation-error: the program does not say what the account says, although the language could have said it
  (for example the rules could have been ordered or chosen differently);
- expressiveness-gap: the account needs something this language cannot say (for example a priority that depends
  on the facts, or a rule the library lacks);
- ambiguous-account: the account itself does not settle which choice follows from the changed fact;
- other: none of these; explain.

Reply with JSON only: {"cause": "...", "explanation": "one or two sentences"}

'''
client = anthropic.Anthropic()


def account(rec):
    """The functional specification, written out: under amendment 2 it replaces the free-text account."""
    return ' '.join(f'{f["id"]} ({f.get("status")}): {f.get("does")} Favours {f.get("favours")}. Relations: {f.get("relations")}.'
                    for f in rec.get('functions', []))


def classify(case):
    body = (f'ACCOUNT: {case["account"]}\n\nPROGRAM:\n{case["program"]}\n\nWHAT-IF: change {case["field"]} from '
            f'{case["from"]} to {case["value"]}; the account expects {case["expect"]}.\n\nRESULT: the changed program '
            f'gives {case["result"]}, decided by the rule {case["by"]}.')
    try:
        msg = client.messages.create(model=MODEL, max_tokens=8000, messages=[{'role': 'user', 'content': PROMPT + body}])
        raw = ''.join(b.text for b in msg.content if b.type == 'text')
        out = json.loads(re.search(r'\{.*\}', raw, re.S).group(0))
    except Exception as e:
        out = {'cause': 'unclassified', 'explanation': str(e)}
    return {**{k: case[k] for k in ('id', 'field', 'from', 'value', 'expect', 'result', 'by')}, **out}


if __name__ == '__main__':
    programs = {json.loads(l)['id']: json.loads(l) for l in (HERE / 'data' / 'programs-run1.jsonl').open()}
    cases = []
    for l in (HERE / 'data' / 'execution.jsonl').open():
        r = json.loads(l)
        for w in r.get('whatifs', []):
            if w.get('agrees') is False:
                cases.append({**w, 'id': r['id'], 'account': account(programs[r['id']]), 'program': programs[r['id']]['program']})
    sample = cases if len(cases) <= 400 else random.Random(20260929).sample(cases, 400)
    with ThreadPoolExecutor(12) as pool:
        out = list(pool.map(classify, sample))
    with (HERE / 'data' / 'disagreements.jsonl').open('w') as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
    from collections import Counter
    print(len(cases), 'disagreements;', len(out), 'classified:', dict(Counter(o['cause'] for o in out)))
