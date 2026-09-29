"""Create a new functional-v0.1 pilot folder: 20 conversations nobody has read, in 3 input batches, with pilot 03's
instructions generator and pipeline. Reads no outcome.

    python functional-v0.1-new-pilot.py 04 20261001

Excluded: every conversation generated in process test 03, the three used for general-v1, and every earlier pilot's.
"""
import json
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
T3 = HERE / 'process-test-03'

if __name__ == '__main__':
    n, seed = sys.argv[1], int(sys.argv[2])
    new = HERE / f'functional-v0.1-pilot-{n}'
    if new.exists():
        sys.exit(f'{new.name} exists')
    subsets = json.loads((T3 / 'data' / 'subsets.json').read_text())
    seen = {str(json.loads(l)['id']) for f in (T3 / 'data' / 'claude' / 'outputs').glob('*.jsonl') for l in f.open() if l.strip()}
    seen |= {'1154', '2083', '4365'}
    for p in sorted(HERE.glob('functional-v0.1-pilot-*')):
        seen |= set(json.loads((p / 'data' / 'ids.json').read_text())['ids'])
    pool = [i for i in subsets['test'] if i not in seen]
    ids = sorted(random.Random(seed).sample(pool, 20), key=int)
    items = {json.loads(l)['id']: json.loads(l) for l in (T3 / 'data' / 'inputs.jsonl').open()}
    for d in ('inputs', 'phase1', 'phase2'):
        (new / 'data' / d).mkdir(parents=True)
    for f in ('instructions.py', 'pipeline.py'):
        shutil.copy(HERE / 'functional-v0.1-pilot-03' / f, new / f)
    (new / 'data' / 'ids.json').write_text(json.dumps({'pool': len(pool), 'excluded': len(seen), 'seed': seed, 'ids': ids}, indent=1) + '\n')
    for b in range(3):
        with (new / 'data' / 'inputs' / f'batch-{b}.jsonl').open('w') as f:
            for i in ids[b * 7:(b + 1) * 7]:
                text = '\n'.join(f'{k} {t["speaker"]}: {t["text"]}' for k, t in enumerate(items[i]['dialogue'], 1))
                f.write(json.dumps({'id': i, 'conversation': text}, ensure_ascii=False) + '\n')
    print(new.name, len(pool), 'in the pool;', ids)
