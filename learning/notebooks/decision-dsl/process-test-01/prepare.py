"""Step 1 of the process-v0.1 test (design/process-v0.1/DESIGN.md): the inputs the LLM may read.

Writes data/inputs.jsonl: one line per persuadee whose recorded intended amount is above 0, excluding conversations
14454 and 4794 (batch-02 samples 11 and 12). Each line holds only the conversation id and the dialogue with speakers
labelled. No donation field, and no field derived from one, is written. Also writes data/pipeline-check-ids.json: 20
ids drawn with the seed, used to debug the prompt and parser before the full run.
"""
import importlib.util
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('b2', HERE.parent / 'batch-02' / 'prepare_batch.py')
b2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b2)

SEED = 20260927
EXCLUDED = {'14454', '4794'}

conv, _, utts = b2.p4g_frames()
meta = {k: (v['meta'] if 'meta' in v else v) for k, v in conv.items()}
ids = sorted(k for k, m in meta.items() if (m.get('intended') or 0) > 0 and k not in EXCLUDED)
with (HERE / 'data' / 'inputs.jsonl').open('w') as f:
    for cid in ids:
        dialogue = [{'speaker': 'persuadee' if u['meta']['role'] == 1 else 'persuader', 'text': u['text'].strip()}
                    for u in sorted(utts[cid], key=lambda u: int(u['id']))]
        f.write(json.dumps({'id': cid, 'dialogue': dialogue}, ensure_ascii=False) + '\n')
(HERE / 'data' / 'pipeline-check-ids.json').write_text(json.dumps(sorted(random.Random(SEED).sample(ids, 20))) + '\n')
print(len(ids), 'persuadees written to data/inputs.jsonl')
