"""Step 0 of process test 03: outcome-free inputs and the seeded subsets.

Writes data/inputs.jsonl (id + dialogue with speakers; no donation field) for the 819 PersuasionForGood
conversations not used in test 01, and data/subsets.json: 30 library-development ids (excluded from scoring),
the 789 test ids, 20 pipeline-check ids and 200 run-2 ids (both within the test set).
"""
import importlib.util
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('b2', HERE.parent / 'batch-02' / 'prepare_batch.py')
b2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b2)
SEED = 20260929

conv, _, utts = b2.p4g_frames()
meta = {k: (v['meta'] if 'meta' in v else v) for k, v in conv.items()}
ids = sorted((k for k, m in meta.items() if not (m.get('intended') or 0) > 0), key=int)
with (HERE / 'data' / 'inputs.jsonl').open('w') as f:
    for cid in ids:
        dialogue = [{'speaker': 'persuadee' if u['meta']['role'] == 1 else 'persuader', 'text': u['text'].strip()}
                    for u in sorted(utts[cid], key=lambda u: int(u['id']))]
        f.write(json.dumps({'id': cid, 'dialogue': dialogue}, ensure_ascii=False) + '\n')
rnd = random.Random(SEED)
dev = sorted(rnd.sample(ids, 30), key=int)
test = [i for i in ids if i not in dev]
subsets = {'library_dev': dev, 'test': test, 'pipeline_check': sorted(rnd.sample(test, 20), key=int),
           'run2': sorted(rnd.sample(test, 200), key=int)}
(HERE / 'data' / 'subsets.json').write_text(json.dumps(subsets) + '\n')
print(len(ids), 'conversations;', {k: len(v) for k, v in subsets.items()})
