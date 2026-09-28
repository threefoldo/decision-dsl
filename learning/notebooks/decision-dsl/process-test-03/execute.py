"""Step 4 of process test 03: execute every program and its what-ifs (runtime), compare with the LLM's expectations.

No outcome is read. For each run-1 program: the prediction; the paths (candidates) reaching each of the two options,
found by searching for both, each labelled by where its facts come from (pipeline step 7, skill
decision-trace-compare); and each what-if, applied by changing the one fact in the `person` clause and running
the changed program. Writes data/execution.jsonl. Also records run-2 predictions for the stability check.
"""
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parents[3] / 'lib/representation/search-v0.4/run.rkt'


def run(text):
    out = subprocess.run(['racket', str(RUNNER)], input=text, capture_output=True, text=True, cwd=HERE).stdout
    return json.loads(out) if out.strip() else {'status': 'rejected', 'reason': 'no output'}


def predict(program):
    r = run(program)
    if r['status'] != 'ok':
        return {'answer': None, 'by': None, 'rules': [], 'status': r['status'], 'reason': r.get('reason')}
    d = r['decisions'][0]
    return {'answer': d['answer'], 'by': d['answered_by'], 'status': 'ok',
            'rules': [{'rule': x['rule'], 'answer': x['answer'], 'status': x['status']} for x in d['rules']]}


def paths(program, option):
    r = run(program + f'\n(explain donation (observed {option}))')
    return r['decisions'][0]['paths'] if r['status'] == 'ok' else None


RANK = ['aggregate', 'evidence', 'hypothesis', 'gap', 'no function']


def fact_sources(rec):
    """field -> (label, function id): where each fact of the program came from, per the record's interpretation."""
    fn = {f.get('id'): f for f in rec.get('functions', [])}
    out = {}
    for i in rec.get('interpretation', []):
        f = fn.get(i.get('function'), {})
        gapped = {x.get('field') for x in i.get('gaps', [])}
        for x in i.get('facts', []):
            field = x.get('field')
            label = ('gap' if field in gapped else
                     'hypothesis' if f.get('status') == 'hypothesis' else 'evidence')
            out[field] = (label, i.get('function'))
    for x in rec.get('unassigned_facts', []):
        out[x.get('field')] = ('no function', None)
    return out


def labelled_paths(program, option, sources):
    """The candidates reaching `option`, each with its facts labelled and the path's label (its weakest fact)."""
    r = run(program + f'\n(explain donation (observed {option}))')
    if r['status'] != 'ok':
        return None
    out = []
    for c in r['decisions'][0]['candidates']:
        if c['status'] != 'answers' or c['answer'] != option:
            continue
        facts = []
        for u in c['uses']:
            m = re.match(r'the ([\w-]+) of person = ', u)
            label, fid = sources.get(m.group(1), ('no function', None)) if m else ('aggregate', None)
            facts.append({'uses': u, 'label': label, 'function': fid})
        worst = max([f['label'] for f in facts] or ['aggregate'], key=RANK.index)
        out.append({'rule': c['rule'], 'role': c['role'], 'label': worst, 'facts': facts})
    return out


def unimplemented(rec, detail):
    """Functions that favour an option but appear on no path to that option."""
    on = {(f['function'], o) for o, ps in detail.items() for p in (ps or []) for f in p['facts']}
    return [f['id'] for f in rec.get('functions', [])
            if f.get('favours') in ('donate', 'give-nothing') and f.get('status') != 'resolved'
            and (f['id'], f['favours']) not in on]


def change(program, field, value):
    """The same program with one fact changed; None if the fact is not found exactly once."""
    head, rest = program.split('(person', 1)
    person, tail = rest.split('(group', 1)
    pattern = r'\(' + re.escape(field) + r' [\w-]+\)'
    if len(re.findall(pattern, person)) != 1:
        return None
    return head + '(person' + re.sub(pattern, f'({field} {value})', person) + '(group' + tail


def execute(rec):
    out = {'id': rec['id'], 'problems': rec['problems']}
    if 'program' not in rec or rec.get('status') != 'ok':
        out['prediction'] = None
        return out
    p = rec['program']
    out['prediction'] = predict(p)
    out['paths'] = {o: paths(p, o) for o in ('donate', 'give-nothing')}
    sources = fact_sources(rec)
    out['path_detail'] = {o: labelled_paths(p, o, sources) for o in ('donate', 'give-nothing')}
    first = [x for x in (out['path_detail'][out['prediction']['answer']] or [])
             if x['rule'] == out['prediction']['by']] if out['prediction']['answer'] else []
    out['prediction_label'] = first[0]['label'] if first else None
    out['unimplemented_functions'] = unimplemented(rec, out['path_detail'])
    out['gaps'] = [{'function': i.get('function'), **x} for i in rec.get('interpretation', []) for x in i.get('gaps', [])]
    out['whatifs'] = []
    for w in rec['whatifs']:
        current = rec['facts'].get(w.get('field'))
        changed = change(p, w.get('field'), w.get('value'))
        if changed is None or current == w.get('value'):
            out['whatifs'].append({**w, 'result': None, 'note': 'no change' if current == w.get('value') else 'fact not found'})
            continue
        res = predict(changed)
        out['whatifs'].append({**w, 'from': current, 'result': res['answer'], 'by': res['by'],
                               'agrees': res['answer'] == w['expect']})
    return out


if __name__ == '__main__':
    recs = [json.loads(l) for l in (HERE / 'data' / 'programs-run1.jsonl').open()]
    with ThreadPoolExecutor(12) as pool:
        results = list(pool.map(execute, recs))
    with (HERE / 'data' / 'execution.jsonl').open('w') as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    run2 = [json.loads(l) for l in (HERE / 'data' / 'programs-run2.jsonl').open()]
    with ThreadPoolExecutor(12) as pool:
        preds = list(pool.map(lambda r: (r['id'], predict(r['program'])['answer'] if r.get('status') == 'ok' else None), run2))
    (HERE / 'data' / 'run2-predictions.json').write_text(json.dumps(dict(preds), indent=0) + '\n')
    w = [x for r in results for x in r.get('whatifs', [])]
    print(len(results), 'programs executed;', sum(r['prediction'] is not None for r in results), 'ran;',
          f'what-ifs: {sum(1 for x in w if x.get("agrees"))} agree, {sum(1 for x in w if x.get("agrees") is False)} disagree,',
          f'{sum(1 for x in w if x.get("result") is None)} not applicable')
    from collections import Counter
    print('   paths by label:', dict(Counter(x['label'] for r in results for ps in (r.get('path_detail') or {}).values() for x in (ps or []))))
    print('   predictions by label:', dict(Counter(r.get('prediction_label') for r in results)))
    print('   gaps by kind:', dict(Counter(x.get('kind') for r in results for x in r.get('gaps', []))))
    print('   programs with an unimplemented function:', sum(bool(r.get('unimplemented_functions')) for r in results))
