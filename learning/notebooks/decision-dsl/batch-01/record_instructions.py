"""Record the instructions each Psych-101 participant in batch 01 was actually shown, verbatim, in data/instructions.json.

Added after the grammar-v0.2 review: the notebooks had displayed one hard-coded card-deck instruction ("for 100
trials"), but participant 362 was told "until you are told to stop". The frozen context files are not changed.
Run from this folder: python record_instructions.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[3] / 'corpus/psych-101/raw/train/prompts_training.jsonl'
WANTED = {('hebart2023things/exp1.csv', '6026'): '01', ('hebart2023things/exp1.csv', '7039'): '02',
          ('hebart2023things/exp1.csv', '4276'): '03', ('steingroever2015data/exp1.csv', '84'): '04',
          ('steingroever2015data/exp1.csv', '362'): '05'}

found = {}
for line in SOURCE.open():
    r = json.loads(line)
    key = (r.get('experiment'), str(r.get('participant')))
    if key in WANTED:
        # the instructions are the first paragraph; the trials follow after a blank line
        found[WANTED[key]] = {'experiment': key[0], 'participant': key[1], 'instructions': r['text'].split('\n\n')[0].strip()}
(HERE / 'data' / 'instructions.json').write_text(json.dumps(dict(sorted(found.items())), indent=1) + '\n')
for k, v in sorted(found.items()):
    print(k, v['participant'], repr(v['instructions'][:160]))
