"""functional-v0.5 on the agents pilot's records (functional-v0.4-agents-pilot-02). Nothing is re-extracted.

    python3 build.py convert     # data/case/: the pilot's step-4 records, one list per kind (the v0.5 format)
    python3 build.py run         # data/programs/<id>.dsl (v0.5 syntax) and data/results.jsonl

The v0.5 case record (what the agent decision-case-knowledge writes from now on):
    {"id": "...",
     "events": [...], "states": [...], "beliefs": [...], "preferences": [...], "habits": [...], "biases": [...],
         each item {"atom": "(pred ...)", "function": "F2", "evidence": "E6", "hypothesis": null, "alternative": null}
     "statements": {"choice": [{"option": "...", "evidence": "E9"}], "approval": [{"atom": "(approves ...)", "evidence": "E4"}]},
     "gaps": [...], "carried": [...], "notes": "..."}
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / 'functional-v0.4-agents-pilot-02'
RUNTIME = HERE.parents[3] / 'lib/representation/functional-v0.5'
KINDS = [('events', 'event'), ('states', 'state'), ('beliefs', 'belief'), ('preferences', 'preference'), ('habits', 'habit'), ('biases', 'bias')]
LIB = 'pfg-donation-v4'


def lines(folder):
    out = {}
    for f in sorted(folder.glob('*.jsonl')):
        for l in f.open():
            if l.strip():
                r = json.loads(l)
                out[str(r['id'])] = r
    return out


def convert():
    out = HERE / 'data' / 'case'
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted((PILOT / 'data' / 'case').glob('*.jsonl')):
        with (out / f.name).open('w') as w:
            for cid, r in lines(f.parent).items():
                if not any(json.loads(l)['id'] == cid for l in f.open() if l.strip()):
                    continue
                rec = {'id': cid}
                for plural, kind in KINDS:
                    rec[plural] = [{k: x.get(k) for k in ('atom', 'function', 'evidence', 'hypothesis', 'alternative')}
                                   for x in r.get('facts', []) if x.get('category') == kind]
                rec['statements'] = {'choice': [{'option': t['option'], 'evidence': t['evidence']} for t in r.get('targets', [])],
                                     'approval': [{'atom': s['atom'], 'evidence': s['evidence']} for s in r.get('statements', [])]}
                for k in ('gaps', 'carried', 'notes'):
                    rec[k] = r.get(k, [] if k != 'notes' else '')
                w.write(json.dumps(rec, ensure_ascii=False) + '\n')
    print('converted', sum(1 for f in out.glob('*.jsonl') for _ in f.open()), 'records')


def q(s):
    return '"' + (s or '').replace('\\', '\\\\').replace('"', "'") + '"'


def program(case, evidence):
    ev = {e['id']: e for e in evidence['evidence']}
    def tail(eid):
        e = ev.get(eid, {})
        turn = f' (turn {e["turn"]})' if isinstance(e.get('turn'), int) else ''
        return f'(words {q(e.get("words"))}) (evidence {eid}){turn}'
    out = [f'(decision donation-{case["id"]}', f'  (uses {LIB})']
    for plural, kind in KINDS:
        items = case.get(plural) or []
        if not items:
            continue
        items = sorted(items, key=lambda x: ev.get(x['evidence'], {}).get('turn') or 0)
        out.append(f'  ({plural}')
        for x in items:
            h = f' (hypothesis {q(x["hypothesis"])})' if x.get('hypothesis') else ''
            a = f' (alternative {x["alternative"]})' if x.get('hypothesis') and x.get('alternative') else ''
            out.append(f'    ({kind} {x["atom"]} {tail(x["evidence"])}{h}{a})')
        out[-1] += ')'
    st = case.get('statements', {})
    lines_ = [f'    (choice {"(one-of donate-all donate-a-little)" if c["option"] == "donate" else c["option"]} {tail(c["evidence"])})'
              for c in st.get('choice', [])] + [f'    (approval {a["atom"]} {tail(a["evidence"])})' for a in st.get('approval', [])]
    if lines_:
        out.append('  (statements')
        out += lines_
        out[-1] += ')'
    out[-1] += ')'
    return '\n'.join(out) + '\n'


def run():
    case, evidence = lines(HERE / 'data' / 'case'), lines(PILOT / 'data' / 'evidence')
    ids = json.loads((PILOT / 'data' / 'ids.json').read_text())['ids']
    (HERE / 'data' / 'programs').mkdir(parents=True, exist_ok=True)
    with (HERE / 'data' / 'results.jsonl').open('w') as f:
        for cid in ids:
            text = program(case[cid], evidence[cid])
            (HERE / 'data' / 'programs' / f'{cid}.dsl').write_text(text)
            r = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True, cwd=RUNTIME).stdout
            r = json.loads(r) if r.strip() else {'status': 'rejected', 'reason': 'no output'}
            if r['status'] != 'ok':
                print(cid, r['reason'][:200])
            f.write(json.dumps({'id': cid, 'run': r}, ensure_ascii=False) + '\n')
    print('ran', len(ids))


if __name__ == '__main__':
    {'convert': convert, 'run': run}[sys.argv[1]]()
