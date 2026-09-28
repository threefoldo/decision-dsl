"""Step 3 of process test 02: run every program (grammar v0.4) and keep its predictions in data/predictions.json."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parents[3] / 'lib/representation/search-v0.4/run.rkt'


def run(path):
    r = json.loads(subprocess.run(['racket', str(RUNNER)], stdin=path.open(), capture_output=True, text=True, cwd=HERE).stdout)
    assert r['status'] == 'ok', (path, r)
    return f'{path.parent.name}/{path.stem}', [[d['label'], d['answer'], d['answered_by'], d['note']] for d in r['decisions']]


if __name__ == '__main__':
    paths = sorted((HERE / 'programs').glob('*/*.dsl'))
    with ThreadPoolExecutor(8) as pool:
        out = dict(pool.map(run, paths))
    (HERE / 'data' / 'predictions.json').write_text(json.dumps(out, indent=0, ensure_ascii=False) + '\n')
    h1 = [d for k, v in out.items() if k.startswith('H1/') for d in v]
    print(len(out), 'programs;', len(h1), 'H1 predictions;',
          sum(d[2] == 'use-the-related-statement' for d in h1), 'by the related statement,',
          sum(d[2] == 'side-with-the-group' for d in h1), 'by the group (partner hidden)')
