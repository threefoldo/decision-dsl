"""Notebook commands for the search-v0.4 tutorial. Loaded by each lesson's setup cell.

- `%%dsl NAME` runs the cell's DSL in Racket (lib/representation/search-v0.4/run.rkt) and keeps the result as NAME.
  The cell holds only DSL. A rejected program is shown with its reason, not raised: some lessons are about
  rejection. An `(explain ...)` cell is run after the last program cell with the same name.
- `show(NAME)` displays what a program concluded, or what a search found.
- `%%check_understanding` checks answers such as `prediction = B` against this lesson's questions (questions.json),
  offline.
"""
import json
import re
import subprocess
from pathlib import Path

from IPython import get_ipython
from IPython.display import Markdown, display

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parents[3] / 'lib/representation/search-v0.4/run.rkt'
QUESTIONS = json.loads((HERE / 'questions.json').read_text())
_programs = {}
_lesson = {'id': None}


def start(lesson):
    _lesson['id'] = lesson


def md(text):
    display(Markdown(text))


def table(headers, rows):
    clean = lambda v: '—' if v is None else str(v).replace('|', '&#124;').replace('\n', '<br>')
    md('\n'.join(['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers)] +
                 ['| ' + ' | '.join(clean(v) for v in r) + ' |' for r in rows]))


# ---------------------------------------------------------------- running DSL

def run_dsl(text):
    name = re.match(r'\s*\(decision ([^\s()]+)', text)
    if name:
        _programs[name.group(1)] = text
    else:
        target = re.match(r'\s*\(explain ([^\s()]+)', text)
        if target and target.group(1) in _programs:
            text = _programs[target.group(1)] + '\n' + text
    done = subprocess.run(['racket', str(RUNNER)], input=text, text=True, capture_output=True, cwd=HERE, timeout=120)
    return json.loads(done.stdout) if done.stdout.strip() else {'status': 'rejected', 'reason': done.stderr.strip()}


def dsl(line, cell):
    """%%dsl NAME: run the cell's DSL in Racket and keep the result as NAME."""
    name = line.strip() or 'result'
    result = run_dsl(cell)
    get_ipython().user_ns[name] = result
    if result['status'] != 'ok':
        print(f'Rejected: {result["reason"]}\n(kept as `{name}`)')
    elif result['mode'] == 'explain':
        print(f'Search ran: ' + ', '.join(f'{d["label"]}: {d["outcome"]}' for d in result['decisions'])
              + f'.  Kept as `{name}`; show({name}) for every candidate.')
    else:
        print('Program ran. ' + '; '.join(f'{d["label"]}: {d["answer"] if d["answer"] is not None else "no answer"}'
                                         for d in result['decisions']) + f'.  Kept as `{name}`; show({name}) for details.')


def show(result, uses=False):
    """What a program concluded (each rule, then the policy's answer), or what a search found (each candidate)."""
    if result['status'] != 'ok':
        md(f'**Rejected.** {result["reason"]}')
        return
    if result.get('replay'):
        table(['rule', 'earlier trials it replays correctly'],
              [[r['rule'], f'{r["replayed"]} of {r["of"]}'] for r in result['replay']])
    for d in result['decisions']:
        if len(result['decisions']) > 1:
            md(f'**{d["label"]}**')
        if result['mode'] == 'explain':
            md(f'Observed: **{d["observed"]}**')
            table(['candidate (search order)', 'role', 'gives', 'status'] + (['facts it used'] if uses else []),
                  [[c['label'], c['role'], c['answer'], c['status']] + (['; '.join(c['uses'])] if uses else [])
                   for c in d['candidates']])
            md(f'**{d["outcome"]}.** {d["verdict"]}')
        else:
            table(['rule', 'answer', 'status', 'what it computed'] + (['facts it used'] if uses else []),
                  [[r['rule'], r['answer'], r['status'], '; '.join(r['trace']) or '—'] + (['; '.join(r['uses'])] if uses else [])
                   for r in d['rules']])
            md(f'**The program\'s answer: {d["answer"] if d["answer"] is not None else "none"}.** {d["note"]}')


# ---------------------------------------------------------------- questions

def check_understanding(line, cell):
    """%%check_understanding: lines like `prediction = B`; feedback for each answered question."""
    qs = QUESTIONS[_lesson['id']]
    for m in re.finditer(r'^\s*(\w+)\s*=\s*(\S+)\s*$', cell, re.M):
        key, letter = m.group(1), m.group(2).strip('\'"').upper()
        if key not in qs:
            print(f'{key}: no such question in this lesson.')
        elif letter == '?':
            print(f'{key}: not answered yet. Replace ? with A, B or C.')
        elif letter not in qs[key]['feedback']:
            print(f'{key}: answer with A, B or C.')
        else:
            verdict = 'Correct.' if letter == qs[key]['answer'] else 'Reconsider.'
            print(f'{key} = {letter}: {verdict} {qs[key]["feedback"][letter]}')


if get_ipython() is not None:
    get_ipython().register_magic_function(dsl, 'cell', 'dsl')
    get_ipython().register_magic_function(check_understanding, 'cell', 'check_understanding')


def show_events(path, upto=None):
    """The draws in an events file, in trial order (display only)."""
    rows = sorted(json.loads((HERE / path).read_text())['trials'], key=lambda t: t['trial'])
    table(['trial', 'deck', 'won', 'lost', 'net'],
          [[t['trial'], t['deck'], t['won'], t['lost'], t['won'] - t['lost']] for t in rows if upto is None or t['trial'] <= upto])
