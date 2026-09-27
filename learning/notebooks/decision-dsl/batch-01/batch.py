"""Shared Python for the batch-01 notebooks: runs DSL cells in Racket, then shows context, outcome and evaluation.

A cell that starts with `%%dsl NAME` holds only DSL (grammar search-v0.4): a program, or an `(explain NAME
(observed ...))` search over a program defined in an earlier cell. It runs in Racket
(lib/representation/search-v0.4/run.rkt), and the result is stored in the Python variable NAME. A program never
sees the outcome; only the explain cell, written after the outcome is shown, names it.
"""
import json
import subprocess
from pathlib import Path

from IPython import get_ipython
from IPython.display import Markdown, display

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parents[3] / 'lib/representation/search-v0.4/run.rkt'
AUDIT = HERE.parents[3] / 'design/search-v2.4/grammar-v0.2-review/TRIPLET-SOURCE-AUDIT.json'
import re
_programs = {}     # decision name -> text of the latest program cell with that name
DATA = HERE / 'data'
SATFIN = {1: 'pretty-well-satisfied', 2: 'more-or-less-satisfied', 3: 'not-satisfied-at-all'}
VOTE = {'biden': 'biden', 'trump': 'trump', 'other candidate': 'other-candidate'}


# ---------------------------------------------------------------- running a DSL cell

def run_dsl(text):
    name = re.match(r'\s*\(decision ([^\s()]+)', text)
    if name:
        _programs[name.group(1)] = text
    elif re.match(r'\s*\(explain ', text):
        text = '\n'.join(_programs.values()) + '\n' + text
    done = subprocess.run(['racket', str(RUNNER)], input=text, text=True, capture_output=True,
                          cwd=HERE, timeout=120)
    result = json.loads(done.stdout) if done.stdout.strip() else {'status': 'rejected', 'reason': done.stderr}
    if result['status'] != 'ok':
        raise ValueError('The DSL program was rejected: ' + result['reason'])
    return result


def dsl(line, cell):
    """%%dsl NAME: run the cell's DSL program in Racket and keep what it concludes as NAME."""
    name = line.strip() or 'result'
    result = run_dsl(cell)
    get_ipython().user_ns[name] = result
    if result['mode'] == 'explain':
        outcomes = [d['outcome'] for d in result['decisions']]
        counts = ', '.join(f'{outcomes.count(k)} {k}' for k in ('explained', 'unresolved', 'no path') if k in outcomes)
        print(f'The search ran (grammar {result["grammar"]}) over {len(outcomes)} observed '
              f'answer{"s" if len(outcomes) > 1 else ""}: {counts}.  Kept as `{name}`.')
        return
    answers = [d['answer'] for d in result['decisions']]
    shown = [str(a) if a is not None else ('conflict' if d['note'].startswith('conflict') else 'undecided (tie)')
             for a, d in zip(answers, result['decisions'])]
    print(f'The program ran (grammar {result["grammar"]}). Its answer{"s" if len(answers) > 1 else ""}: '
          + ', '.join(shown) + f'.  Kept as `{name}`.')


if get_ipython() is not None:
    get_ipython().register_magic_function(dsl, 'cell', 'dsl')


# ---------------------------------------------------------------- data

def context(sample):
    return json.loads((DATA / f'{sample}-context.json').read_text())


def outcome(sample):
    """The recorded answers, as the same labels the program uses."""
    o = json.loads((DATA / 'outcomes.json').read_text())[sample]
    ctx = context(sample)
    if ctx['kind'] == 'odd-one-out':
        return [x.replace(' ', '-') for x in o]
    if ctx['kind'] == 'card-decks':
        return o
    if ctx['kind'] == 'gss-vote':
        return [VOTE.get(o, o)]
    if ctx['kind'] == 'gss-satisfaction':
        return [SATFIN[o['satfin']]]
    return [o[k] for k in ctx['hidden']]


def md(text):
    display(Markdown(text))


def table(headers, rows):
    clean = lambda v: str(v).replace('|', '&#124;').replace('\n', '<br>')
    md('\n'.join(['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers)] +
                 ['| ' + ' | '.join(clean(v) for v in r) + ' |' for r in rows]))


# ---------------------------------------------------------------- context

def instructions(sample):
    """The instructions this participant was shown, verbatim (data/instructions.json, from record_instructions.py)."""
    return json.loads((DATA / 'instructions.json').read_text())[sample]['instructions']


def other_people(sample):
    """Samples 01-02: the group's responses per person, from the review's audit of the source (design/search-v2.4)."""
    c = context(sample)
    episodes = json.loads(AUDIT.read_text())['episodes'][sample]
    others = sorted((e for e in episodes if e['participant'] != c['participant']), key=lambda e: (e['participant'], e['trial']))
    first = {}
    for e in others:
        first.setdefault(e['participant'], e['picked'])
    counts = {}
    for x in first.values():
        counts[x] = counts.get(x, 0) + 1
    return len(others), len(first), counts


def show_context(sample):
    c = context(sample)
    kind = c['kind']
    if kind == 'odd-one-out':
        md('**Instructions shown to the participant** (Psych-101, `hebart2023things`, verbatim):\n\n> '
           + instructions(sample).replace('\n', ' '))
        table(['trial', 'objects shown'], [[i + 1, ', '.join(t['objects'])] for i, t in enumerate(c['trials'])])
        if c['group']:
            g = c['group']
            responses, people, first = other_people(sample)
            md(f'**What other people picked.** The program\'s group counts **{responses} responses**, not {responses} '
               f'people: they come from **{people} other people**, most of whom saw this triplet twice. (The frozen '
               f'context calls them "{g["description"]}"; that wording is wrong.)')
            table(['object', 'responses (as in the program)', 'people, counting each person\'s first response'],
                  [[o, n, first.get(o, 0)] for o, n in sorted(g['picked'].items(), key=lambda kv: -kv[1])])
        else:
            md('No one else was shown these exact triplets, so there is no group answer to compare with.')
    elif kind == 'card-decks':
        md('**Instructions shown to the participant** (Psych-101, `steingroever2015data`, verbatim):\n\n> '
           + instructions(sample).replace('\n', ' '))
        md('**Trials 1–20**, visible to the program (later trials are what it predicts). The data file the program '
           'reads holds all 30 draws, trials 21–30 included; the interpreter gives a rule predicting trial *t* only the '
           'draws before *t*. This is a documented exception to "context without targets", kept because the frozen '
           'files were built that way.')
        table(['trial', 'deck', 'won', 'lost', 'net'],
              [[t['trial'], t['deck'], int(t['won']), int(t['lost']), int(t['won'] - t['lost'])] for t in c['trials'][:20]])
        g = c['group']['share_choosing_bold_decks']
        md(f'**Group:** among {c["group"]["description"]}, the share drawing from a high-paying deck '
           f'(wins of 70 or more) at trials 21–30 was {min(g):.0%}–{max(g):.0%}: about half, so it gives no direction.')
    elif kind == 'gss-vote':
        md(f'**Survey question** (General Social Survey, {c["year"]}): *{c["question"]}*')
        table(['profile field', 'value'], list(c['profile'].items()))
        md('**How people like this respondent voted** (this respondent left out):')
        table(['group', 'people', 'Biden', 'Trump', 'someone else'],
              [[k, g['n'], g['shares'].get('biden', 0), g['shares'].get('trump', 0), g['shares'].get('other candidate', 0)]
               for k, g in c['groups'].items()])
    elif kind == 'gss-satisfaction':
        md(f'**Survey question** (General Social Survey 2021, R01 case {c["case"]}): *{c["question"]}*')
        keep = ['age', 'sex', 'degree', 'marital', 'childs', 'wrkstat', 'hrs1', 'income16', 'region', 'finalter']
        names = {'finalter': 'financial situation lately (got better / worse / stayed the same)', 'hrs1': 'hours worked last week',
                 'income16': 'family income', 'wrkstat': 'work', 'childs': 'children'}
        table(['profile field', 'value'], [[names.get(k, k), c['profile'].get(k)] for k in keep])
        md(f'**Middle income bracket** among 2022 and 2024 respondents: {c["median_income_bracket"]}.')
        table(['group', 'people', 'pretty well', 'more or less', 'not at all'],
              [[k, g['n'], g['shares'].get('pretty well satisfied', 0), g['shares'].get('more or less satisfied', 0),
                g['shares'].get('not satisfied at all', 0)] for k, g in c['groups'].items()])
    else:
        md(f'**Questionnaire** (IPIP Big Five, 2018 online release): 50 statements, each rated 1 = Disagree, 3 = '
           f'Neutral, 5 = Agree (2 and 4 have no label). This respondent is from {c["country"]} and spent '
           f'{c["seconds_on_page"]} seconds on the page of 50 statements.')
        md('**Five statements are hidden;** each has a related statement the respondent did rate:')
        t, v = c['statements'], c['visible_answers']
        table(['hidden statement', 'related statement', 'relation', 'rating of the related statement'],
              [[t[h], t[r['partner']], r['relation'], v[r['partner']]] for h, r in c['hidden'].items()])


# ---------------------------------------------------------------- conclusions, outcome, evaluation

def show_conclusions(result):
    if 'replay' in result:
        md('**Choosing the rule:** each rule replays trials 11–20, using only earlier trials each time.')
        table(['rule', 'trials replayed correctly'], [[r['rule'], f'{r["replayed"]} of {r["of"]}'] for r in result['replay']])
        md(f'The program uses **{result["chosen_rule"]}** for trials 21–30.')
    rows = []
    for d in result['decisions']:
        for r in d['rules']:
            rows.append([d['label'], r['rule'], r['answer'] if r['answer'] is not None else 'no single answer',
                         '; '.join(r['trace']) or '—'])
    table(['decision', 'rule', 'answer', 'what it computed'], rows)
    table(['decision', "program's answer", 'how'],
          [[d['label'], d['answer'] if d['answer'] is not None else 'undecided', d['note']] for d in result['decisions']])


def show_outcome(sample):
    c, o = context(sample), outcome(sample)
    if c['kind'] == 'ipip':
        table(['hidden statement', 'actual rating'], [[c['statements'][h], x] for h, x in zip(c['hidden'], o)])
    elif c['kind'] == 'card-decks':
        table(['trial'] + [str(t) for t in range(21, 31)], [['deck chosen'] + o])
    else:
        labels = [d for d in (range(1, len(o) + 1))]
        table(['decision', 'actual answer'], [[('trial ' + str(i)) if len(o) > 1 else 'the choice', x] for i, x in zip(labels, o)])


def evaluate(sample, result):
    c, o = context(sample), outcome(sample)
    ds = result['decisions']
    rows, hits, near = [], 0, 0
    for d, actual in zip(ds, o):
        ans = d['answer']
        reaching = [r['rule'] for r in d['rules'] if r['answer'] is not None and str(r['answer']) == str(actual)]
        tie_has_it = ans is None and any(r['status'].startswith('tie between') and str(actual) in r['status'].split()
                                         for r in d['rules'])
        conflict_has_it = ans is None and d['note'].startswith('conflict') and str(actual) in d['note']
        verdict = ('match' if ans is not None and str(ans) == str(actual) else
                   'tie that includes it' if tie_has_it else
                   'conflict that includes it' if conflict_has_it else 'miss')
        if c['kind'] == 'ipip' and ans is not None and abs(int(ans) - int(actual)) <= 1 and verdict == 'miss':
            verdict = 'off by one'
            near += 1
        hits += verdict == 'match'
        rows.append([d['label'], ans if ans is not None else 'undecided', actual, verdict, ', '.join(reaching) or 'none'])
    table(['decision', "program's answer", 'actual', 'verdict', 'rules that reach the actual answer'], rows)
    summary = f'**{hits} of {len(ds)}** answers match.'
    if c['kind'] == 'ipip':
        summary += f' {near} more are off by one point.'
    md(summary)
    baselines(sample, result)


def baselines(sample, result):
    c, o = context(sample), outcome(sample)
    if c['kind'] == 'card-decks':
        prev = [t['deck'] for t in c['trials'][19:29]]
        rep = sum(a == b for a, b in zip(prev, o))
        per_rule = {}
        for d, actual in zip(result['decisions'], o):
            for r in d['rules']:
                per_rule[r['rule']] = per_rule.get(r['rule'], 0) + (r['answer'] == actual)
        table(['comparison', 'correct of 10'],
              [['the program (its chosen rule)', sum(d['answer'] == a for d, a in zip(result['decisions'], o))]] +
              [[f'rule: {k}', v] for k, v in per_rule.items()] +
              [['repeat the previous choice', rep], ['guess one of four decks', '2.5 on average']])
    elif c['kind'] == 'ipip':
        g = c['group']['by_statement']
        mode = [max(g[h]['shares'], key=lambda k: g[h]['shares'][k]) for h in c['hidden']]
        rel = [next(r['answer'] for r in d['rules'] if r['rule'] == 'use-the-related-statement') for d in result['decisions']]
        table(['comparison', 'exact of 5', 'within one point of 5'],
              [['the program', *_score([d['answer'] for d in result['decisions']], o)],
               ['rule: use-the-related-statement', *_score(rel, o)],
               ['rule: side-with-the-group (country)', *_score([int(m) for m in mode], o)],
               ['always answer 3 (neutral)', *_score([3] * 5, o)]])
    elif c['kind'] in ('gss-vote', 'gss-satisfaction'):
        groups = c['groups']
        rows = []
        for name, g in groups.items():
            top = max(g['shares'], key=lambda k: g['shares'][k])
            rows.append([f'majority of: {name}', top, 'match' if (VOTE.get(top, top.replace(' ', '-')) == o[0]) else 'miss'])
        table(['comparison', 'answer', 'verdict'], rows)
    elif c['group']:
        g = c['group']['picked']
        top = max(g, key=g.get)
        responses, people, first = other_people(sample)
        md(f'For comparison: {g[top]} of {responses} responses from other people picked **{top}**; counting each of the '
           f'{people} other people once, {first.get(top, 0)} did. A random pick is right one time in three.')


def _score(pred, actual):
    return (sum(int(p) == int(a) for p, a in zip(pred, actual)),
            sum(abs(int(p) - int(a)) <= 1 for p, a in zip(pred, actual)))


def show_search(result):
    """Every candidate the search tried, what it gave, and whether it reaches what actually happened.

    A candidate is either the prediction's rule or an alternative hypothesis: a path found only by an alternative
    shows the library and evidence can produce the choice, not that the program predicted it."""
    for d in result['decisions']:
        if len(result['decisions']) > 1:
            md(f'**{d["label"]}** · actually: **{d["observed"]}**')
        rows = [[c['label'], c['role'], c['answer'] if c['answer'] is not None else '—', c['status'],
                 'yes' if c['answer'] == d['observed'] else 'no', '; '.join(c['trace']) or '—'] for c in d['candidates']]
        table(['candidate (search order)', 'role', 'gives', 'status', f'reaches {d["observed"]}?', 'what it computed'], rows)
        unreached = [o for o in d['options'] if o not in d['reachable']]
        md(f'{d["verdict"]}. Options some candidate reaches: {", ".join(d["reachable"]) or "none"}; '
           f'options no candidate reaches: {", ".join(unreached) or "none"}.')
    if len(result['decisions']) > 1:
        table(['decision', 'actually', 'outcome'], [[d['label'], d['observed'], d['outcome']] for d in result['decisions']])
        md(f'**{sum(bool(d["paths"]) for d in result["decisions"])} of {len(result["decisions"])}** observed answers are '
           'reached by at least one candidate.')
