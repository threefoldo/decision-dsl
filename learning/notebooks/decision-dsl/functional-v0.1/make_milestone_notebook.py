"""Build 02_milestone_1.ipynb: where functional-v0.1 stands at Milestone 1. It shows the numbers for every round, the
shared library general-v7, and two conversations from the milestone pilots taken end to end. No outcome is read.

    python make_milestone_notebook.py && jupyter nbconvert --to notebook --execute --inplace 02_milestone_1.ipynb
"""
import json
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
NB = HERE.parent
CASES = [('09', '18804', 'a refusal'), ('08', '8780', 'a donation')]


def program(pilot, cid):
    return (NB / f'functional-v0.1-pilot-{pilot}' / 'data' / 'general-v7' / 'programs' / f'{cid}.dsl').read_text().strip()


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.1 · Milestone 1\n\n'
          '**2026-09-28 · design [functional-v0.1](../../../../design/functional-v0.1/NOTE.md) · milestone '
          '[MILESTONE-1.md](../../../../design/functional-v0.1/MILESTONE-1.md), log '
          '[MILESTONE-1-LOG.md](../../../../design/functional-v0.1/MILESTONE-1-LOG.md) · no outcome is read**\n\n'
          'The question the milestone asks: on conversations nobody has read, can extraction state each person\'s '
          'situation as facts, and can one shared library of rules find a chain that agrees with what the person said '
          'they would do, without resting on a reading the words leave open?\n\n'
          'The answer after three rounds: yes, on 40 of 40 records, 29 of 31 statements, 24 of 29 without an '
          'uncertain reading. The details and the two unexplained cases are below.'),
        C('from pathlib import Path\nimport sys, json\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.1')\n"
          "            if (p / 'view.py').is_file())\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *\nNB = HERE.parent'),
        M('## 1. The rounds\n\n'
          'Each round is two fresh pilots of 20 conversations, with the library frozen before they run. A failed round '
          'led to fixes, and the next round used new conversations, so no pilot scores a fix it shaped.'),
        C("rows = []\n"
          "for rnd, pilots, lib in (('1', ('04', '05'), 'general-v5'), ('2', ('06', '07'), 'general-v6'), ('3', ('08', '09'), 'general-v7')):\n"
          "    for p in pilots:\n"
          "        s = json.loads((NB / f'functional-v0.1-pilot-{p}' / 'data' / lib / 'summary.json').read_text())\n"
          "        st, ex, fi = s['with a statement of the choice'], s['explained: some chain agrees with the statement'], s['explained by a chain assuming no hypothesis']\n"
          "        rows.append([rnd, p, lib, 20 - s['records with a problem'], f'{ex}/{st} ({ex/st:.0%})', f'{fi}/{ex} ({fi/ex:.0%})',\n"
          "                     round(sum(s['gaps by kind'].values()) / 20, 2)])\n"
          "table(['round', 'pilot', 'library', 'records passing every check (of 20)', 'statements explained (≥ 90%)',\n"
          "       'explained without an uncertain reading (≥ 75%)', 'gaps per conversation'], rows)"),
        M('- **Round 1** failed criterion 2. Five statements had no agreeing chain. They led to two rules '
          '(interest in helping; withholding reaches every part), one task fact (the payment is part of the '
          'person\'s money), and extraction guidance.\n'
          '- **Round 2** failed only criterion 1. The record had no place for a function the end of the conversation '
          'settled, or that the task itself already stated. The `carried` field was added, plus two rules (limited '
          'means; a felt duty).\n'
          '- **Round 3** met every criterion on both pilots.'),
        M('## 2. The shared library, general-v7\n\n'
          'Extraction never writes a rule. Each rule names no domain, person or situation, and says in `elsewhere` '
          'where else it holds. Versions v5–v7 were released under the standing instruction and are marked "review '
          'pending" in [CHANGES.md](../../../../lib/representation/functional-v0.1/library/CHANGES.md).'),
        C("library_rules('general-v7')"),
    ]
    for pilot, cid, what in CASES:
        convo = next(json.loads(l)['conversation'] for f in (NB / f'functional-v0.1-pilot-{pilot}' / 'data' / 'inputs').glob('*.jsonl')
                     for l in f.open() if json.loads(l)['id'] == cid)
        cells += [
            M(f'## 3. {what.capitalize()}, from start to end: pilot {pilot}, conversation {cid}\n\n'
              'The conversation first, with every turn numbered. Then the program that extraction produced (facts and '
              'the statement only), and the chains the search found.'),
            C(f"conv = {convo!r}\n"
              "md('\\n\\n'.join(('**' + l + '**') if ' persuadee: ' in l else l for l in conv.split('\\n')))"),
            C(f'%%dsl r{cid}\n{program(pilot, cid)}'),
            C(f"chains(r{cid})"),
        ]
    cells += [
        M('## 4. What is still open (for Norman)\n\n'
          '1. **Approval as a reason** was rejected in every round, and raised again each time (8 or more '
          'conversations per round). It is recorded as a fact no rule reads.\n'
          '2. **A weaker reason against:** "I seldom give", "I stopped giving" have no place in the representation, '
          'which only rules options out or leaves them open. Is a graded "reason against" wanted?\n'
          '3. **Libraries v5–v7** were released under the standing instruction; each has a review document.\n'
          '4. **The v8 candidates** from round 3 (distrust of a kind of recipient; vocabulary for help in kind, '
          'familiarity, disengagement, another\'s amount, feeling good about giving) are recorded but not released.\n'
          '5. **Not yet done:** no outcome has been read. Milestone 1 shows that the library explains what people *say*. '
          'Whether the chains predict what they *did* is a separate, pre-registered test.'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '02_milestone_1.ipynb')


if __name__ == '__main__':
    build()
