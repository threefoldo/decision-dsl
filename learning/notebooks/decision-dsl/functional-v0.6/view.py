"""Notebook commands for functional-v0.6 (lib/representation/functional-v0.6).

- `%%dsl NAME` runs the cell's program (DSL only) in Racket and keeps the result as NAME.
- `chains(NAME)` shows every chain: the rules fired in order, the facts about the person behind it (with turn, kind
  and words), and what the manager needs to know about it (statement, hypotheses, open amount, timing).
- `library_rules(NAME)` lists a library layer's rules; `layer(NAME)` shows a domain or scenario layer.
- `step(ID, 'evidence' | 'functions' | 'case' | 'review')` shows one pipeline step's record for one person.
- `decisions(ID)` shows the manager's decisions about one person.
"""
import json
import re
import subprocess
from pathlib import Path

from IPython import get_ipython
from IPython.display import HTML, Markdown, display

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RUNTIME = ROOT / 'lib/representation/functional-v0.6'
V5 = HERE.parent / 'functional-v0.5'
SETDIRS = {'discovery': {'inputs': V5 / 'data' / 'inputs', 'evidence': V5 / 'data' / 'evidence', 'functions': V5 / 'data' / 'functions',
                         'case': HERE / 'data' / 'discovery' / 'observations'},
           'heldout': {'inputs': HERE / 'data' / 'heldout' / 'inputs', 'evidence': HERE / 'data' / 'heldout' / 'evidence',
                       'functions': HERE / 'data' / 'heldout' / 'functions', 'case': HERE / 'data' / 'heldout' / 'observations'},
           'heldout-2': {k: HERE / 'data' / 'heldout-2' / v for k, v in (('inputs', 'inputs'), ('evidence', 'evidence'), ('functions', 'functions'), ('case', 'observations'))}}
PILOT = HERE
RERUN = HERE
CASE = SETDIRS['discovery']['case']
RUN = HERE / 'data'                                         # programs and results (notebook 02: data/; 03: data/run-03)


def use_run(case_dir, run_dir):
    """Notebook 03 on: read step 4 from data/CASE_DIR and results from data/RUN_DIR."""
    global CASE, RUN
    CASE, RUN = HERE / 'data' / case_dir, HERE / 'data' / run_dir
KINDS = [('events', 'event'), ('states', 'state'), ('beliefs', 'belief'), ('preferences', 'preference'), ('habits', 'habit'), ('biases', 'bias'), ('goals', 'goal'), ('relations', 'relation'), ('actions', 'action')]


def md(text):
    display(Markdown(text))


def table(headers, rows):
    # '$' is escaped: Jupyter reads text between two '$' as a formula ("$2 task payment ... $2")
    clean = lambda v: '—' if v is None or v == '' or v == [] else str(v).replace('|', '&#124;').replace('$', '&#36;').replace('\n', '<br>')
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
    reach = ', '.join(f'{x["option"]}: {x["chains"]}' for x in r['reachable'])
    b = r['binding_statement']
    print(f'Search ran. Distinct paths per option: {reach}.\n'
          f'Binding choice: {b["option"] + " (turn " + str(b["turn"]) + ")" if b else "none"}; '
          f'chains agreeing with it: {r["consistent_chains"]}; reasons the person gave for it: '
          f'{"; ".join(x.get("atom") or x.get("says", "") for x in r.get("stated_reasons", [])) or "none"}.  Kept as `{name}`.')


if get_ipython() is not None:
    get_ipython().register_magic_function(dsl, 'cell', 'dsl')


STATUS = {'consistent': '✓ agrees with the statement', 'contradicts the statement': '✗ contradicts the statement',
          'conflicts with an approval': '✗ conflicts with an approval'}


def chains(r, option=None, only=None):
    """only='consistent' shows only chains that agree with the statement."""
    if r['status'] != 'ok':
        md(f'**Rejected.** {r["reason"]}')
        return
    shown = [c for c in r['chains'] if option in (None, c['option']) and (only is None or c['status'] == only)]
    if not shown:
        md('**No chain** reaches ' + (option or 'any option') + '.')
    for n, c in enumerate(shown, 1):
        notes = []
        if c['assumes']:
            notes.append('assumes ' + '; '.join(f'`{a["fact"]}` {a["assumed"]}' for a in c['assumes']))
        notes.append(f'leaves open: {", ".join(c["open_with"])}' if c['open_with'] else 'picks this option')
        if c['said_after_the_choice']:
            notes.append('rests on an **event after the choice**: ' + ', '.join(f'`{x}`' for x in c['said_after_the_choice']))
        if c['voiced_after_the_choice']:
            notes.append('voiced after the choice: ' + ', '.join(f'`{x}`' for x in c['voiced_after_the_choice']))
        if c['from_a_statement']:
            notes.append('uses **the statement\'s own words**: ' + ', '.join(f'`{x}`' for x in c['from_a_statement']))
        st = c.get('strength')
        if isinstance(st, dict):
            notes.append(('**strongest** · ' if c.get('strongest') else '') + 'strength: '
                         + ('through the stated reason ' + ', '.join(f'`{x}`' for x in st['through_reason']) if st['through_reason'] else 'not through a stated reason')
                         + f'; {"clean" if st["clean"] else "rests on the choice\'s words or a later event"}; open readings {st["open_readings"]}; '
                         + f'backed by {st["corroboration"]} evidence item(s)')
        md(f'**Chain {n} → {c["option"]}** · {STATUS[c["status"]]}<br>' + ' · '.join(notes))
        table(['step', 'rule', 'what it says', 'uses', 'result'],
              [[i, s['rule'], s['says'], '<br>'.join(f'`{u}`' for u in s['uses'] if not u.startswith('(option ')),
                f'`{s["add"]}`' if 'add' in s else f'**chooses {s["choose"]}**'] for i, s in enumerate(c['steps'], 1)])
        people = [f for f in c['facts'] if f['kind'] == 'person']
        if people:
            table(['fact about the person', 'kind', 'turn', 'their words', 'because'],
                  [[f'`{f["fact"]}`', f.get('category'), f['turn'], f['words'], '<br>'.join(f'`{b}`' for b in f.get('because') or [])] for f in people])


def _lines(folder):
    out = {}
    dirs = [SETDIRS[s][folder] for s in SETDIRS] if folder in SETDIRS['discovery'] else [PILOT / 'data' / folder]
    for f in sorted(x for d in dirs for x in d.glob('*.jsonl')):
        for l in f.open():
            if l.strip():
                r = json.loads(l)
                out[str(r['id'])] = r
    return out


def conversation(cid):
    """Compact: one row per exchange (a persuader turn and the reply after it), small type, the persuader in grey."""
    import html
    turns = []
    for l in _lines('inputs')[cid]['conversation'].split('\n'):
        m = re.match(r'(\d+) (persuader|persuadee): (.*)', l)
        if m:
            turns.append((int(m.group(1)), m.group(2), html.escape(m.group(3))))
    rows, i = [], 0
    while i < len(turns):
        n, who, text = turns[i]
        if who == 'persuader' and i + 1 < len(turns) and turns[i + 1][1] == 'persuadee':
            rows.append((f'{n}–{turns[i + 1][0]}', text, turns[i + 1][2]))
            i += 2
        else:
            rows.append((str(n), text if who == 'persuader' else '', text if who == 'persuadee' else ''))
            i += 1
    cell = 'padding:1px 6px;vertical-align:top;border-bottom:1px solid #eee;text-align:left'
    body = ''.join(f'<tr><td style="{cell};color:#999;white-space:nowrap">{t}</td><td style="{cell};color:#888">{a}</td>'
                   f'<td style="{cell}">{b}</td></tr>' for t, a, b in rows)
    display(HTML(f'<table style="font-size:12px;line-height:1.3;border-collapse:collapse;width:100%;table-layout:fixed">'
                 f'<colgroup><col style="width:4.5em"><col style="width:46%"><col></colgroup>'
                 f'<tr><th style="{cell}">#</th><th style="{cell}">persuader</th><th style="{cell}">persuadee (decides)</th></tr>'
                 f'{body}</table>'))


def step(cid, name):
    if name == 'evidence':
        r = _lines('evidence')[cid]
        table(['id', 'turn', 'speaker', 'type', 'kind', 'words'],
              [[e['id'], e.get('turn'), e.get('speaker'), e.get('type'), e.get('kind'), e.get('words')] for e in r['evidence']])
        md(f'Types with no item: {", ".join(r.get("unknown", [])) or "none"}.')
    elif name == 'functions':
        r = _lines('functions')[cid]
        table(['id', 'name', 'what it did', 'favours', 'evidence', 'status'],
              [[f['id'], f['name'], f['does'], f.get('favours'), ', '.join(f['evidence']), f['status']] for f in r['functions']])
    elif name == 'case':
        r = _lines('case')[cid]
        ev = {e['id']: e for e in _lines('evidence')[cid]['evidence']}
        for plural, kind in KINDS:
            items = sorted(r.get(plural) or [], key=lambda x: ev.get(x['evidence'], {}).get('turn') or 0)
            if not items:
                md(f'**{plural}**: none')
                continue
            md(f'**{plural}** ({len(items)})')
            table(['turn', kind, 'their words', 'because (the cause they give)', 'other reading'],
                  [[ev.get(x['evidence'], {}).get('turn'), f'`{x["atom"]}`', ev.get(x['evidence'], {}).get('words'),
                    '<br>'.join(f'`{b}`' for b in x.get('because') or []),
                    x.get('hypothesis') or (f'`{x["alternative"]}`' if x.get('alternative') else '')] for x in items])
        st = r.get('statements', {})
        md('**statements**: the participants\' own declarations about this decision, taken as said; no rule reads them')
        W = lambda x: ev.get(x['evidence'], {}).get('words')
        T = lambda x: ev.get(x['evidence'], {}).get('turn')
        rows = [[T(c), 'choice', c.get('by', 'person'), f'**{c["option"]}**', W(c)] for c in st.get('choice', [])]
        rows += [[T(x), 'reason', 'person', f'for the choice at {x["for"]}: ' + (f'`{x["atom"]}`' if x.get('atom') else x.get('says', '')), W(x)] for x in st.get('reason', [])]
        rows += [[T(x), 'judgment', 'person', f'`{x["atom"]}`', W(x)] for x in st.get('judgment', [])]
        rows += [[T(x), 'claim', x.get('by', 'person'), f'`{x["atom"]}`' if x.get('atom') else x.get('says', ''), W(x)] for x in st.get('claim', [])]
        table(['turn', 'statement', 'by', 'what', 'their words'], sorted(rows, key=lambda r: r[0] or 0))
        if r.get('gaps'):
            table(['gap', 'function', 'note'], [[g['kind'], g['function'], g['note']] for g in r['gaps']])
    elif name == 'review':
        r = _lines('review')[cid]
        for key in ('misreadings', 'conflicts'):
            items = r.get(key) or []
            if items:
                md(f'**{key.capitalize()}**')
                table(list(items[0].keys()), [[json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v for v in it.values()] for it in items])
        if r.get('open_amount'):
            md(f'**Open amount.** {r["open_amount"]}')


def decisions(cid=None, step_name=None):
    rows = []
    for l in (HERE / 'decisions.jsonl').open():
        d = json.loads(l)
        if (cid is None or cid in d['id'].split(',') or d['id'] == 'all') and step_name in (None, d['step']):
            rows.append(d)
    table(['step', 'question', 'chosen', 'why'], [[d['step'], d['question'], d['chosen'] + (f' · **{d["verdict"]}**' if 'verdict' in d else ''), d['why']] for d in rows])


def _form_at(text, i):
    depth = 0
    for j in range(i, len(text)):
        depth += {'(': 1, ')': -1}.get(text[j], 0)
        if depth == 0:
            return text[i:j + 1]


def library_rules(name='general-v11'):
    text = (RUNTIME / 'library' / f'{name}.dsl').read_text()
    rows, section = [], ''
    for m in re.finditer(r';; -{10,} ([^\n]+)|\(rule ([\w-]+)', text):
        if m.group(1):
            section = m.group(1).strip()
            continue
        form = _form_at(text, m.start())
        says = re.search(r'\(says "([^"]*)"\)', form).group(1)
        body = lambda key: ' '.join(_form_at(form, form.index(f'({key} '))[len(key) + 2:-1].split())
        rows.append([section, m.group(2), says, f'`{body("when")}`', f'`{body("then")}`'])
    table(['kind', 'rule', 'says', 'when (conditions)', 'then (action)'], rows)


def layer(name):
    md('```racket\n' + (RUNTIME / 'library' / f'{name}.dsl').read_text().strip() + '\n```')
