"""Step 1 of process test 03: the LLM proposes the shared library (fact vocabulary + illustrative rules).

It reads the 30 library-development conversations (outcome-blind; excluded from scoring). The reply is checked:
the library loads in grammar v0.4, every `(the FIELD of person)` a rule reads is in the vocabulary, and rules
answer only donate, give-nothing or no-answer. `side-with-the-group` and its meaning are appended from everyday-v4
for the fallback. Writes lib/representation/search-v0.4/library/donation-illustrative-v1.dsl and
data/vocabulary.json.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[3] / 'lib/representation/search-v0.4'
OUT = LIB / 'library' / 'donation-illustrative-v1.dsl'
MODEL = 'claude-sonnet-5'

PROMPT = '''You are helping build a library of decision rules for a small language that represents how a person
reaches a decision. The decision: after an online conversation in which a "persuader" asks a "persuadee" to donate
part of their task payment to the charity Save the Children, does the persuadee actually donate, or give nothing?
The options are `donate` and `give-nothing`.

Below are 30 conversations. You do not know what anyone did. Read what the persuadees say, and propose:

1. A FACT VOCABULARY: 5-10 facts about a persuadee that can be read from what they say and that plausibly bear on
   whether they actually donate (for example their stated commitment, a money worry, doubts about the charity, a
   deferred action). For each: a field name (lowercase-with-hyphens), 2-4 allowed values (lowercase symbols), and a
   one-line definition of each value.

2. 4-10 RULES, each a different account of how a person might reach the decision, written in this language. A rule
   may read only facts from your vocabulary, as (the FIELD of person), and must answer `donate`, `give-nothing`, or
   `no-answer` (the rule does not decide for this person). Each rule has a name, a one-sentence `says`, a `source`
   exactly as shown, `needs` listing the facts it reads, and an `answer` expression.

The language (use only these forms):
  (is A B)  (both A B)  (either A B)  (not A)
  (if CONDITION THEN ELSE)
  (cond (CONDITION RESULT) ... (otherwise RESULT))
  (the FIELD of person)
Example rule:
  (rule keep-a-stated-promise
    (says "A firm promise to donate is kept; a clear refusal gives nothing; otherwise this rule does not decide.")
    (source "illustrative: proposed by the LLM from 30 unscored conversations")
    (needs (the commitment of person))
    (answer (cond ((is (the commitment of person) firm) donate)
                  ((is (the commitment of person) refused) give-nothing)
                  (otherwise no-answer))))

Reply with JSON only:
{"vocabulary": [{"field": "...", "values": {"value": "definition", ...}}, ...],
 "rules": "(rule ...)\\n(rule ...)"}

The conversations:
'''

FALLBACK = '''
  ;; ---------------------------------------------------------------- appended from everyday-v4, for the fallback
  (meaning (most-people-like-me g)
    (reading any-group-with-people
      (source "illustrative default: any group with at least one person counts")
      (at-least (the people of g) 1)))
  (rule side-with-the-group
    (says "Choose what most people in the group chose, if the group counts as people like me.")
    (source "illustrative: written for batch 01; conformity to a reference group")
    (needs the-group)
    (answer (if (applies most-people-like-me the-group)
                (the option with the most (the share of option in the-group))
                no-answer)))'''


def conversations(ids):
    items = {json.loads(l)['id']: json.loads(l) for l in (HERE / 'data' / 'inputs.jsonl').open()}
    return '\n\n'.join(f'--- conversation {i} ---\n' + '\n'.join(f'{t["speaker"]}: {t["text"]}' for t in items[i]['dialogue'])
                       for i in ids)


def check(vocab, rules_text):
    fields = {v['field']: set(v['values']) for v in vocab}
    problems = []
    for f in re.findall(r'\(the ([\w-]+) of person\)', rules_text):
        if f not in fields:
            problems.append(f'rule reads unknown field {f}')
    for f, val in re.findall(r'\(is \(the ([\w-]+) of person\) ([\w-]+)\)', rules_text):
        if f in fields and val not in fields[f]:
            problems.append(f'rule compares {f} with {val}, not an allowed value')
    for a in re.findall(r'\)\s+([\w-]+)\)', rules_text):
        pass
    return problems


if __name__ == '__main__':
    dev = json.loads((HERE / 'data' / 'subsets.json').read_text())['library_dev']
    prompt = PROMPT + conversations(dev)
    msg = anthropic.Anthropic().messages.create(model=MODEL, max_tokens=16000, messages=[{'role': 'user', 'content': prompt}])
    raw = ''.join(b.text for b in msg.content if b.type == 'text')
    (HERE / 'data' / 'library-reply.txt').write_text(raw)
    out = json.loads(re.search(r'\{.*\}', raw, re.S).group(0))
    problems = check(out['vocabulary'], out['rules'])
    text = ('; Illustrative library for process test 03, proposed by ' + MODEL + ' from 30 unscored PersuasionForGood\n'
            '; conversations (prompt sha256 ' + hashlib.sha256(PROMPT.encode()).hexdigest()[:16] + '). Untested.\n'
            '(library donation-illustrative-v1\n' + '\n'.join('  ' + l for l in out['rules'].splitlines()) + FALLBACK + ')\n')
    OUT.write_text(text)
    (HERE / 'data' / 'vocabulary.json').write_text(json.dumps(out['vocabulary'], indent=1) + '\n')
    probe = ('(decision t (uses donation-illustrative-v1) (options donate give-nothing) (person) '
             '(try side-with-the-group) (answer-with (first-rule-that-answers)) (predict once))')
    r = json.loads(subprocess.run(['racket', str(LIB / 'run.rkt')], input=probe, capture_output=True, text=True).stdout)
    print('library loads:', r['status'], r.get('reason', ''))
    print('vocabulary:', [(v['field'], list(v['values'])) for v in out['vocabulary']])
    print('rules:', re.findall(r'\(rule ([\w-]+)', out['rules']))
    print('problems:', problems or 'none')
    sys.exit(0 if r['status'] == 'ok' and not problems else 1)
