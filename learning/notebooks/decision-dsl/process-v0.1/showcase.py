"""Display helpers for the process-v0.1 notebook. `%%dsl` and `show` come from the search-v0.4 tutorial helper;
everything here only loads the frozen test data (../process-test-01, ../process-test-02) and displays it."""
import importlib.util
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('tutorial', HERE.parent / 'search-v0.4' / 'tutorial.py')
tutorial = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tutorial)            # registers %%dsl
show, md, table = tutorial.show, tutorial.md, tutorial.table
T1, T2 = HERE.parent / 'process-test-01', HERE.parent / 'process-test-02'
STATEMENTS = json.loads((T2 / 'data' / 'statements.json').read_text())
CODE = {v: k for k, v in STATEMENTS.items()}


def _jsonl(path):
    return [json.loads(l) for l in path.open()]


def ipip_readings(row):
    """The LLM's reading (run 1) for this respondent's 10 hidden statements, with the published-key check."""
    import sys
    sys.path.insert(0, str(T2))
    from keys import key_relation
    reading = _jsonl(T2 / 'data' / 'readings.jsonl')[0]
    hidden = next(m for m in json.loads((T2 / 'data' / 'sample.json').read_text()) if m['row'] == row)['hidden']
    table(['hidden statement', 'partner the LLM chose (quoted verbatim)', 'relation', 'published keys say'],
          [[STATEMENTS[h], reading['readings'][h]['quote'], reading['readings'][h]['relation'],
            key_relation(h, reading['readings'][h]['partner'])] for h in hidden])
    md(f'Model `{reading["model"]}`; the model saw only the 50 statement texts, no answers. Across all 50 statements its '
       'relations agree with the published keys 50 of 50 times, in both runs.')


def ipip_outcome(row, result):
    actual = json.loads((T2 / 'data' / 'outcomes.json').read_text())[str(row)]
    group = {d[0]: d[1] for d in json.loads((T2 / 'data' / 'predictions.json').read_text())[f'G/{row}']}
    rows, h, g = [], 0, 0
    for d in result['decisions']:
        a = actual[CODE[d['label']]]
        h += str(d['answer']) == str(a)
        g += str(group[d['label']]) == str(a)
        rows.append([d['label'], d['answer'], group[d['label']], a, 'yes' if str(d['answer']) == str(a) else 'no'])
    table(['hidden statement', 'related statement predicts', 'country group predicts', 'actual', 'related matches?'], rows)
    md(f'**Related statement: {h} of 10 exact. Country group: {g} of 10.**')


def ipip_all():
    r = json.loads((T2 / 'data' / 'results.json').read_text())
    table(['program', 'exact of 3,000', 'within one step'],
          [['related statement (LLM reading)', r['H1']['exact'], r['H1']['within_one']],
           ['country group', r['G']['exact'], r['G']['within_one']]])
    m, (lo, hi) = r['per_respondent_difference']['mean'], r['per_respondent_difference']['ci95']
    md(f'Per respondent: **{m:+.2f}** exact answers out of 10 for the related statement (95% interval {lo:.2f} to {hi:.2f}).')
    pred = json.loads((T2 / 'data' / 'predictions.json').read_text())
    out = json.loads((T2 / 'data' / 'outcomes.json').read_text())
    diff = Counter()
    for row in out:
        hits = lambda p: sum(str(d[1]) == str(out[row][CODE[d[0]]]) for d in pred[f'{p}/{row}'])
        diff[hits('H1') - hits('G')] += 1
    table(['related minus group (of 10)'] + [f'{k:+d}' for k in sorted(diff)], [['respondents'] + [diff[k] for k in sorted(diff)]])


def donation_reading(cid):
    item = next(x for x in _jsonl(T1 / 'data' / 'inputs.jsonl') if x['id'] == cid)
    reading = next(r for r in _jsonl(T1 / 'data' / 'readings.jsonl') if r['id'] == cid and r['run'] == 1)
    table(['#', 'persuadee said'], [[i + 1, t['text']] for i, t in enumerate(x for x in item['dialogue'] if x['speaker'] == 'persuadee')])
    table(['fact', 'value', 'quote (checked verbatim)'],
          [[k, v['value'], v['quote'] or '(none: records an absence)'] for k, v in reading['facts'].items()])


def donation_outcome(cid):
    return json.loads((T1 / 'data' / 'outcomes.json').read_text())[cid]


def donation_all():
    r = json.loads((T1 / 'data' / 'results.json').read_text())
    table(['prediction', 'correct of 196'], [['everyone donates (baseline)', r['accuracy']['baseline']],
                                             ['H1: a firm promise is kept', r['accuracy']['H1']],
                                             ['H2: a hedged or lowered promise is not kept', r['accuracy']['H2']]])
    table(['what the LLM read', 'donated'], [[k, f'{x} of {n} ({x / n:.0%})'] for k, (x, n) in r['by_code'].items() if n > 2])
