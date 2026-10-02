"""Build 01_concepts_and_discovery.ipynb: functional-v0.6 built and validated (2026-10-02). No outcome is read.

    python3 discover.py vocabulary && python3 discover.py run && python3 discover.py programs
    python3 make_01_notebook.py && jupyter nbconvert --to notebook --execute --inplace 01_concepts_and_discovery.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent


def program(set_name, cid):
    return (HERE / 'data' / set_name / 'programs' / f'{cid}.dsl').read_text().strip()


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.6 · 01 · concepts and discovery, built and validated\n\n'
          '**2026-10-02 · design [functional-v0.6/DESIGN.md](../../../../design/functional-v0.6/DESIGN.md) (Norman\'s '
          '"Concept and Reasoning Rule Discovery Architecture") · runtime `lib/representation/functional-v0.6` · '
          'engine `discover.py` · no outcome is read**\n\n'
          'What was built, in the order of the design: an observation store per decision (ten kinds), concepts as '
          'executable functions over it (`define-concept` with the primitive vocabulary), the v0.5 rules reading '
          'observations and concepts, the search, and a discovery engine that is triggered by failures and proposes '
          'rule extensions (stage 3) and concepts (stage 4) by enumeration, scores them on all decisions, accepts the '
          'best, and is then checked on **20 held-out decisions** that played no part in discovery.'),
        C('from pathlib import Path\nimport sys, json, subprocess\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.6')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.6')\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *\n'
          "RUN = HERE / 'data' / 'discovery-run'; RUNC = HERE / 'data' / 'discovery-run-concepts'\n"
          "base = json.loads((RUN / 'baseline.json').read_text()); final = json.loads((RUN / 'final.json').read_text())\n"
          "report = json.loads((RUN / 'report.json').read_text()); reportc = json.loads((RUNC / 'report.json').read_text())"),

        M('## 1. The validation in numbers\n\n'
          'A decision counts as **explained** when some chain reaches the choice the person stated. The library starts '
          'as v0.5\'s; discovery may only add to it.'),
        C("rows = []\n"
          "for s in ('discovery', 'heldout'):\n"
          "    st = [c for c, x in final[s].items() if x.get('stated')]\n"
          "    rows.append([s, len(final[s]), len(st), sum(base[s][c]['explained'] for c in st), sum(final[s][c]['explained'] for c in st),\n"
          "                 ', '.join(c for c in st if not final[s][c]['explained']) or '—'])\n"
          "table(['set', 'decisions', 'with a stated choice', 'explained before discovery', 'explained after', 'still failing'], rows)"),
        C("rows = []\n"
          "for name, rep in (('stages 3 and 4, in order of cost (the design)', report), ('concepts only (stage 4), to test concept discovery', reportc)):\n"
          "    for a in rep['accepted']:\n"
          "        h = a.get('heldout', {})\n"
          "        rows.append([name, a['name'], a['kind'], a['gain'], a['reuse'], a['accuracy'], h.get('fires in'), h.get('consistent'), h.get('contradicts')])\n"
          "table(['run', 'accepted', 'kind', 'explanatory gain (discovery)', 'reuse (decisions)', 'accuracy (discovery)',\n"
          "       'held-out: fires in', 'held-out chains agreeing', 'held-out chains contradicting'], rows)"),
        M('**Reading the numbers.**\n\n'
          '- The library already reaches the stated choice in 18 of 19 discovery decisions and 14 of 16 held-out ones, '
          'so failures, the trigger for discovery, are rare: **one** in the discovery set (4814).\n'
          '- The design run repaired it with a **rule extension** (stage 3, the cheaper change): "an offer to match makes '
          'an affordable option worth taking", without requiring a wanted goal. On held-out decisions it fires in 3, '
          'with 4 chains agreeing with the statement and 2 contradicting; it repairs neither held-out failure.\n'
          '- The concepts-only run repaired 4814 with a **concept**, "asked about the charity, and did something", which '
          'is shallow; on held-out decisions both of its chains contradict the statement. **It does not generalise**, and '
          'acceptance did not catch that, because it scores on the discovery set only (the design\'s generalisation '
          'dimension, §9, is measured after acceptance, not used for it).'),

        M('## 2. One failure from start to end: 4814\n\n### 2.1 What was said'),
        C("conversation('4814')"),
        M('### 2.2 The observation store\n\nEverything the words state, in ten kinds, including what no rule reads yet: '
          'discovery searches over this.'),
        C("step('4814', 'case')"),
        M('### 2.3 The program, and the chains with the discovered rule\n\n'
          'Before discovery, every chain reached **nothing** (the conditions it set, `requires low-overhead`, rule both '
          'gifts out), against "20 cents for now agreed". With the accepted rule, the persuader\'s offer to match '
          'reaches the stated 20 cents. **But the offer (turn 13) came after the person first said "10 cents" (turn '
          '10)**, so the repaired chain rests on an event after the choice: it fixes the outcome, not the process '
          '(the design\'s §17).'),
        C(f'%%dsl r4814\n{program("discovery", "4814")}'),
        C("chains(r4814, only='consistent')"),
        M('### 2.4 What the engine tried for 4814\n\nEvery candidate that repaired 4814, scored on all 20 discovery '
          'decisions (stage 3 = rule extension; stage 4 = concept).'),
        C("C = [json.loads(l) for l in (RUN / 'candidates.jsonl').open()] + [json.loads(l) for l in (RUNC / 'candidates.jsonl').open()]\n"
          "seen, rows = set(), []\n"
          "for c in sorted(C, key=lambda c: (c['stage'], -c.get('accuracy', 0), -c.get('reuse', 0))):\n"
          "    if c['name'] in seen: continue\n"
          "    seen.add(c['name'])\n"
          "    body = ' '.join('(' + ' '.join(x if isinstance(x, str) else '(' + ' '.join(x) + ')' for x in b) + ')' for b in c.get('body', []))\n"
          "    rows.append([c['stage'], c['kind'], c['name'], c.get('gain'), c.get('reuse'), c.get('accuracy'), f'`{body}`' if body else c['says']])\n"
          "table(['stage', 'kind', 'candidate', 'gain', 'reuse', 'accuracy', 'what it is'], rows[:30])"),
        M('**Why the concept in your walk-through was not found.** 4814\'s store holds all its parts: it asked about '
          'the charity\'s rating (E5), the persuader answered it (E8), and "I feel good about this" is '
          '`(feels-good-about person donate-a-little)` (E16). The engine can build "asked about X, X was answered, then '
          'feels good about the option", but it holds in fewer than 3 decisions: the other extraction agents recorded the '
          'same moments with other predicates (an approval judgment, `believes-effective`). **The vocabulary fragmented '
          'across agents, and fragmentation blocks reuse**, the risk §5 of the design names.'),

        M('## 3. The held-out failures\n\nNeither held-out failure is repaired.'),
        C(f'%%dsl r10225\n{program("heldout", "10225")}'),
        C("chains(r10225, option='give-nothing')"),

        M('## 4. Rule discovery (§15): rule sequences shared by the strongest chains\n\n'
          'Pairs of consecutive rules that the strongest chains of at least 3 discovery decisions share. These are '
          'candidates for compression into larger rules; none is accepted automatically.'),
        C("table(['rule', 'then', 'decisions'], [[a, b, ', '.join(c)] for a, b, c in report['rule_sequences']])"),

        M('## 5. The library\n\nThe discovered layer as accepted (stage 3, the design run), and the observation '
          'vocabulary extraction added: 48 predicates proposed by the agents and accepted by the manager.'),
        C("layer('discovered-v1')"),
        C("import re\n"
          "t = (RUNTIME / 'library' / 'observations-v1.dsl').read_text().split(';; proposed by extraction')[1]\n"
          "table(['predicate', 'kind', 'says'], [[m.group(1), m.group(3), m.group(4)] for m in re.finditer(r'\\(predicate ([\\w-]+) (\\d+) person \\(category (\\w+)\\) \\(says \"([^\"]*)\"\\)\\)', t)])"),

        M('## 6. The runtime\n\nThe concept layer and the primitive vocabulary of the design (§5): `define-concept` '
          'with values; selection, comparison, time, relation, logic and aggregation primitives; observation kinds goal, '
          'relation and action. The conformance tests:'),
        C("out = subprocess.run([sys.executable, str(RUNTIME / 'tests' / 'run_tests.py')], capture_output=True, text=True).stdout\n"
          "rows = [l.split(' ', 2)[1:] for l in out.splitlines() if l.startswith(('pass ', 'FAIL '))]\n"
          "table(['test', 'what it checks'], [[n, w] for n, w in rows[45:]])\n"
          "md(out.splitlines()[-1] + ' (tests 1–45 are v0.5\\'s, unchanged)')"),

        M('## 7. What the validation shows\n\n'
          '| finding | evidence above | what would change it |\n|---|---|---|\n'
          '| the machinery works end to end | §1, §6: 40 decisions extracted, 40 programs run, failures found, candidates enumerated, scored, accepted, checked on held-out | — |\n'
          '| "explained" is too easy, so failures are rare | §1: 18/19 and 14/16 before discovery | count a decision as a failure also when its strongest chain is implausible (the design\'s §17: outcome correctness is not process plausibility), so discovery has more to work on |\n'
          '| acceptance lets in what does not generalise | §1: the concept accepted in the concepts-only run contradicts the statement on held-out decisions | hold out part of the discovery set and require gain there before accepting (the design\'s generalisation dimension, §9, used for acceptance) |\n'
          '| the vocabulary fragments across extraction agents | §2.4: the 4814 concept holds in under 3 decisions | merge equivalent predicates after extraction (feels-good-about / approves / believes-effective said of this gift), or give the agents a fixed list for the moments that recur |\n'
          '| one accepted rule, of moderate quality | §1: "a match offer alone": 4 agreeing, 2 contradicting chains on held-out; in 4814 its chain rests on an event after the choice (§2.3) | review by Norman; require a repair to be clean (no event after the choice) |'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '01_concepts_and_discovery.ipynb')


if __name__ == '__main__':
    build()
