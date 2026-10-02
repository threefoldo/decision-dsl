"""Build 03_argument_types.ipynb: argument types on predicates, and a check that a substitution keeps a rule's
exceptions; discovery re-run (2026-10-02). Notebooks 01 and 02 are left as they were. No outcome is read.

    python3 discover.py run --out discovery-run-3 && python3 make_03_notebook.py && \
        jupyter nbconvert --to notebook --execute --inplace 03_argument_types.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.6 · 03 · argument types, and keeping a rule\'s exceptions\n\n'
          '**2026-10-02 · design [functional-v0.6/DESIGN.md](../../../../design/functional-v0.6/DESIGN.md) §15 · runtime '
          'test 56 · engine `discover.py --out discovery-run-3` · no outcome is read**\n\n'
          'Notebook 02 ended with a rule that meant nothing: "requires a property" replaced by "is moved by a need". '
          'Two changes since:\n\n'
          '| change | what it rejects |\n|---|---|\n'
          '| **argument types**: every predicate declares what each argument is (agent, option, goal, resource, property, '
          'amount, topic); a variable used as two different types makes a rule or concept invalid, in the runtime and in '
          'the engine | `(moved-by-need person ?q)` with `(has-property ?g ?q)`: ?q is a goal in one place and a property in the other |\n'
          '| **a substitution keeps the rule\'s exceptions**: if a rule tests `(no (D ...))` and only rules reading the '
          'replaced predicate conclude D, the substitution is rejected | `not-what-comes-second` with `puts-first` replaced by `moved-by-need`: its '
          'exception "unless the option serves what comes first" is concluded only from puts-first, so after the swap it can never hold and the rule refuses every gift |'),
        C('from pathlib import Path\nimport sys, json\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.6')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.6')\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *\n'
          "D = HERE / 'data'\n"
          "runs = [('02: clean failures, validate fold, merges', 'discovery-run-2'), ('03a: + argument types', 'discovery-run-3-types-only'),\n"
          "        ('03b: + exceptions kept', 'discovery-run-3')]"),

        M('## 1. Three runs, from the same starting library'),
        C("rows = []\n"
          "for name, d in runs:\n"
          "    r = json.loads((D / d / 'report.json').read_text())\n"
          "    a = r['accepted'][0] if r['accepted'] else None\n"
          "    rows.append([name, a['name'] if a else '— (none accepted)', f\"{a['validation']['agree']} / {a['validation']['contradict']}\" if a else '—',\n"
          "                 f\"{a['heldout']['consistent']} / {a['heldout']['contradicts']}\" if a else '—',\n"
          "                 f\"{r['discovery']['explained by a clean chain before']} → {r['discovery']['explained by a clean chain after']}\"])\n"
          "table(['run', 'accepted', 'validate fold: chains agree / contradict', 'held-out: chains agree / contradict', 'discovery: clean explanations'], rows)"),
        M('Each change removed the candidate the previous run had accepted, and in each case the held-out decisions had '
          'already shown it to be wrong (0 of 10 chains agreeing). With both changes, **nothing is accepted**, and the '
          'library stays as it was.'),

        M('## 2. Why every remaining candidate is rejected\n\nThe one failure in the propose fold is 8302 ("give nothing" '
          'reached, but not by a clean chain). Each candidate that repairs it with a clean chain, and the condition it fails.'),
        C("C = [json.loads(l) for l in (D / 'discovery-run-3' / 'candidates.jsonl').open() if 'gain' in json.loads(l)]\n"
          "rows = []\n"
          "for c in sorted(C, key=lambda c: (-c['accuracy'], -c['reuse'])):\n"
          "    v = c['validation']\n"
          "    why = [w for w, bad in (('reuse < 3', c['reuse'] < 3), ('accuracy < 0.5', c['accuracy'] < 0.5), ('loses a clean explanation', c['lost'] > 0),\n"
          "                             ('does not fire on the validate fold', v['fires in'] < 1), ('contradicts more than agrees on the validate fold', v['agree'] < v['contradict'])) if bad]\n"
          "    body = ' '.join('(' + ' '.join(x if isinstance(x, str) else '(' + ' '.join(x) + ')' for x in b) + ')' for b in c.get('body', []))\n"
          "    rows.append([c['stage'], c['name'], c['reuse'], c['accuracy'], f\"{v['fires in']} / {v['agree']} / {v['contradict']}\", '; '.join(why), f'`{body}`' if body else ''])\n"
          "table(['stage', 'candidate', 'reuse', 'accuracy', 'validate: fires / agree / contradict', 'rejected because', 'concept'], rows)"),

        M('## 3. The types\n\nEvery predicate in the library now has a signature. A few, for reading:'),
        C("import re\n"
          "t = ''.join((RUNTIME / 'library' / f).read_text() for f in ('observations-v1.dsl', 'rules-v1.dsl'))\n"
          "sig = {m.group(1): m.group(2) for m in re.finditer(r'\\(predicate ([\\w-]+) \\d+ \\w+(?: \\(category \\w+\\))? \\(args ([^)]*)\\)', t)}\n"
          "pick = ['requires', 'moved-by-need', 'puts-first', 'has-property', 'serves', 'costs', 'needed-for', 'keeps', 'asks-about', 'answers', 'feels-good-about', 'names-amount']\n"
          "table(['predicate', 'arguments'], [[p, sig.get(p, '')] for p in pick])\n"
          "md(f'{len(sig)} predicates typed.')"),

        M('## 4. What this shows\n\n'
          '- **Both new checks reject only what was wrong.** Each removed a rule the held-out decisions had already '
          'shown to be wrong. Neither removed a candidate that held up.\n'
          '- **Nothing is learned from this data.** With 14 decisions to propose from and one failure among them, no '
          'candidate both repairs it cleanly and holds up on the validate fold. That is the right outcome. It also '
          'means discovery needs more decisions, and more failures, before it can find anything.\n'
          '- **The validate fold is the weak point.** Six decisions let both bad rules through (4 agreeing, 1 '
          'contradicting). Only the 20 held-out decisions caught them.'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '03_argument_types.ipynb')


if __name__ == '__main__':
    build()
