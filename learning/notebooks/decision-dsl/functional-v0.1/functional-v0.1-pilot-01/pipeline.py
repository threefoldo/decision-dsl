"""Pilot steps 5–7: check each record, assemble its functional-v0.1 program, run the search, and summarize.
Problems are recorded, never repaired. Reads no outcome.

    python pipeline.py                     # general-v1: data/outputs -> data/programs, results.jsonl, summary.json
    python pipeline.py general-v2 v2       # general-v2: v2/data/outputs -> v2/data/...
    python pipeline.py general-v2 data     # the first run's records, unchanged, on general-v2 -> data/on-general-v2/
"""
import sys
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parents[3] / 'lib/representation/functional-v0.1'
LIBNAME = sys.argv[1] if len(sys.argv) > 1 else 'general-v1'
RUN = sys.argv[2] if len(sys.argv) > 2 else None
LIBRARY = (RUNTIME / 'library' / f'{LIBNAME}.dsl').read_text()
PREDS = {m.group(1): (int(m.group(2)), m.group(3)) for m in re.finditer(r'\(predicate ([\w-]+) (\d+) (\w+)', LIBRARY)}
RULES = re.findall(r'\(rule ([\w-]+)', LIBRARY)
OPTIONS = ('donate-all', 'donate-a-little', 'give-nothing')
TYPES = {'task', 'behaviour', 'verbal', 'order', 'context', 'intervention', 'cross-case', 'exception'}
FRAME = '''  (options
    (donate-all (costs task-pay) (serves helping-children-abroad))
    (donate-a-little (costs small-part) (serves helping-children-abroad))
    (give-nothing (costs nothing)))'''
WORLD = ['(part-of small-part task-pay)', '(small small-part)', '(kind-of helping-children-abroad helping-children)',
         '(kind-of helping-children-abroad charity)']
if LIBNAME not in ('general-v1', 'general-v2', 'general-v3', 'general-v4', 'general-v5'):
    WORLD = WORLD + ['(part-of task-pay money)']   # from v6: the task payment is part of the person's money


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()


def turns(conversation):
    out = {}
    for line in conversation.split('\n'):
        m = re.match(r'(\d+) (persuader|persuadee): (.*)', line)
        if m:
            out[int(m.group(1))] = (m.group(2), norm(m.group(3)))
    return out


def dsl_string(s):
    return '"' + s.replace('\\', '\\\\').replace('"', "'") + '"'


def check(rec, conv):
    p, T = [], turns(conv)
    ev = {e.get('id'): e for e in rec.get('evidence', [])}
    for e in ev.values():
        if e.get('type') not in TYPES:
            p.append(f'evidence {e.get("id")}: type {e.get("type")}')
        t = e.get('turn')
        if t is not None:
            if t not in T:
                p.append(f'evidence {e.get("id")}: no turn {t}')
            elif norm(e.get('words', '')) not in T[t][1]:
                p.append(f'evidence {e.get("id")}: words not in turn {t}')
            elif e.get('speaker') not in (None, T[t][0]):
                p.append(f'evidence {e.get("id")}: turn {t} is the {T[t][0]}, not the {e.get("speaker")}')
    missing = TYPES - {e.get('type') for e in ev.values()} - set(x for x in rec.get('unknown', []) if isinstance(x, str))
    if missing:
        p.append(f'evidence types neither found nor unknown: {sorted(missing)}')
    fn = {f.get('id'): f for f in rec.get('functions', [])}
    for f in fn.values():
        if not f.get('evidence') or any(x not in ev for x in f['evidence']):
            p.append(f'function {f.get("id")}: evidence {f.get("evidence")}')
    for x in rec.get('facts', []):
        m = re.fullmatch(r'\((\S+)((?: [\w-]+)*)\)', x.get('atom', ''))
        if not m:
            p.append(f'fact {x.get("atom")!r}: not (PREDICATE ARG ...)')
            continue
        name, args = m.group(1), m.group(2).split()
        if name not in PREDS:
            p.append(f'fact {x["atom"]}: {name} is not in the library')
        elif PREDS[name][1] != 'person':
            p.append(f'fact {x["atom"]}: {name} is a {PREDS[name][1]} predicate; extraction writes person facts only')
        elif PREDS[name][0] != len(args):
            p.append(f'fact {x["atom"]}: {name} takes {PREDS[name][0]} arguments')
        if x.get('function') not in fn:
            p.append(f'fact {x["atom"]}: function {x.get("function")} not in the specification')
        if x.get('evidence') not in ev:
            p.append(f'fact {x["atom"]}: evidence {x.get("evidence")} not in the matrix')
    for t in rec.get('targets', []):
        if t.get('option') not in OPTIONS + ('donate',) or t.get('evidence') not in ev:   # donate: amount not stated
            p.append(f'target {t}: option or evidence unknown')
    covered = {x.get('function') for x in rec.get('facts', [])} | {g.get('function') for g in rec.get('gaps', [])}
    stated = {t.get('evidence') for t in rec.get('targets', [])}     # a function that is the statement itself is carried by it
    covered |= {c.get('function') for c in rec.get('carried', []) if c.get('by') in ('end-state', 'task') and c.get('note')}
    covered |= {f.get('id') for f in fn.values() if set(f.get('evidence') or []) & stated}
    for f in fn.values():
        if f.get('status') != 'resolved' and f.get('id') not in covered:
            p.append(f'function {f.get("id")}: neither facts nor a gap')
    return p


def program(rec):
    ev = {e.get('id'): e for e in rec.get('evidence', [])}
    facts = []
    for x in rec.get('facts', []):
        e = ev.get(x.get('evidence'), {})
        h = f' (hypothesis {dsl_string(x["hypothesis"])})' if x.get('hypothesis') else ''
        facts.append(f'    (fact {x["atom"]} (words {dsl_string(e.get("words", ""))}) (evidence {x.get("evidence")}){h})')
    facts += [f'    (fact {w} (evidence world))' for w in WORLD]
    def target(t):   # the statement's turn decides which one binds; "donate" allows either amount
        e = ev.get(t['evidence'], {})
        opt = '(one-of donate-all donate-a-little)' if t['option'] == 'donate' else t['option']
        turn = f' (turn {e["turn"]})' if isinstance(e.get('turn'), int) else ''
        return f'    (target {opt} (words {dsl_string(e.get("words", ""))}) (evidence {t["evidence"]}){turn})'
    targets = [target(t) for t in rec.get('targets', []) if t.get('option') in OPTIONS + ('donate',)]
    return (f'(decision donation-{rec["id"]}\n  (uses {LIBNAME})\n'
            '  (asks "After the conversation, does the persuadee give all of the task payment, a small part, or nothing?")\n'
            f'{FRAME}\n  (facts\n' + '\n'.join(facts) + ')\n  (targets\n' + '\n'.join(targets) + ')\n'
            '  (answer-with most-specific-chain))\n')


def run(text):
    out = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True).stdout
    return json.loads(out) if out.strip() else {'status': 'rejected', 'reason': 'no output'}


if __name__ == '__main__':
    # where the records come from, and where results go
    if RUN in (None, 'data'):
        src = HERE / 'data'
        dst = HERE / 'data' if LIBNAME == 'general-v1' else HERE / 'data' / f'on-{LIBNAME}'
    else:
        src = dst = HERE / RUN / 'data'
    dst.mkdir(parents=True, exist_ok=True)
    convs = {json.loads(l)['id']: json.loads(l)['conversation'] for f in (HERE / 'data' / 'inputs').glob('*.jsonl') for l in f.open()}
    ids = json.loads((HERE / 'data' / 'ids.json').read_text())['ids']
    recs = {str(json.loads(l)['id']): json.loads(l) for f in (src / 'outputs').glob('*.jsonl') for l in f.open() if l.strip()}
    (dst / 'programs').mkdir(exist_ok=True)
    results = []
    for cid in ids:
        rec = recs.get(cid)
        if rec is None:
            results.append({'id': cid, 'problems': ['no output line']})
            continue
        text = program(rec)
        (dst / 'programs' / f'{cid}.dsl').write_text(text)
        r = run(text)
        results.append({'id': cid, 'problems': check(rec, convs[cid]), 'run': r})
    with (dst / 'results.jsonl').open('w') as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    ok = [r for r in results if r.get('run', {}).get('status') == 'ok']
    reach = lambda r: sum(x['chains'] for x in r['run']['reachable']) > 0
    fired = Counter(s['rule'] for r in ok for c in r['run']['chains'] for s in c['steps'])
    gaps = Counter(g.get('kind') for c in recs.values() for g in c.get('gaps', []))
    summary = {
        'conversations': len(ids), 'with output': len(recs), 'records with a problem': sum(bool(r.get('problems')) for r in results),
        'programs the runtime accepts': len(ok),
        'reach any option': sum(reach(r) for r in ok),
        'targets': sum(len(r['run']['targets']) for r in ok),
        'targets reproduced by a chain': sum(t['reproduced_by'] > 0 for r in ok for t in r['run']['targets']),
        'rival chains to different options': sum(sum(x['chains'] > 0 for x in r['run']['reachable']) > 1 for r in ok),
        'predictions': dict(Counter(str(r['run']['prediction']['answer']) for r in ok)),
        'rules fired (chains using them)': dict(fired.most_common()),
        'rules never fired': [x for x in RULES if x not in fired],
        'blocked needs': dict(Counter(n for r in ok for b in r['run']['blocked_rules'] for n in b['needs']).most_common()),
        'gaps by kind': dict(gaps),
        'facts by predicate': dict(Counter(re.match(r'\((\S+)', x['atom']).group(1) for c in recs.values() for x in c.get('facts', []) if x.get('atom', '').startswith('(')).most_common()),
        'hypothesis facts': sum(bool(x.get('hypothesis')) for c in recs.values() for x in c.get('facts', [])),
    }
    (dst / 'summary.json').write_text(json.dumps(summary, indent=1) + '\n')
    print(json.dumps(summary, indent=1))
