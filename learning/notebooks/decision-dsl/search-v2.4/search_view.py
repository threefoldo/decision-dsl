"""Python side of the Foundation v2.4 notebooks: runs DSL cells through Racket, then shows the results.

A cell that starts with `%%dsl NAME` holds only DSL. Its text goes to `run-search.rkt`, which runs the
search in Racket and returns JSON; the result is stored in the Python variable NAME. Every other cell is
ordinary Python working on that result: tables, pictures and quality scores. The DSL semantics live in
`search-sketch.rkt`; nothing here decides what the search finds.
"""
import json
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from IPython import get_ipython
from IPython.display import Markdown, display

HERE = Path(__file__).resolve().parent
LEVELS = ['person', 'group', 'population']
COLORS = {'pass': '#009E73', 'fail': '#D55E00', 'kept': '#E69F00', 'best': '#0072B2', 'lower': '#56B4E9',
          'idle': '#CCCCCC', 'text': '#222222'}

_problems = {}          # problem name -> DSL text of the most recent (problem ...) cell


# ---------------------------------------------------------------- running DSL cells in Racket

def run_dsl(text):
    """Run one DSL program (a problem, or a variant of a problem defined in an earlier cell)."""
    if shutil.which('racket') is None:
        raise RuntimeError('Racket is required to run DSL cells.')
    name = re.match(r'\s*\(\s*problem\s+([^\s()]+)', text)
    stdin = '\n'.join(v for k, v in _problems.items() if not name or k != name.group(1)) + '\n' + text
    done = subprocess.run(['racket', str(HERE / 'run-search.rkt')], input=stdin, text=True,
                          capture_output=True, timeout=120)
    result = json.loads(done.stdout) if done.stdout.strip() else {'status': 'rejected', 'reason': done.stderr}
    if result['status'] != 'ok':
        raise ValueError('DSL program rejected: ' + result['reason'])
    if name:
        _problems[name.group(1)] = text
    return result


def dsl(line, cell):
    """%%dsl NAME: run the cell's DSL program in Racket and store the search result as NAME."""
    target = line.strip() or 'result'
    result = run_dsl(cell)
    get_ipython().user_ns[target] = result
    paths = [a for a in result['attempts'] if a['reached']]
    choice = result['space']['choice']
    summary = (f'first path: attempt #{paths[0]["number"]}' if paths else f'no path reaches {choice}')
    print(f'{result["space"]["name"]}: {len(result["attempts"])} attempts, '
          f'{len(paths)} reach {choice}; {summary}.  Stored as `{target}`.')


if get_ipython() is not None:
    get_ipython().register_magic_function(dsl, 'cell', 'dsl')


# ---------------------------------------------------------------- helpers over the JSON result

def paths(result):
    return [a for a in result['attempts'] if a['reached']]


def best(result):
    p = paths(result)
    return p[0] if p else result['attempts'][0]


def table(headers, rows):
    clean = lambda v: str(v).replace('|', '&#124;').replace('\n', '<br>')
    lines = ['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers)]
    lines += ['| ' + ' | '.join(clean(v) for v in row) + ' |' for row in rows]
    display(Markdown('\n'.join(lines)))


def show_found_rules(result):
    space = result['space']
    soft = any(s['strength'] == 'soft' for s in space['statements'] if s['kind'] != 'reason-for')
    reason = any(s['kind'] == 'reason-for' for s in space['statements'])
    rows = [[a['rule'], a['kind'], a['why'], a['source']] for a in result['applicable']]
    if soft and reason:
        rows += [[r['name'], 'weigh', 'a soft limit meets a stated reason; tried where they conflict', r['source']]
                 for r in space['rules'] if r['kind'] == 'weigh']
    table(['rule found in the library', 'kind', 'why it applies here', 'source'], rows)


def show_trace(result):
    choice = result['space']['choice']
    rows = []
    for a in result['attempts']:
        reading = '; '.join(f'{r["target"]} ← {r["ref"]} = {r["value"]}' for r in a['readings'])
        if a['reached']:
            ties = [o for o in a['top'] if o != choice]
            outcome = f'**reaches {choice}**' + (f' (tie with {", ".join(ties)})' if ties else '')
        else:
            outcome = a['blocked']
        rows.append([a['number'], reading, a['weigh'] or '—', outcome])
    table(['#', 'reading of each vague word', 'weighing rule', 'result'], rows)


def quality(result, attempt):
    space = result['space']
    person_facts = [f['path'] for f in space['facts'] if f['level'] == 'person']
    used = attempt['uses']
    levels = sorted({r['level'] for r in attempt['readings']}, key=LEVELS.index)
    honored = sum(1 for s in space['statements'] if s['kind'] != 'reason-for' or s['target'] in attempt['top'])
    return {
        'most specific level used': ', '.join(levels),
        'person facts used': f'{sum(p in used for p in person_facts)} of {len(person_facts)}',
        'statements honored': f'{honored} of {len(space["statements"])}',
        'facts + rules in the path': len(used),
        'uses group information': 'yes' if any(u.startswith('group.') for u in used) else 'no',
    }


def show_quality(result):
    ps = paths(result)
    if not ps:
        table(['result'], [[f'No path in this problem space reaches **{result["space"]["choice"]}**.']])
        return
    q = [quality(result, a) for a in ps]
    table(['path #'] + list(q[0]), [[a['number']] + list(x.values()) for a, x in zip(ps, q)])


# ---------------------------------------------------------------- pictures

def _box(ax, x, y, text, edge, fill='white', weight='normal', width=2.6):
    text = '\n'.join('\n'.join(textwrap.wrap(line, 34)) for line in text.split('\n'))
    ax.add_patch(FancyBboxPatch((x - width / 2, y - 0.32), width, 0.64, boxstyle='round,pad=0.04',
                                linewidth=1 if edge == COLORS['idle'] else 2, edgecolor=edge, facecolor=fill))
    ax.text(x, y, text, ha='center', va='center', fontsize=8.5, color=COLORS['text'], weight=weight)


def draw_space(result, attempt=None):
    """The problem space in four columns; the path of one attempt is drawn in blue."""
    space = result['space']
    attempt = attempt or best(result)
    used = set(attempt['uses'])
    choice = space['choice']
    rule_names = {r['name'] for r in space['rules']}
    weigh_names = {r['name'] for r in space['rules'] if r['kind'] == 'weigh'}
    option_names = [o['name'] for o in space['options']]
    cols = {
        'This person': [(f['path'], f'{f["key"]} = {f["value"]}') for f in space['facts'] if f['level'] == 'person'] +
                       [(f'said.{s["target"]}', f'said: "{s["detail"]}"\n' +
                         (f'reason for {s["target"]}' if s['kind'] == 'reason-for' else f'{s["strength"]} limit'))
                        for s in space['statements']],
        'Group and population': [(f['path'], f'{f["level"]}: {f["key"]} = {f["value"]}') for f in space['facts'] if f['level'] != 'person'],
        'Meanings and rules': [(s['target'], f'meaning: {s["target"]}') for s in space['statements'] if s['kind'] != 'reason-for'] +
                              [(a['rule'], a['rule']) for a in result['applicable']] +
                              [(w, w) for w in sorted(weigh_names & used)],
        'Options': [(o, o) for o in option_names],
    }
    height = max(len(v) for v in cols.values())
    fig, ax = plt.subplots(figsize=(13, 0.9 * height + 1.6))
    pos = {}
    for c, (name, items) in enumerate(cols.items()):
        x = c * 3.3
        ax.text(x, height + 0.2, name, ha='center', weight='bold', fontsize=10)
        for i, (key, label) in enumerate(items):
            y = height - 0.6 - i * 0.95
            pos[key] = (x, y)
            if name == 'Options':
                removed = next((s['label'].split(':')[0] for s in attempt['steps'] if s['marks'].get(key) == 'fail'), '')
                label = label + ('  ← chosen' if key == choice else '') + (f'\nremoved: {removed}' if removed else '')
                if key == choice and attempt['reached']:
                    edge, fill, weight = COLORS['best'], '#D6E9F8', 'bold'
                elif key in attempt['survivors']:
                    edge, fill, weight = COLORS['lower'], 'white', 'bold' if key == choice else 'normal'
                else:
                    edge, fill, weight = COLORS['fail'], '#FBE3D6', 'bold' if key == choice else 'normal'
            else:
                edge, fill, weight = (COLORS['best'], 'white', 'bold') if key in used else (COLORS['idle'], 'white', 'normal')
            _box(ax, x, y, label, edge, fill, weight)

    def arrow(a, b, **kw):
        ax.annotate('', xy=(pos[b][0] - 1.35, pos[b][1]), xytext=(pos[a][0] + 1.35, pos[a][1]),
                    arrowprops=dict(arrowstyle='->', color=COLORS['best'], lw=1.2, **kw))

    member = space['groups'].get('group', {}).get('defined_by')
    for step in attempt['steps']:
        heads = [u for u in step['uses'] if u in pos and pos[u][0] == 6.6]
        if not heads:
            continue
        weigh_head = next((h for h in heads if h in weigh_names), None)
        group_ref = next((u for u in step['uses'] if u.startswith('group.') and u in pos), None)
        for u in step['uses']:
            if u not in pos or pos[u][0] >= 6.6:
                continue
            if member and u == f'person.{member}' and group_ref:
                arrow(u, group_ref, linestyle='dashed')
            elif weigh_head and u.startswith('said.') and u.split('.', 1)[1] in option_names:
                arrow(u, weigh_head)
            else:
                arrow(u, heads[0])
        if attempt['reached']:
            for h in heads:
                arrow(h, choice, alpha=0.6)
    bottom = height - 0.6 - 0.95 * (height - 1)
    notes = [f'{lvl} = {g["description"]}' for lvl, g in space['groups'].items() if lvl != 'person']
    ax.text(-1.5, bottom - 0.5, '   |   '.join(notes), fontsize=8, color='#555555', va='top')
    ax.set_xlim(-1.6, 11.6)
    ax.set_ylim(bottom - 0.75, height + 0.6)
    ax.axis('off')
    status = f'reaches {choice}' if attempt['reached'] else f'does not reach {choice}: {attempt["blocked"]}'
    ax.set_title(f'{space["name"]}: attempt #{attempt["number"]} {status}', fontsize=11, loc='left')
    plt.tight_layout()
    plt.show()


def draw_steps(result, attempt=None):
    """Options (rows) against the steps of one attempt (columns): what removed or ranked each option."""
    space = result['space']
    attempt = attempt or best(result)
    options = [o['name'] for o in space['options']]
    steps = attempt['steps']
    fig, ax = plt.subplots(figsize=(2.4 * len(steps) + 2.2, 0.6 * len(options) + 1.9))
    for c, step in enumerate(steps):
        for r, o in enumerate(options):
            mark = step['marks'].get(o)
            color, text = {'pass': (COLORS['pass'], 'passes'), 'fail': (COLORS['fail'], 'removed'),
                           'kept': (COLORS['kept'], 'kept by\nweighing rule'), 'best': (COLORS['best'], 'best'),
                           'lower': (COLORS['lower'], 'lower'), None: ('#F2F2F2', '—')}[mark]
            ax.add_patch(plt.Rectangle((c, -r - 1), 0.96, 0.9, color=color))
            ax.text(c + 0.48, -r - 0.55, text, ha='center', va='center', fontsize=8,
                    color='white' if mark in ('pass', 'fail', 'best') else COLORS['text'])
        ax.text(c + 0.48, 0.15, '\n'.join(textwrap.wrap(step['label'], 30)), ha='center', va='bottom', fontsize=7.5)
    for r, o in enumerate(options):
        ax.text(-0.1, -r - 0.55, o + ('  (chosen)' if o == space['choice'] else ''), ha='right', va='center',
                fontsize=9, weight='bold' if o == space['choice'] else 'normal')
    ax.set_xlim(-2.2, len(steps))
    ax.set_ylim(-len(options) - 0.2, 1.9)
    ax.axis('off')
    ax.set_title(f'Attempt #{attempt["number"]}: each column is one meaning or rule, applied left to right',
                 fontsize=10, loc='left')
    plt.tight_layout()
    plt.show()


def draw_search(result):
    """Every attempt in search order: which level each vague word was read at, and the outcome."""
    attempts = result['attempts']
    first = paths(result)[0]['number'] if paths(result) else None
    fig, ax = plt.subplots(figsize=(10, 0.55 * len(attempts) + 1.2))
    for i, a in enumerate(attempts):
        y = -i
        for j, r in enumerate(a['readings']):
            level = r['level']
            ax.add_patch(plt.Rectangle((j * 1.2, y - 0.4), 1.1, 0.8,
                                       color=[COLORS['best'], COLORS['lower'], '#BBBBBB'][LEVELS.index(level)]))
            ax.text(j * 1.2 + 0.55, y, level, ha='center', va='center', fontsize=8,
                    color='white' if level == 'person' else COLORS['text'])
        x0 = 1.2 * max(1, len(a['readings'])) + 0.2
        if a['weigh']:
            ax.text(x0, y, f'+ {a["weigh"]}', va='center', fontsize=8, color=COLORS['kept'])
        outcome = f'reaches {result["space"]["choice"]}' if a['reached'] else a['blocked']
        ax.text(x0 + 2.6, y, f'#{a["number"]}  {outcome}', va='center', fontsize=8.5,
                color=COLORS['pass'] if a['reached'] else COLORS['fail'],
                weight='bold' if a['number'] == first else 'normal')
    ax.set_xlim(-0.2, 11.5)
    ax.set_ylim(-len(attempts) + 0.3, 1)
    ax.text(0, 0.6, 'where each vague word was read: person (dark blue), group (light blue), population (grey)',
            fontsize=8.5, color=COLORS['text'])
    ax.axis('off')
    ax.set_title('The search, in the order it was run', fontsize=10, loc='left')
    plt.tight_layout()
    plt.show()
