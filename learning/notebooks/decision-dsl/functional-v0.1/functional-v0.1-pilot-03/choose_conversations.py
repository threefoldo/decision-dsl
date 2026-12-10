"""Choose pilot 03's 20 conversations and write the input batches. Reads no outcome.

The pool is process test 03's test set (PersuasionForGood; outcomes never read). It excludes every conversation read
before: the 160 generated in test 03's wave 3, the three used to write general-v1 (1154, 2083, 4365), pilot 01's 20
(general-v2 was built from them) and pilot 02's 20 (general-v3 was built from them and pilot 01). Every turn is numbered.

    python choose_conversations.py
"""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
T3 = HERE.parent / 'process-test-03'
P1 = HERE.parent / 'functional-v0.1-pilot-01'
P2 = HERE.parent / 'functional-v0.1-pilot-02'

if __name__ == '__main__':
    subsets = json.loads((T3 / 'data' / 'subsets.json').read_text())
    seen = {str(json.loads(l)['id']) for f in (T3 / 'data' / 'claude' / 'outputs').glob('*.jsonl') for l in f.open() if l.strip()}
    seen |= {'1154', '2083', '4365'} | set(json.loads((P1 / 'data' / 'ids.json').read_text())['ids'])
    seen |= set(json.loads((P2 / 'data' / 'ids.json').read_text())['ids'])
    pool = [i for i in subsets['test'] if i not in seen]
    ids = sorted(random.Random(20260930).sample(pool, 20), key=int)
    items = {json.loads(l)['id']: json.loads(l) for l in (T3 / 'data' / 'inputs.jsonl').open()}
    (HERE / 'data' / 'ids.json').write_text(json.dumps({'pool': len(pool), 'excluded': len(seen), 'ids': ids}, indent=1) + '\n')
    for b in range(3):
        with (HERE / 'data' / 'inputs' / f'batch-{b}.jsonl').open('w') as f:
            for i in ids[b * 7:(b + 1) * 7]:
                text = '\n'.join(f'{n} {t["speaker"]}: {t["text"]}' for n, t in enumerate(items[i]['dialogue'], 1))
                f.write(json.dumps({'id': i, 'conversation': text}, ensure_ascii=False) + '\n')
    print(len(pool), 'in the pool;', ids)
