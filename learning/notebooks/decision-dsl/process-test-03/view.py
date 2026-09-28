"""Display helpers for 00_progress_and_pipeline.ipynb. `%%dsl`, `show`, `md` and `table` come from the search-v0.4
tutorial helper. Everything here reads only what Claude generated (data/claude/...) and the conversations; no outcome
is read anywhere."""
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('tutorial', HERE.parent / 'search-v0.4' / 'tutorial.py')
tutorial = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tutorial)            # registers %%dsl
show, md, table = tutorial.show, tutorial.md, tutorial.table

import collect as _c                          # noqa: E402  (the test's own checks)
import execute as _x                          # noqa: E402  (the test's own execution and path labels)

D = HERE / 'data' / 'claude'
ITEMS = {json.loads(l)['id']: json.loads(l) for l in (HERE / 'data' / 'inputs.jsonl').open()}
SUBSETS = json.loads((HERE / 'data' / 'subsets.json').read_text())


def _lines(folder, prefix='run1'):
    return [json.loads(l) for f in sorted(folder.glob(prefix + '-*.jsonl')) for l in f.open() if l.strip()]


# ---------------------------------------------------------------- progress

def progress():
    """Every generation wave so far, what happened to it, and what is left."""
    w1, w2, now = _lines(D / 'superseded-v2-wave1'), _lines(D / 'superseded-v3-wave2'), _lines(D / 'outputs')
    done_batches = len(list((D / 'outputs').glob('run1-*.jsonl')))
    table(['wave', 'programs', 'status', 'why'],
          [['0: API (claude-sonnet-5)', 160, 'stopped, not scored', 'API credit ran out; old instructions'],
           ['1', len(w1), 'superseded, not scored',
            'instructions left 4 things open (which part of the conversation a fact covers, withdrawn doubts, '
            'agreed amounts, gaps with no field)'],
           ['2', len(w2), 'superseded, not scored',
            '"exactly 3 what-ifs" made subagents reshape the functions to fit (what-if agreement 277/288)'],
           ['3', len(now), '**current**, checked, not scored', 'final instructions; what-ifs 0–3'],
           ['left to generate', f'{len(SUBSETS["test"]) - len(now)} run 1 + {len(SUBSETS["run2"])} run 2',
            'paused', 'waiting on the what-if decision (section 4)']])
    md(f'Run 1 needs {len(SUBSETS["test"])} programs in {-(-len(SUBSETS["test"]) // 8)} batches of 8; '
       f'**{done_batches} batches ({len(now)} programs) are done**. No outcome has been read at any point.')


# ---------------------------------------------------------------- one person

def record(cid):
    r = next(r for r in _lines(D / 'outputs') if str(r['id']) == cid)
    return _c.check(cid, r, 1)


def conversation(cid):
    n, rows = 0, []
    for t in ITEMS[cid]['dialogue']:
        if t['speaker'] == 'persuadee':
            n += 1
            rows.append([f'**{n}**', '', t['text']])
        else:
            rows.append(['', t['text'], ''])
    table(['persuadee turn', 'persuader', 'persuadee'], rows)


def evidence(rec):
    table(['E', 'turn', 'type', 'kind', 'exact words'],
          [[e['id'], e['turn'], e['type'], e.get('kind', ''), e['words']] for e in rec['evidence']])
    md(f'Types checked and **not** found in this conversation (`unknown`): {", ".join(rec["unknown"]) or "none"}.')


def functions(rec):
    table(['F', 'what it does in the decision', 'favours', 'relations', 'evidence', 'status'],
          [[f['id'], f'**{f["name"]}**: {f["does"]}', f['favours'], f.get('relations', ''), ', '.join(f['evidence']),
            f['status']] for f in rec['functions']])


def interpretation(rec):
    rows = []
    for i in rec['interpretation']:
        facts = '<br>'.join(f'`{x["field"]} = {x["value"]}` ({x["evidence"] or "—"})' for x in i['facts']) or '—'
        gaps = '<br>'.join(f'**{g["kind"]}** ({g.get("field")}): {g["note"]}' for g in i['gaps']) or '—'
        rows.append([i['function'], facts, '<br>'.join(i['rules']) or '—', gaps])
    for x in rec['unassigned_facts']:
        rows.append(['*(no function)*', f'`{x["field"]} = {x["value"]}` ({x["evidence"] or "—"})', '—', '—'])
    table(['F', 'facts it sets (evidence)', 'library rules that carry it', 'gaps'], rows)


def whatifs(rec):
    table(['from function', 'change', 'the functions expect'],
          [[w['function'], f'`{w["field"]}` → `{w["value"]}`', w['expect']] for w in rec['whatifs']])


def paths(rec):
    """Step 7: every path to each option, with what each fact on it rests on."""
    e = _x.execute(rec)
    rows = []
    for option, ps in e['path_detail'].items():
        for p in ps or []:
            facts = '<br>'.join(f'`{f["uses"].replace("the ", "").replace(" of person", "")}` → {f["label"]}'
                                + (f' ({f["function"]})' if f['function'] else '') for f in p['facts'])
            rows.append([option, p['rule'], p['role'], facts or '—', f'**{p["label"]}**'])
    table(['reaches', 'rule', 'role', 'facts used → what they rest on', 'path rests on'], rows)
    md(f'Prediction: **{e["prediction"]["answer"]}** by `{e["prediction"]["by"]}`, resting on '
       f'**{e["prediction_label"]}**. Functions that favour an option but lie on no path to it: '
       f'{", ".join(e["unimplemented_functions"]) or "none"}.')
    rows = [[w['function'], f'`{w["field"]}`: {w["from"]} → {w["value"]}', w['expect'], w['result'],
             'yes' if w['agrees'] else '**no**'] for w in e['whatifs']]
    if rows:
        md('What-ifs, run by changing the one fact and executing again:')
        table(['function', 'change', 'expected', 'program gives', 'agree?'], rows)


# ---------------------------------------------------------------- all programs so far

def overview():
    recs = [_c.check(str(r['id']), r, 1) for r in _lines(D / 'outputs')]
    ok = [r for r in recs if r.get('status') == 'ok']
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(12) as pool:
        ex = list(pool.map(_x.execute, ok))
    clean = sum(not r['problems'] for r in recs)
    table(['check', 'count'],
          [['programs generated (wave 3)', len(recs)], ['pass every check', clean],
           ['problems', '; '.join(f'{k}: {v}' for k, v in Counter(re.sub(r'[:(].*', '', p) for r in recs
                                                                  for p in r['problems']).items()) or 'none'],
           ['programs the runtime accepts', len(ok)]])
    md('**What the predictions rest on** (the path of the rule that decided):')
    lab = Counter(e['prediction_label'] for e in ex)
    pred = Counter(e['prediction']['answer'] for e in ex)
    table(['predicted', 'count'], [[k, v] for k, v in pred.most_common()])
    table(['prediction rests on', 'count'], [[k, v] for k, v in lab.most_common()])
    def reach(e, option):   # paths through the person's facts, not the group rate
        return any(p['label'] != 'aggregate' for p in e['path_detail'][option] or [])
    both = sum(reach(e, 'donate') and reach(e, 'give-nothing') for e in ex)
    md(f'**Rival paths:** in {both} of {len(ex)} programs, the person\'s own facts reach both options '
       '(the group rate, which always reaches donate, is not counted).')
    gaps = [g for e in ex for g in e['gaps']]
    md(f'**Gaps: {len(gaps)}** — {sum(g["kind"] == "vocabulary" for g in gaps)} vocabulary, '
       f'{sum(g["kind"] == "rule" for g in gaps)} rule, {sum(g["kind"] == "grammar" for g in gaps)} grammar.')
    vocab = set(_c.g.ALLOWED)
    table(['field', 'vocabulary gaps', 'rule gaps'],
          [[f, n, sum(1 for g in gaps if g['kind'] == 'rule' and g.get('field') == f)]
           for f, n in Counter(g.get('field') for g in gaps if g['kind'] == 'vocabulary' and g.get('field') in vocab).most_common()])
    proposed = Counter(g['field'] for g in gaps if g['kind'] == 'vocabulary' and g.get('field') and g['field'] not in vocab)
    md('**Fields the subagents proposed** (the vocabulary has no field for what they found): '
       + ', '.join(f'`{f}` ({n})' for f, n in proposed.most_common()))
    md(f'**Unimplemented functions:** {sum(bool(e["unimplemented_functions"]) for e in ex)} of {len(ex)} programs have '
       'a function that favours an option but lies on no path to it.')
    w = [y for e in ex for y in e['whatifs']]
    table(['what-ifs per program', 'programs'], sorted(Counter(len(e['whatifs']) for e in ex).items()))
    md(f'**What-ifs: {sum(1 for y in w if y.get("agrees"))} of {len(w)} agree** with the executed program.')
