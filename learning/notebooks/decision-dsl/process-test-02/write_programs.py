"""Step 2 of process test 02: draw the sample, choose hidden items, count country groups, write the programs.

Only visible answers are written into programs. Hidden answers are not written anywhere by this script; evaluate.py
extracts them after the freeze. Groups are counted from eligible respondents who are not in the sample.
"""
import csv
import importlib.util
import io
import json
import random
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('b1', HERE.parent / 'batch-01' / 'prepare_batch.py')
b1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b1)
SEED = 20260928
STATEMENTS = json.loads((HERE / 'data' / 'statements.json').read_text())
CODES = list(STATEMENTS)
EXCLUDED = {183589, 489223} | {json.loads((HERE.parent / 'batch-02' / 'data' / f'{s}-context.json').read_text())['row'] for s in ('09', '10')}
READ = json.loads((HERE / 'data' / 'readings.jsonl').open().readline())['readings']      # run 1


def rows():
    with zipfile.ZipFile(b1.SURVEYS / 'ipip.zip').open('IPIP-FFM-data-8Nov2018/data-final.csv') as f:
        r = csv.reader(io.TextIOWrapper(f, encoding='utf-8'), delimiter='\t')
        head = next(r)
        ix = {k: head.index(k) for k in head}
        for i, row in enumerate(r, 1):
            if (len(row) == len(head) and row[ix['IPC']] == '1' and i not in EXCLUDED and row[ix['country']] not in ('', 'NONE')
                    and all(row[ix[c]] in ('1', '2', '3', '4', '5') for c in CODES)):
                yield i, row[ix['country']], ''.join(row[ix[c]] for c in CODES)


def hidden_items(row):
    rnd = random.Random(SEED + row)
    return [c for t in ('EXT', 'EST', 'AGR', 'CSN', 'OPN') for c in sorted(rnd.sample([c for c in CODES if c.startswith(t)], 2))]


def lit(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def program(row, country, answers, hidden, groups, rule_list):
    lines = [f'  (thing {lit(STATEMENTS[c])} (rating {a}))' for c, a in zip(CODES, answers) if c not in hidden]
    for h in hidden:
        r = READ[h]
        lines.append(f'  (thing {lit(STATEMENTS[h])} (relation {r["relation"]}) (partner {lit(STATEMENTS[r["partner"]])}))')
    for h in hidden:
        g = groups.get((country, h), Counter())
        n = sum(g.values())
        shares = ' '.join(f'(share {k} {round(g[str(k)] / n, 4)})' for k in range(1, 6)) if n else ''
        lines.append(f'  (group "respondents from {country}" (about {lit(STATEMENTS[h])}) (people {n}) {shares})')
    items = '\n                     '.join(lit(STATEMENTS[h]) for h in hidden)
    return (f'(decision self-description\n  (uses everyday-v5)\n  (asks "How well does each statement describe you?")\n'
            '  (options on-scale (1 disagree) (2 unlabeled) (3 neutral) (4 unlabeled) (5 agree))\n' + '\n'.join(lines) +
            f'\n  (try {rule_list})\n  (answer-with (first-rule-that-answers))\n  (predict (each item in {items})))\n')


if __name__ == '__main__':
    eligible = list(rows())
    sample = set(random.Random(SEED).sample(sorted(i for i, _, _ in eligible), 300))
    groups = Counter()
    for i, country, answers in eligible:
        if i not in sample:
            for c, a in zip(CODES, answers):
                groups[(country, c, a)] += 1
    by = {}
    for (country, c, a), n in groups.items():
        by.setdefault((country, c), Counter())[a] = n
    meta = []
    for d in ('H1', 'G'):
        (HERE / 'programs' / d).mkdir(parents=True, exist_ok=True)
    for i, country, answers in eligible:
        if i in sample:
            hidden = hidden_items(i)
            (HERE / 'programs' / 'H1' / f'{i}.dsl').write_text(program(i, country, answers, hidden, by, 'use-the-related-statement\n       side-with-the-group'))
            (HERE / 'programs' / 'G' / f'{i}.dsl').write_text(program(i, country, answers, hidden, by, 'side-with-the-group'))
            meta.append({'row': i, 'country': country, 'hidden': hidden})
    (HERE / 'data' / 'sample.json').write_text(json.dumps(meta, indent=0) + '\n')
    print(len(eligible), 'eligible;', len(meta), 'sampled; countries in sample:', len({m['country'] for m in meta}))
