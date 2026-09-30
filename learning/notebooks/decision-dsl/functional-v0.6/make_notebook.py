"""Build 01_current_implementation.ipynb: functional-v0.6 as it stands, shown on real conversations. No outcome is read.

    python make_notebook.py && jupyter nbconvert --to notebook --execute --inplace 01_current_implementation.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / 'functional-v0.4-agents-pilot-02'   # the agents' records and decisions, as run


def program(cid):
    return (HERE.parent / 'functional-v0.6-case-rerun' / 'data' / 'programs' / f'{cid}.dsl').read_text().strip()


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.6 · the current implementation\n\n'
          '**2026-09-30 · design [functional-v0.6/DESIGN.md](../../../../design/functional-v0.6/DESIGN.md) · runtime '
          '`lib/representation/functional-v0.6` · agents `.claude/agents/decision-*.md` · pilot '
          '[functional-v0.4-agents-pilot-02](../functional-v0.4-agents-pilot-02/README.md) · no outcome is read**\n\n'
          'In each conversation a persuader asks a persuadee to give part of a $2 task payment to Save the Children. '
          'Part 1 follows one person through every step: what they said, what four agents extracted, the program, the '
          'chains the search found, and what the manager (Claude) decided. Part 2 shows a refusal more briefly. Parts 3 '
          'to 5 show the shared rules, the runtime, and all 20 people.'),
        C('from pathlib import Path\nimport sys, json, subprocess\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.6')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.6')\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *'),

        M('## 1. One person from start to end: conversation 18704\n\n### 1.1 What was said\n\n'
          'One row per turn. The persuadee, who decides, is in the right column.'),
        C("conversation('18704')"),
        M('### 1.2 Steps 1–2 · agent `decision-evidence` (no library)\n\n'
          'Every item quotes the words exactly, at the turn they were said, including positions the person later '
          'reversed ("Maybe, not right now." at turn 10).'),
        C("step('18704', 'evidence')"),
        M('### 1.3 Step 3 · agent `decision-function` (no library)\n\n'
          'What each part of the evidence did in the decision: roles, not factors. A reading the words leave open is '
          'marked hypothesis.'),
        C("step('18704', 'functions')"),
        M('### 1.4 Step 4 · agent `decision-case-knowledge` (sees the library)\n\n'
          'The person\'s situation, **one list per kind**: **events** (happened; fixed), **states** (hold now), '
          '**beliefs** (taken to be true), **preferences** (wants, feelings, "I\'d rather"), **habits**, **biases**. '
          'The kind is the structure, not a label on a "fact", so an operation can take one kind: keep every event, '
          'change a preference. Every event the words state is recorded, whether or not a rule reads it, and the cause '
          'the person gives ("since I just had a baby") is linked to what it explains (`because`). Statements (the '
          'choice; approval) are kept apart: they constrain the chains, and no rule reads them.'),
        C("step('18704', 'case')"),
        M('### 1.5 The program\n\n'
          'Assembled from step 4 by code, one section per kind. Each item is written as its kind (`event`, `state`, '
          '`belief`, `preference`, `habit`, `bias`) with its words and turn, and the runtime rejects an item written '
          'as the wrong kind. The rules and the task\'s options come from the library it `uses`.'),
        C(f'%%dsl r18704\n{program("18704")}'),
        M('### 1.6 Step 6 · the chains the search found\n\n'
          'Each chain is a sequence of rule firings from facts to a choice. Chains to different options may both hold: '
          'here "not right now" leads to **nothing**, and the request for "even the little amount" leads to **$1**. No '
          'rule weighs them. A chain whose choice contradicts the binding statement fails.'),
        C("chains(r18704, option='give-nothing')"),
        C("chains(r18704, only='consistent')"),
        M('### 1.7 Step 7 · agent `decision-trace-review`\n\n'
          'The review reads every chain against the words (right thing, right time, right kind) and lists what the '
          'manager must decide. It changes nothing.'),
        C("step('18704', 'review')"),
        M('### 1.8 The manager\'s decisions\n\n'
          'Claude decides what the agents could not: ambiguities between steps (sending an item back for one '
          'revision when needed), and which of the chains that agree with the statement explains the choice. Each '
          'decision is recorded with its reason.'),
        C("decisions('18704')"),

        M('## 2. A refusal: conversation 18311\n\n'
          'Here the manager sent one item back: the evidence agent had left out the persuader\'s answer "over a decade." '
          '(turn 11), so a question the person asked looked unanswered. The revision added it, and the function '
          'agent marked the question resolved.'),
        C("conversation('18311')"),
        C(f'%%dsl r18311\n{program("18311")}'),
        C("chains(r18311, only='consistent')"),
        C("decisions('18311')"),

        M('## 3. The shared library\n\n'
          'Universal knowledge in three layers. **Global** `general-v12`: rules that name no domain, person or '
          'situation. **Domain** `giving-v5`: kinds of goal. **Scenario** `pfg-donation-v5`: this task\'s options and '
          'world facts. Extraction never writes any of it.\n\n'
          'Every rule concludes something with content: what the person can pay, what goal they want served, what the '
          'options are to them, what they will not take. Choice rules read only such conclusions, never a raw fact, so '
          'every chain has at least two steps.'),
        C("library_rules('general-v12')"),
        C("layer('giving-v5')"),
        C("layer('pfg-donation-v5')"),

        M('## 4. The runtime\n\n'
          'What each chain reports, beyond its steps:\n\n'
          '| field | meaning |\n|---|---|\n'
          '| `status` | agrees with the binding statement (the latest), contradicts it, or conflicts with an approval |\n'
          '| `assumes` | readings the words leave open that the chain needs; copies of one sentence count as one reading |\n'
          '| `open_with` | other options the same things said also reach: the chain does not pick between them |\n'
          '| `said_after_the_choice` | **events** after the person first stated the choice: they cannot have led to it |\n'
          '| `voiced_after_the_choice` | states, beliefs, preferences voiced after it: possibly held before |\n'
          '| `from_a_statement` | facts taken from the words of a statement: a choice cannot explain itself |\n\n'
          'Conditions a rule may use: a fact pattern; `(no ...)`; `(all-others ?o PRED)` ("every other option is '
          'PRED"); `(later A B)` (unused by v11). The conformance tests:'),
        C("out = subprocess.run([sys.executable, str(RUNTIME / 'tests' / 'run_tests.py')], capture_output=True, text=True).stdout\n"
          "rows = [l.split(' ', 2)[1:] for l in out.splitlines() if l.startswith(('pass ', 'FAIL '))]\n"
          "table(['test', 'what it checks'], [[n, w] for n, w in rows])\n"
          "md(out.splitlines()[-1])"),

        M('## 5. All 20 people\n\n'
          'The manager\'s verdict for each person (made on the v0.4 run; the v0.6 re-extraction adds events and causes '
          'but changes no verdict): which chain explains the statement, and whether it also picks the amount.'),
        C("rows = []\n"
          "for l in (PILOT / 'decisions.jsonl').open():\n"
          "    d = json.loads(l)\n"
          "    if d['step'] == 'chains':\n"
          "        rows.append([d['id'], d['verdict'], d['chosen'], d['amount'], d['why']])\n"
          "table(['person', 'verdict', 'chain', 'amount', 'why'], rows)\n"
          "from collections import Counter\n"
          "table(['verdict', 'people'], sorted(Counter(r[1] for r in rows).items(), key=lambda x: -x[1]))"),
        C("steps = Counter(json.loads(l)['step'] for l in (PILOT / 'decisions.jsonl').open())\n"
          "table(['manager decisions at step', 'count'], list(steps.items()))"),

        M('## 6. What needs your answer\n\n'
          'Each is a change to the shared rules or to what can be recorded. They are shared by every person, so each '
          'waits for your yes, no or later.\n\n'
          '| # | what the person said | what the program does now | proposed change | your answer |\n|---|---|---|---|---|\n'
          '| 1 | 15308: persuader "I think I will donate .40" (turn 11) → persuadee "I like to donate 0.40" (12). Same in 4405 (".50") and 12167 ("like a buck" → "1 dollar") | finds only "wants to help children → give", which reaches &#36;2 and a small amount equally; nothing explains the 40 cents | rule: when someone present names an amount, the person may take that amount | add? |\n'
          '| 2 | 11953: "we are both here to make money. I do not see you donating your compensation." (16); "Maybe you are getting something if I donate, but no." (20) | nothing leads to &#36;0: the refusal is unexplained | rule: a person who suspects the asker gains from the gift will not give | add? |\n'
          '| 3 | 18083: "I don\'t know if it would actually go to a foundation" | a doubt about the charity must be written twice, once per amount (in 7 people) | record doubt and trust about the charity once; a rule carries it to every amount | change? (future extraction writes these differently) |\n'
          '| 4 | 16955: "I donate to children charity right here in the United States already" (8) | read as "wants children abroad helped", the opposite of the contrast the person draws | rule: giving to one kind does not count as wanting another kind helped when the person sets them against each other | add? |\n'
          '| 5 | 14830: persuader "The payment for this HIT is 30 cents" → "I can certainly donate the 30 cents"; 14596: "earning less than 2 dollars for that time would be a waste for me" | neither can be recorded | two new things to record: what the person believes the payment is; that the pay is too low for the work | add both? |\n'
          '| 6 | 4814: "I feel good about this." (12), then "20 cents for now agreed" (14) | approval is a constraint only (your rule), so the person\'s only positive words explain nothing; 4814 is unexplained | let approval also count toward giving, or keep it a constraint only | keep, or change? |'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '01_current_implementation.ipynb')


if __name__ == '__main__':
    build()
