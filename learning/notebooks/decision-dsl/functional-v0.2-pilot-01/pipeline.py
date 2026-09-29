"""functional-v0.2 pilot: choose conversations, then check, assemble, run and summarize. No outcome is read.

    python pipeline.py choose 20261010         # 20 conversations nobody has read -> data/inputs/batch-*.jsonl
    python pipeline.py run pfg-donation-v1     # data/phase1 + data/phase2 -> data/<library>/

The checks are the functional-v0.1 pilots' (quotes in the cited turn and speaker, every evidence type, functions
citing evidence, coverage), plus v0.2's:
- each fact's category matches its predicate's;
- an event is never a plain hypothesis;
- statements use statement predicates;
- approvals are never facts.
"""
import json
import random
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
NB = HERE.parent
RUNTIME = HERE.parents[3] / 'lib/representation/functional-v0.2'
T3 = NB / 'process-test-03'
TYPES = {'task', 'behaviour', 'verbal', 'order', 'context', 'intervention', 'cross-case', 'exception'}
OPTIONS = ('donate-all', 'donate-a-little', 'give-nothing')


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()


def lines(folder):
    return {str(json.loads(l)['id']): json.loads(l) for f in sorted(folder.glob('*.jsonl')) for l in f.open() if l.strip()}


def library(name):
    """Predicates of the layered library: name -> (arity, kind, category)."""
    text = (RUNTIME / 'library' / f'{name}.dsl').read_text()
    m = re.search(r'\(extends ([\w-]+)\)', text)
    out = library(m.group(1)) if m else {}
    for p in re.finditer(r'\(predicate ([\w-]+) (\d+) (\w+)(?: \(category (\w+)\))?', text):
        out[p.group(1)] = (int(p.group(2)), p.group(3), p.group(4))
    return out


def choose(seed):
    subsets = json.loads((T3 / 'data' / 'subsets.json').read_text())
    seen = {str(json.loads(l)['id']) for f in (T3 / 'data' / 'claude' / 'outputs').glob('*.jsonl') for l in f.open() if l.strip()}
    seen |= {'1154', '2083', '4365'}
    for p in sorted(NB.glob('functional-v0.*-pilot-*')):
        if (p / 'data' / 'ids.json').exists():
            seen |= set(json.loads((p / 'data' / 'ids.json').read_text())['ids'])
    pool = [i for i in subsets['test'] if i not in seen]
    ids = sorted(random.Random(seed).sample(pool, 20), key=int)
    items = {json.loads(l)['id']: json.loads(l) for l in (T3 / 'data' / 'inputs.jsonl').open()}
    for d in ('inputs', 'phase1', 'phase2'):
        (HERE / 'data' / d).mkdir(parents=True, exist_ok=True)
    (HERE / 'data' / 'ids.json').write_text(json.dumps({'pool': len(pool), 'excluded': len(seen), 'seed': seed, 'ids': ids}, indent=1) + '\n')
    for b in range(3):
        with (HERE / 'data' / 'inputs' / f'batch-{b}.jsonl').open('w') as f:
            for i in ids[b * 7:(b + 1) * 7]:
                text = '\n'.join(f'{k} {t["speaker"]}: {t["text"]}' for k, t in enumerate(items[i]['dialogue'], 1))
                f.write(json.dumps({'id': i, 'conversation': text}, ensure_ascii=False) + '\n')
    print(len(pool), 'in the pool,', len(seen), 'excluded;', ids)


def check(rec, conv, preds):
    p, T = [], {}
    for line in conv.split('\n'):
        m = re.match(r'(\d+) (persuader|persuadee): (.*)', line)
        if m:
            T[int(m.group(1))] = (m.group(2), norm(m.group(3)))
    ev = {e.get('id'): e for e in rec.get('evidence', [])}
    for e in ev.values():
        t = e.get('turn')
        if t is not None and (t not in T or norm(e.get('words', '')) not in T[t][1]):
            p.append(f'evidence {e.get("id")}: words not in turn {t}')
    if TYPES - {e.get('type') for e in ev.values()} - set(x for x in rec.get('unknown', []) if isinstance(x, str)):
        p.append('evidence types neither found nor unknown')
    fn = {f.get('id'): f for f in rec.get('functions', [])}
    for x in rec.get('facts', []):
        m = re.fullmatch(r'\((\S+)((?: [\w-]+)*)\)', x.get('atom', ''))
        d = preds.get(m.group(1)) if m else None
        if not d or d[1] != 'person' or d[0] != len(m.group(2).split()):
            p.append(f'fact {x.get("atom")}: not a declared person predicate with that arity')
            continue
        if x.get('category') != d[2]:
            p.append(f'fact {x["atom"]}: category {x.get("category")} but the predicate is {d[2]}')
        if d[2] == 'event' and x.get('hypothesis') and not x.get('alternative'):
            p.append(f'fact {x["atom"]}: an event cannot be a plain hypothesis')
        if x.get('function') not in fn or x.get('evidence') not in ev:
            p.append(f'fact {x["atom"]}: function or evidence unknown')
    for s in rec.get('statements', []):
        m = re.fullmatch(r'\((\S+)[^)]*\)', s.get('atom', ''))
        if not m or preds.get(m.group(1), (0, ''))[1] != 'statement' or s.get('evidence') not in ev:
            p.append(f'statement {s.get("atom")}: not a statement predicate, or evidence unknown')
    for t in rec.get('targets', []):
        if t.get('option') not in OPTIONS + ('donate',) or t.get('evidence') not in ev:
            p.append(f'target {t}: option or evidence unknown')
    covered = {x.get('function') for x in rec.get('facts', [])} | {g.get('function') for g in rec.get('gaps', [])}
    covered |= {c.get('function') for c in rec.get('carried', []) if c.get('note')}
    stated = {t.get('evidence') for t in rec.get('targets', [])} | {s.get('evidence') for s in rec.get('statements', [])}
    covered |= {f.get('id') for f in fn.values() if set(f.get('evidence') or []) & stated}
    for f in fn.values():
        if f.get('status') != 'resolved' and f.get('id') not in covered:
            p.append(f'function {f.get("id")}: neither facts, gap, carried nor statement')
    return p


def q(s):
    return '"' + s.replace('\\', '\\\\').replace('"', "'") + '"'


def program(rec, lib):
    ev = {e.get('id'): e for e in rec.get('evidence', [])}
    facts = []
    for x in rec.get('facts', []):
        e = ev.get(x.get('evidence'), {})
        h = f' (hypothesis {q(x["hypothesis"])})' if x.get('hypothesis') else ''
        a = f' (alternative {x["alternative"]})' if x.get('hypothesis') and x.get('alternative') else ''
        facts.append(f'    (fact {x["atom"]} (words {q(e.get("words", ""))}) (evidence {x["evidence"]}){h}{a})')
    tg = []
    for t in rec.get('targets', []):
        e = ev.get(t.get('evidence'), {})
        opt = '(one-of donate-all donate-a-little)' if t['option'] == 'donate' else t['option']
        turn = f' (turn {e["turn"]})' if isinstance(e.get('turn'), int) else ''
        tg.append(f'    (target {opt} (words {q(e.get("words", ""))}) (evidence {t["evidence"]}){turn})')
    st = [f'    (approval {s["atom"]} (words {q(ev.get(s["evidence"], {}).get("words", ""))}) (evidence {s["evidence"]}))'
          for s in rec.get('statements', [])]
    return (f'(decision donation-{rec["id"]}\n  (uses {lib})\n  (asks "all of the task payment, a small part, or nothing?")\n'
            '  (facts\n' + '\n'.join(facts) + ')\n  (targets\n' + '\n'.join(tg) + ')\n  (statements\n' + '\n'.join(st) + ')\n'
            '  (answer-with most-specific-chain))\n')


def run(lib):
    preds = library(lib)
    convs = {json.loads(l)['id']: json.loads(l)['conversation'] for f in (HERE / 'data' / 'inputs').glob('*.jsonl') for l in f.open()}
    ids = json.loads((HERE / 'data' / 'ids.json').read_text())['ids']
    ph1, ph2 = lines(HERE / 'data' / 'phase1'), lines(HERE / 'data' / 'phase2')
    out = HERE / 'data' / lib
    (out / 'programs').mkdir(parents=True, exist_ok=True)
    results, recs = [], {}
    for cid in ids:
        if cid not in ph1 or cid not in ph2:
            results.append({'id': cid, 'problems': ['missing phase']})
            continue
        rec = {**ph1[cid], **{k: ph2[cid].get(k, []) for k in ('facts', 'targets', 'statements', 'gaps', 'carried')}, 'id': cid}
        recs[cid] = rec
        text = program(rec, lib)
        (out / 'programs' / f'{cid}.dsl').write_text(text)
        r = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True, cwd=RUNTIME).stdout
        results.append({'id': cid, 'problems': check(rec, convs[cid], preds), 'run': json.loads(r) if r.strip() else {'status': 'rejected'}})
    with (out / 'results.jsonl').open('w') as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    ok = [r for r in results if r.get('run', {}).get('status') == 'ok']
    stated = [r for r in ok if r['run']['binding_statement']]
    s = {
        'conversations': len(ids), 'records with a problem': sum(bool(r.get('problems')) for r in results),
        'programs the runtime accepts': len(ok),
        'with a statement of the choice': len(stated),
        'explained': sum(r['run']['consistent_chains'] > 0 for r in stated),
        'explained without an uncertain reading': sum(any(c['status'] == 'consistent' and not c['assumes'] for c in r['run']['chains']) for r in stated),
        'derivations': sum(r['run']['derivations'] for r in ok), 'distinct paths': sum(len(r['run']['chains']) for r in ok),
        'paths failing an approval': sum(c['status'] == 'conflicts with an approval' for r in ok for c in r['run']['chains']),
        'approval statements': sum(len(c.get('statements', [])) for c in recs.values()),
        'facts by category': dict(Counter(x.get('category') for c in recs.values() for x in c.get('facts', [])).most_common()),
        'alternatives': sum(bool(x.get('alternative')) for c in recs.values() for x in c.get('facts', [])),
        'hypotheses': sum(bool(x.get('hypothesis')) for c in recs.values() for x in c.get('facts', [])),
        'gaps': dict(Counter(g.get('kind') for c in recs.values() for g in c.get('gaps', []))),
        'predictions': dict(Counter(str(r['run']['prediction']['answer']) for r in ok)),
    }
    (out / 'summary.json').write_text(json.dumps(s, indent=1) + '\n')
    print(json.dumps(s, indent=1))
    for r in results:
        if r.get('problems') or r.get('run', {}).get('status') != 'ok':
            print('  ', r['id'], r.get('problems', [])[:3], r.get('run', {}).get('reason', '')[:120])


if __name__ == '__main__':
    {'choose': lambda: choose(int(sys.argv[2])), 'run': lambda: run(sys.argv[2])}[sys.argv[1]]()
