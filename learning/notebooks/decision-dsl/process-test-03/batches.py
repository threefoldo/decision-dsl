"""Split the test conversations into small batches for the generating subagents: data/claude/inputs/{run1,run2}-NNN.jsonl.

Under amendment 2 a conversation takes a subagent about 20k tokens, so batches hold 8 conversations. The order is the
subsets' order; batching carries no information about outcomes.

    python batches.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 8

if __name__ == '__main__':
    subsets = json.loads((HERE / 'data' / 'subsets.json').read_text())
    items = {json.loads(l)['id']: json.loads(l) for l in (HERE / 'data' / 'inputs.jsonl').open()}
    out = HERE / 'data' / 'claude' / 'inputs'
    for f in out.glob('*.jsonl'):
        f.unlink()
    for prefix, ids in (('run1', subsets['test']), ('run2', subsets['run2'])):
        for n in range(0, len(ids), SIZE):
            with (out / f'{prefix}-{n // SIZE:03d}.jsonl').open('w') as f:
                for i in ids[n:n + SIZE]:
                    conv = '\n'.join(f'{t["speaker"]}: {t["text"]}' for t in items[i]['dialogue'])
                    f.write(json.dumps({'id': i, 'conversation': conv}, ensure_ascii=False) + '\n')
    print({p: len(list(out.glob(p + '-*.jsonl'))) for p in ('run1', 'run2')})
