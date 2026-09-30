"""Build 03_strongest_chains.ipynb (2026-09-30): everything in the program is usable by the search; reasons and claims
are items; the search ranks the strongest chains. Notebooks 01 and 02 are left as they were. No outcome is read.

    python3 build.py case-new run-03 && python make_03_notebook.py && \
        jupyter nbconvert --to notebook --execute --inplace 03_strongest_chains.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent


def program(cid):
    return (HERE / 'data' / 'run-03' / 'programs' / f'{cid}.dsl').read_text().strip()


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.5 · 03 · the strongest chains\n\n'
          '**2026-09-30 · design [functional-v0.5/DESIGN.md](../../../../design/functional-v0.5/DESIGN.md) · runtime '
          '`lib/representation/functional-v0.5` · step 4 in `data/case-new`, runs in `data/run-03` · no outcome is read**\n\n'
          'What changed since notebook 02, in your words:\n\n'
          '- "Anything in the program should contribute to the reasoning/searching. May not be used by all chains, but '
          'should be useful to some rules. … anything contribute to reasoning/searching should be extracted, anything in '
          'the program should be usable by chains."\n'
          '- "The human decisions and expressions are not accurate, usually contain redundant, even contradicting '
          'information. that\'s part of the reasoning/searching -- find the strongest chains."\n\n'
          'So a reason or a claim is now an item in the library\'s terms that the rules read, not text; items no rule '
          'reads are no longer written; repeated and contradicting items are all kept; and the runtime ranks the chains '
          'that agree with the statements. In order, with no weights: through a stated reason; clean (no event after the '
          'choice, not the choice\'s own words); fewer open readings; more evidence items behind its facts.'),
        C('from pathlib import Path\nimport sys, json, subprocess\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.5')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.5')\n"
          "sys.path.insert(0, str(HERE))\nfrom view import *\nuse_run('case-new', 'run-03')"),

        M('## 1. A refusal from start to end: conversation 11953\n\n### 1.1 What was said'),
        C("conversation('11953')"),
        M('### 1.2 Step 4: case knowledge and statements\n\n'
          'The reasons are items now: "I also need the money for gas" is `(needed-for task-pay essentials)`, said twice; '
          '"Maybe you are getting something if I donate, but no" is `(suspects-gain person persuader)`. The rules read '
          'them.'),
        C("step('11953', 'case')"),
        M('### 1.3 The program'),
        C(f'%%dsl r11953\n{program("11953")}'),
        M('### 1.4 The chains that agree with the statement, with their strength\n\n'
          'Five chains reach nothing. The strongest passes through two of the reasons the person gave (the gas, said twice, '
          'and the suspicion) and is backed by the most evidence items.'),
        C("chains(r11953, only='consistent')"),
        M('The chains to a gift fail on the statement: the persuader\'s "won\'t even donate a quarter" (turn 19) and the '
          'volunteering the person claims (turn 18) both lead to a gift, and the person said no.'),
        C("chains(r11953, option='donate-a-little')"),

        M('## 2. A gift: conversation 18704'),
        C("conversation('18704')"),
        C("step('18704', 'case')"),
        C(f'%%dsl r18704\n{program("18704")}'),
        C("chains(r18704, only='consistent')"),
        C("chains(r18704, option='give-nothing')"),

        M('## 3. All 20 people: the strongest chain'),
        C("rows = json.loads((HERE / 'data' / 'run-03' / 'explained.json').read_text())\n"
          "out = []\n"
          "for r in rows:\n"
          "    s = (r.get('strongest') or [None])[0]\n"
          "    st = s['strength'] if s else {}\n"
          "    out.append([r['id'], r['choice'], s['chain'] if s else '—', '<br>'.join(s['facts']) if s else '—',\n"
          "                '<br>'.join(st.get('through_reason', [])) or ('—' if s else ''), st.get('clean', ''), st.get('open_readings', ''), st.get('corroboration', '')])\n"
          "table(['person', 'choice', 'strongest chain', 'facts', 'through the stated reason', 'clean', 'open readings', 'evidence items'], out)\n"
          "from collections import Counter\n"
          "table(['the strongest chain is', 'people'], sorted(Counter(r['by'] for r in rows).items(), key=lambda x: -x[1]))"),

        M('## 4. Everything in the program is usable\n\n'
          'Items in the programs that no rule reads and no constraint uses, before (notebook 02) and now.'),
        C("before = json.loads((HERE / 'data' / 'checks.json').read_text())\n"
          "now = json.loads((HERE / 'data' / 'run-03' / 'checks.json').read_text())\n"
          "table(['', 'items nothing can use'], [['notebook 02', sum(len(c.get('items nothing can use', [])) for c in before.values())],\n"
          "                                      ['notebook 03', sum(len(c['items nothing can use']) for c in now.values())]])"),

        M('## 5. What remains\n\n'
          '| person | what the program has | what is missing |\n|---|---|---|\n'
          '| 4814 | the choice ("20 cents for now agreed") and approvals; the conditions it set (overhead, food) are gaps | nothing the rules read leads to a gift, so no chain agrees |\n'
          '| 18083 | a doubt (turn 16), the persuader\'s own "$1 to $2", then "$1" | no chain agrees: the doubt leads to nothing, and no rule reads the persuader\'s amount |\n'
          '| 19552 | no request and no choice | nothing to explain |\n\n'
          'Words that bear on the decisions but that no rule can read are recorded as gaps in `data/case-new` (for example '
          'feelings such as "good way to end my night", the task seeming rigged, what the person asked about).'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '03_strongest_chains.ipynb')


if __name__ == '__main__':
    build()
