"""Step 3 of the process-v0.1 test: one DSL program per persuadee per hypothesis, from the run-1 facts. No judgment.

The group clause is the baseline disclosed in design/process-v0.1/DESIGN.md (112 of 198 persuadees who stated an
intention donated); no outcome of this test is read here.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HYPOTHESES = {'H1': 'keep-a-stated-promise', 'H2': 'a-hedged-or-revised-promise-is-not-kept'}


def lit(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def program(facts, rule):
    c, r = facts['commitment'], facts['amount-revised']
    return f'''(decision donation
  (uses everyday-v5)
  (asks "After the conversation, did the persuadee donate as they said, or give nothing?")
  (options donate-as-said give-nothing)
  (person (commitment {c["value"]}) (commitment-words {lit(c["quote"])})
          (amount-revised {r["value"]}) (revision-words {lit(r["quote"])}))
  (group "persuadees who stated an intention (the disclosed baseline)" (people 198)
    (share donate-as-said 0.57) (share give-nothing 0.43))
  (try {rule}
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
'''


if __name__ == '__main__':
    readings = [json.loads(l) for l in (HERE / 'data' / 'readings.jsonl').open()]
    for h, rule in HYPOTHESES.items():
        (HERE / 'programs' / h).mkdir(parents=True, exist_ok=True)
        for r in readings:
            if r['run'] == 1:
                (HERE / 'programs' / h / f'{r["id"]}.dsl').write_text(program(r['facts'], rule))
    print('wrote', 2 * sum(r['run'] == 1 for r in readings), 'programs')
