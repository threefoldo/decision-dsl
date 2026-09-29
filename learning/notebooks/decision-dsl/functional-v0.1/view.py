"""Notebook commands for functional-v0.1 (lib/representation/functional-v0.1).

- `%%dsl NAME` runs the cell's program (DSL only) in Racket and keeps the result as NAME.
- `chains(NAME)` shows every chain the search found: the rules fired, in order, and the person's words behind each
  fact it used, plus what it assumes.
- `blocked(NAME)` shows the rules that could not fire because something about the person is unknown.
- `library_rules()` lists the shared library's rules.
"""
import json
import re
import subprocess
from pathlib import Path

from IPython import get_ipython
from IPython.display import Markdown, display

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RUNTIME = ROOT / 'lib/representation/functional-v0.1'


def md(text):
    display(Markdown(text))


def table(headers, rows):
    clean = lambda v: '—' if v is None or v == '' else str(v).replace('|', '&#124;').replace('\n', '<br>')
    md('\n'.join(['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers)] +
                 ['| ' + ' | '.join(clean(v) for v in r) + ' |' for r in rows]))


def run(text):
    out = subprocess.run(['racket', str(RUNTIME / 'run.rkt')], input=text, capture_output=True, text=True, cwd=RUNTIME).stdout
    return json.loads(out) if out.strip() else {'status': 'rejected', 'reason': 'no output'}


def dsl(line, cell):
    name = line.strip() or 'result'
    r = run(cell)
    get_ipython().user_ns[name] = r
    if r['status'] != 'ok':
        print(f'Rejected: {r["reason"]}')
        return
    reach = ', '.join(f'{x["option"]}: {x["chains"]} chain(s)' for x in r['reachable'])
    p = r['prediction']
    print(f'Search ran. {reach}.\nPrediction: {p["answer"] or "none"} ({p["note"]}).  Kept as `{name}`.')


if get_ipython() is not None:
    get_ipython().register_magic_function(dsl, 'cell', 'dsl')


def chains(r, option=None):
    if r['status'] != 'ok':
        md(f'**Rejected.** {r["reason"]}')
        return
    shown = [c for c in r['chains'] if option in (None, c['option'])]
    if not shown:
        md('**No chain** reaches ' + (option or 'any option') + '.')
    for n, c in enumerate(shown, 1):
        assumes = '; '.join(f'`{a["fact"]}` is **{a["assumed"]}** (other reading: {a["other_reading"]})' for a in c['assumes'])
        status = c.get('status')
        tag = '' if status is None else (' · ✓ agrees with the statement' if status == 'consistent' else ' · ✗ **contradicts the statement: excluded**')
        md(f'**Chain {n} → {c["option"]}**{tag} · {c["person_facts"]} fact(s) about the person'
           + (f' · assumes {assumes}' if assumes else ''))
        table(['step', 'rule', 'what it says', 'uses', 'result'],
              [[i, s['rule'], s['says'], '<br>'.join(f'`{u}`' for u in s['uses']),
                f'adds `{s["add"]}`' if 'add' in s else f'**chooses {s["choose"]}**'] for i, s in enumerate(c['steps'], 1)])
        people = [f for f in c['facts'] if f['kind'] == 'person']
        if people:
            table(['fact about the person', 'their words', 'evidence'], [[f'`{f["fact"]}`', f['words'], f['evidence']] for f in people])
    for t in r['targets']:
        md(f'Target, what the person said they would do: **{t["option"]}** ("{t["words"]}"). '
           f'Chains that reproduce it: **{t["reproduced_by"]}**.')


def blocked(r):
    rows = [[b['rule'], b['action'], ', '.join(f'`{x}`' for x in b['needs'])] for b in r.get('blocked_rules', [])]
    if rows:
        table(['rule that could not fire', 'would', 'needs (unknown about the person)'], rows)
    else:
        md('No rule was blocked by missing information.')


def _form_at(text, i):
    """The balanced (...) form starting at text[i]."""
    depth = 0
    for j in range(i, len(text)):
        depth += {'(': 1, ')': -1}.get(text[j], 0)
        if depth == 0:
            return text[i:j + 1]


def library_rules(name='general-v1'):
    text = (RUNTIME / 'library' / f'{name}.dsl').read_text()
    rows = []
    for m in re.finditer(r'\(rule ([\w-]+)', text):
        form = _form_at(text, m.start())
        says = re.search(r'\(says "([^"]*)"\)', form).group(1)
        body = lambda key: ' '.join(_form_at(form, form.index(f'({key} '))[len(key) + 2:-1].split())
        rows.append([m.group(1), says, f'`{body("when")}`', f'`{body("then")}`'])
    table(['rule', 'says', 'when (conditions)', 'then (action)'], rows)
