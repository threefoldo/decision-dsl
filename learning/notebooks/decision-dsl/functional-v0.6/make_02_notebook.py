"""Build 02_stricter_acceptance.ipynb: the four changes from notebook 01's validation, and what the re-run shows
(2026-10-02). Notebook 01 is left as it was. No outcome is read.

    python3 discover.py run --out discovery-run-2 && python3 make_02_notebook.py && \
        jupyter nbconvert --to notebook --execute --inplace 02_stricter_acceptance.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.6 · 02 · stricter acceptance, and what it still lets through\n\n'
          '**2026-10-02 · design [functional-v0.6/DESIGN.md](../../../../design/functional-v0.6/DESIGN.md) §13–§14 · engine '
          '`discover.py --out discovery-run-2` · no outcome is read**\n\n'
          'Notebook 01\'s validation pointed to four changes. All four were made, discovery was run again from the '
          'starting library, and the result was checked on the same 20 held-out decisions.\n\n'
          '| change | how |\n|---|---|\n'
          '| a failure also when no **clean** chain reaches the stated choice | clean = no event after the choice, not the choice\'s own words |\n'
          '| a repair must be clean | gain counts a failure only when a clean chain now reaches the choice |\n'
          '| acceptance must generalise | the 20 discovery decisions are split, 14 to propose from and 6 to validate on; a candidate must fire on the 6 and agree there at least as often as it contradicts, and lose no clean explanation anywhere |\n'
          '| merge equivalent predicates | 8 merges (`vocabulary-merges.json`), e.g. heard-of and knew-of into knows-of; a feeling is not merged with a judgment |'),
        C('from pathlib import Path\nimport sys, json\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.6')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.6')\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *\n'
          "R2 = HERE / 'data' / 'discovery-run-2'\n"
          "report = json.loads((R2 / 'report.json').read_text())\n"
          "C = [json.loads(l) for l in (R2 / 'candidates.jsonl').open()]"),

        M('## 1. The numbers'),
        C("rows = []\n"
          "for s in ('discovery', 'heldout'):\n"
          "    r = report[s]\n"
          "    rows.append([s, r['with a stated choice'], r['explained before'], r['explained after'], r['explained by a clean chain before'], r['explained by a clean chain after']])\n"
          "table(['set', 'with a stated choice', 'explained before', 'explained after', 'by a clean chain before', 'by a clean chain after'], rows)\n"
          "md(f\"Propose fold: {', '.join(report['folds']['propose'])}. Validate fold: {', '.join(report['folds']['validate'])}.\")"),
        M('With the stricter definition, the propose fold had one failure: **8302**, where "give nothing" is reached, but '
          'not by a clean chain.'),

        M('## 2. What was accepted, and what the held-out decisions say'),
        C("table(['accepted', 'stage', 'gain (propose)', 'accuracy (propose)', 'validate: fires in / agree / contradict', 'held-out: fires in / agree / contradict'],\n"
          "      [[a['name'], a['stage'], a['gain'], a['accuracy'], f\"{a['validation']['fires in']} / {a['validation']['agree']} / {a['validation']['contradict']}\",\n"
          "        f\"{a['heldout']['fires in']} / {a['heldout']['consistent']} / {a['heldout']['contradicts']}\"] for a in report['accepted']])"),
        M('The accepted rule is `not-without-what-they-require` with its condition `(requires person ?q)` replaced by '
          '`(moved-by-need person ?q)`: "a person moved by a need will not take an option whose goal lacks that need as a '
          'property". **It means nothing**: a felt need is not a property an option can lack. It passed the 6-decision '
          'validation fold (4 chains agreeing, 1 contradicting), and on the held-out decisions **all 10 of its chains '
          'contradict the stated choice**. As manager I removed it from the library (`decisions.jsonl`); the discovered '
          'layer is empty again.'),

        M('## 3. Every candidate scored\n\nEach candidate repaired 8302 with a clean chain. "Design minimum" is gain '
          '≥ 1, reuse ≥ 3, accuracy ≥ 0.5 and nothing lost; "generalises" adds the validate-fold condition.'),
        C("rows = []\n"
          "for c in sorted([c for c in C if 'gain' in c], key=lambda c: (-c['gain'], -c['accuracy'], -c['reuse'])):\n"
          "    v = c['validation']\n"
          "    mini = c['gain'] >= 1 and c['reuse'] >= 3 and c['accuracy'] >= 0.5 and c['lost'] == 0\n"
          "    gen = mini and v['fires in'] >= 1 and v['agree'] >= v['contradict']\n"
          "    body = ' '.join('(' + ' '.join(x if isinstance(x, str) else '(' + ' '.join(x) + ')' for x in b) + ')' for b in c.get('body', []))\n"
          "    rows.append([c['stage'], c['name'], c['reuse'], c['accuracy'], f\"{v['fires in']} / {v['agree']} / {v['contradict']}\",\n"
          "                 'yes' if mini else '', 'yes' if gen else '', f'`{body}`' if body else c['says']])\n"
          "table(['stage', 'candidate', 'reuse', 'accuracy', 'validate: fires / agree / contradict', 'design minimum', 'generalises', 'what it is'], rows)"),

        M('## 4. What this run shows\n\n'
          '| finding | evidence | what would change it |\n|---|---|---|\n'
          '| stricter acceptance still admits a rule that means nothing | §2: accepted, then 0 of 10 chains agree on held-out | **argument types**: declare what each predicate argument is (a person, an option, a goal, a property, a resource), and let rule extension substitute only a predicate whose arguments are of the same types. "Moved by a need" (person, goal) cannot stand in for "requires" (person, property) |\n'
          '| a 6-decision validation fold is too small to catch it | §2: 4 agree, 1 contradict on 6 decisions | more decisions; the 20 held-out ones, extracted for this purpose, could become a second discovery set once a third held-out set exists |\n'
          '| failures stay rare even with the clean definition | §1: one failure in the propose fold | more decisions, or a stricter plausibility test (the strongest chain must also pass through a reason the person stated, where they stated one) |\n'
          '| the merges and clean repairs worked as intended | §1: clean explanations 16 → 17 on the discovery set; none lost | — |'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '02_stricter_acceptance.ipynb')


if __name__ == '__main__':
    build()
