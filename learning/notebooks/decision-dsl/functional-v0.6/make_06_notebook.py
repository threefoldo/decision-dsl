"""Build 06_considerations.ipynb: hedged declarations are considerations; a substitution must keep the kind; discovery
run 4d (2026-10-02). Notebooks 01-05 are left as they were. No outcome is read.

    python3 discover.py programs --sets 2 && python3 discover.py run --sets 2 --out discovery-run-4d
    python3 make_06_notebook.py && jupyter nbconvert --to notebook --execute --inplace 06_considerations.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.6 · 06 · considerations, and the first discovered rule kept\n\n'
          '**2026-10-02 · design [functional-v0.6/DESIGN.md](../../../../design/functional-v0.6/DESIGN.md) §18 · engine '
          '`discover.py --sets 2 --out discovery-run-4d` · no outcome is read**\n\n'
          'Your two answers to notebook 05:\n\n'
          '| question | your answer | what changed |\n|---|---|---|\n'
          '| is "I am thinking I may donate a little" a choice or a consideration? | consideration | 4 statements that were choices became `(considers person OPTION)` or a deferral (§1); the extraction instructions and skill say so |\n'
          '| should the engine stop a substitution whose conclusion no longer fits? | yes | a substitute must be of the **same kind** (event for event, preference for preference) as well as the same argument types (§2) |'),
        C('from pathlib import Path\nimport sys, json\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.6')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.6')\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *\n'
          "D = HERE / 'data'\n"
          "load = lambda p: json.loads((D / p).read_text())\n"
          "ev = {}\n"
          "for d in (HERE.parent / 'functional-v0.5/data/evidence', D / 'heldout/evidence', D / 'heldout-2/evidence'):\n"
          "    for f in sorted(Path(d).glob('*.jsonl')):\n"
          "        for l in f.open():\n"
          "            x = json.loads(l); ev[str(x['id'])] = {e['id']: e for e in x['evidence']}\n"
          "words = lambda cid, e: (ev[cid].get(e) or {}).get('words')\n"
          "turn = lambda cid, e: (ev[cid].get(e) or {}).get('turn')"),

        M('## 1. Hedged declarations: which statements changed\n\nEvery choice statement by the person whose words are '
          'tentative was checked by hand. A commitment with a check-question stays a choice.'),
        C("rows = [\n"
          "    ['17850', 'E14', 'consideration', 'none left: the persuader counters with $.60 and the talk ends'],\n"
          "    ['19247', 'E9', 'consideration', 'none left: the persuader says \"That would be amazing!\", the person \"Wonderful.\" (closest case)'],\n"
          "    ['19183', 'E18', 'deferral (already recorded as moves-action-later)', 'none left: \"I\\'ll probably look in to the charity a little more before deciding\" (turn 20)'],\n"
          "    ['15226', 'E14', 'consideration', 'the firm \"I hope $.30 can at least help a little\" (E16); its reason moved there'],\n"
          "    ['4814', 'E19', 'stays a choice', 'a commitment with a check-question'],\n"
          "    ['7497', 'E12', 'stays a choice (donate)', 'the gift is firm; only its size is hedged'],\n"
          "    ['14979', 'E15', 'stays a choice', 'a commitment with a check-question'],\n"
          "    ['18825', 'E16', 'stays a choice', 'a commitment with a check-question']]\n"
          "table(['decision', 'item', 'words', 'turn', 'now', 'the person\\'s stated choice'], [[c, e, words(c, e), turn(c, e), now, rest] for c, e, now, rest in rows])"),

        M('## 2. A substitution must keep the kind\n\nEach substitution the manager has had to undo replaced one kind '
          'by another. The engine now rejects all three before scoring.'),
        C("table(['run', 'replaced', 'kind', 'by', 'kind', 'what the chain then claimed'], [\n"
          "    ['4c', 'asks-for', 'event', 'considers', 'preference', 'that someone asked for the option'],\n"
          "    ['2', 'requires', 'preference', 'moved-by-need', 'state', 'that an option lacks a felt need as a property'],\n"
          "    ['3a', 'puts-first', 'preference', 'moved-by-need', 'state', 'a rule whose exception could no longer hold']])"),

        M('## 3. Run 4d'),
        C("r = load('discovery-run-4d/report.json')\n"
          "table(['set', 'with a stated choice', 'clean before', 'clean after'],\n"
          "      [[n, r[s]['with a stated choice'], r[s]['explained by a clean chain before'], r[s]['explained by a clean chain after']]\n"
          "       for s, n in (('discovery', '40 to learn from'), ('heldout', '20 new, held out'))])\n"
          "a = r['accepted'][0]\n"
          "table(['accepted', 'what it is', 'gain', 'reuse', 'validate: agree / contradict', 'new held-out: fires in, agree / contradict'],\n"
          "      [[a['name'], 'take an affordable option the person is considering', a['gain'], a['reuse'],\n"
          "        f\"{a['validation']['agree']} / {a['validation']['contradict']}\", f\"{a['heldout']['fires in']}: {a['heldout']['consistent']} / {a['heldout']['contradicts']}\"]])"),
        C("layer('discovered-v1')"),
        M('This is the pattern notebook 05 found through a false "asked for" step, now found as a concept, '
          '"the person is considering O", feeding the existing rule `serve-a-wanted-goal`. Every decision it fires in:'),
        C("final = load('discovery-run-4d/final.json')\n"
          "rows = []\n"
          "for s in final:\n"
          "    for cid, x in final[s].items():\n"
          "        hits = sorted({(o, v) for o, v, rs in x.get('fires', []) if any('c-1e10cb' in q for q in rs)})\n"
          "        if not hits: continue\n"
          "        for d in ('discovery', 'heldout', 'heldout-2'):\n"
          "            for f in sorted((D / d / 'observations').glob('*.jsonl')):\n"
          "                for l in f.open():\n"
          "                    o = json.loads(l)\n"
          "                    if o['id'] != cid: continue\n"
          "                    said = '<br>'.join(f\"t{turn(cid, it.get('evidence'))} {it['atom'].split()[-1][:-1]}: {words(cid, it.get('evidence'))}\" for it in o.get('preferences') or [] if it['atom'].startswith('(considers person'))\n"
          "        rows.append([cid, 'new held-out' if s == 'heldout' else 'discovery', said, ', '.join(x['stated'] or ['none']), '; '.join(f'{o} ({v})' for o, v in hits)])\n"
          "table(['decision', 'set', 'what they considered (turn, option, words)', 'stated choice', 'the rule\\'s chains'], rows)"),
        M('**Reading it.** In 8 decisions with a stated choice, every chain to the considered amount agrees. The two that '
          'contradict come from considering both gifts at once ("I\'m thinking about the same", "Still thinking"), so a '
          'chain also reaches "give all". In 17850 and 19247, which now have no stated choice, it predicts "give a '
          'little", the amount they considered.\n\n'
          'With hedges as considerations, a chain through one is not resting on the choice\'s own words: it passes '
          'through what the person held before committing. I kept the rule. It is still a shallow step (considering '
          'leads to taking), and it repairs one failure (12935); **whether it belongs in the library is your call.**'),

        M('## 4. Still not explained cleanly'),
        C("rows = []\n"
          "for s, n in (('discovery', '40 to learn from'), ('heldout', '20 new, held out')):\n"
          "    for cid, x in final[s].items():\n"
          "        if x.get('stated') and not x['explained_clean']:\n"
          "            rows.append([n, cid, ', '.join(x['stated']), 'in the propose fold' if cid in r['folds']['propose'] else 'in the validate fold: never proposed from',\n"
          "                         '; '.join(sorted({f'{o} ({v})' for o, v, _ in x['fires']})) or 'no chain'])\n"
          "table(['set', 'decision', 'stated choice', 'discovery', 'what the chains reach'], rows)"),
        M('| finding | next |\n|---|---|\n'
          '| a discovered rule passed every check and held on new decisions (4 / 1) | kept; your call whether "take what one is considering" belongs in the library |\n'
          '| the kind check stops the substitutions the manager kept undoing | — |\n'
          '| 4814 and 10225 are in the validate fold, so discovery never works on them | rotate the folds, so each failure is proposed from once |\n'
          '| 10055 and 18083: no candidate repairs them | look at what their words say that no rule reads |'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '06_considerations.ipynb')


if __name__ == '__main__':
    build()
