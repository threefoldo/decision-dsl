"""Build 01_chains_on_three_conversations.ipynb: functional-v0.1 run on conversations 1154, 2083 and 4365.
The programs are lib/representation/functional-v0.1/examples/*.dsl; the what-if variants are made here by removing
facts, and each removal is asserted. No outcome is read.

    python make_notebook.py && jupyter nbconvert --to notebook --execute --inplace 01_chains_on_three_conversations.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
EX = HERE.parents[3] / 'lib/representation/functional-v0.1/examples'


def program(cid):
    return '\n'.join(l for l in (EX / f'{cid}.dsl').read_text().splitlines() if not l.startswith(';;')).strip()


def without(text, *needles):
    lines = text.splitlines()
    keep = [l for l in lines if not any(n in l for n in needles)]
    assert len(keep) == len(lines) - len(needles), needles
    return '\n'.join(keep)


def build():
    p1154, p2083, p4365 = program('1154'), program('2083'), program('4365')
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.1: chains of shared rules, on three real conversations\n\n'
          '**2026-09-28 · design [functional-v0.1/NOTE.md](../../../../design/functional-v0.1/NOTE.md) · runtime '
          '`lib/representation/functional-v0.1` · no outcome is read**\n\n'
          '**What changed, on one case.** Conversation 1154 says "No thank you. I donate to other organizations on a '
          'yearly basis already" and "Grinding it out to make all ends meet". Grammar v0.4 predicted *give nothing* '
          'with one rule, `explicit-refusal-wins`, which reads the "No thank you" and returns the answer. Here, no '
          'rule may read the person\'s statement of their choice. The same prediction has to come from a chain of '
          'shared rules that start from the reasons.\n\n'
          'Run each cell with Shift+Enter, starting with the setup cell. A `%%dsl` cell holds only a program; it runs '
          'in Racket.'),
        C('from pathlib import Path\nimport sys\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.1')\n"
          "            if (p / 'view.py').is_file())\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *'),
        M('## 1. The shared rules\n\n'
          'Every program below uses the same library, `general-v1`. No rule mentions money, charity or donation, '
          'and the rules are not written from any single conversation; extraction produces only facts and '
          'preferences. A rule adds a conclusion that later rules can use, or chooses an option.\n\n'
          'This library is illustrative: eleven rules, written by hand from these three conversations. Small rules '
          'that feed each other (a reason, affordability, then a choice) are what make chains, and each can be '
          'reused on its own.'),
        C('library_rules()'),
        M('## 2. Conversation 1154\n\n'
          'The program holds facts only: the person\'s words, the options and what they cost, one piece of world '
          'knowledge, and the target (what the person said they would do), which no rule can read.'),
        C(f'%%dsl r1154\n{p1154}'),
        C('chains(r1154)'),
        M('Two chains, from two different reasons, reach *give nothing*. Neither uses "No thank you."; it is the '
          'target they reproduce.\n\nSome rules could not fire because something about the person is unknown; the search says what:'),
        C('blocked(r1154)'),
        M('**What if neither reason had been said?** Remove both facts and search again.'),
        C(f'%%dsl r1154_none\n{without(p1154, "(needed-for task-pay", "(contributes-regularly")}'),
        C('chains(r1154_none)\nblocked(r1154_none)'),
        M('No chain reaches either option. A reason to donate would need the person to value the goal, or a peer to '
          'take the option, and nothing in the conversation says either. The search reports what is missing instead '
          'of guessing.'),
        M('## 3. Conversation 2083\n\n'
          'The persuadee refuses, objects that the charity helps children abroad instead of at home, says "if I '
          'wasn\'t living paycheck to paycheck I would not be doing them", and hears the persuader say "I\'m in the '
          'same boat" and "I will donating a dollar". They end with "I will donate .12". There are three options: '
          'all of the pay, a small part, or nothing.'),
        C(f'%%dsl r2083\n{p2083}'),
        C('chains(r2083)'),
        M('The paycheck fact does not decide anything by itself. It rules out giving *all* of the pay, which is not '
          'free to spend, and leaves the small part open, because a small part stays free '
          '(`large-part-is-not-free` does not fire on it).\n\n'
          '**What if the paycheck had not been mentioned?**'),
        C(f'%%dsl r2083_no_need\n{without(p2083, "(needed-for task-pay")}'),
        C("chains(r2083_no_need, 'donate-all')"),
        M('Without that fact, giving all of it is reachable too. The need is what separates the two donate options.\n\n'
          '"it should be helping our own" (`puts-first person own-country`) is used by **no** rule. That is a gap '
          'in the shared library, found by running it; it is not fixed by writing a rule for this person.'),
        M('## 4. Conversation 4365: one uncertain reading, two accounts\n\n'
          'Turn 9, "You can send me the information with the email you have on file for me.", could postpone the '
          'donation, or could just ask for a receipt. The program marks that fact as a **hypothesis**, and the '
          'search runs with and without it.'),
        C(f'%%dsl r4365\n{p4365}'),
        C('chains(r4365)'),
        M('Each chain says what it assumes. The bills in turn 4 attach to the weekly paycheck, not to the task pay, so '
          'they rule nothing out; v0.4 had recorded them as a money worry that blocked giving. Because the two '
          'accounts rest on opposite readings of turn 9, the runtime gives **no prediction**. The case turns on that '
          'reading, and the output says so.'),
        M('## 5. A program cannot carry its own rule\n\n'
          'If extraction could write rules, every conversation could get a rule that says what it did. The runtime '
          'rejects a program that contains one.'),
        C('%%dsl rejected\n'
          '(decision t (uses general-v1) (asks "?")\n'
          '  (options (donate (costs task-pay)) (give-nothing (costs nothing)))\n'
          '  (facts)\n'
          '  (rule this-person-donates (says "This person donates.") (source "extraction")\n'
          '    (when (option donate)) (then (choose donate))))'),
        M('## 6. What comes next\n\n'
          '1. **Library maintenance, separate from extraction.** Collect gaps like `puts-first` across many '
          'conversations. A new rule must name no domain, person or situation, apply in at least two domains, and be '
          'reviewed and versioned before any program using it is scored.\n'
          '2. **Extraction, step 4 of the pipeline:** facts and preferences in the library\'s predicates, each with '
          'the person\'s words; statements of the choice as targets; gaps where no shared rule applies; never a '
          'rule.\n'
          '3. **Pilot:** 20 new conversations, outcome-blind.'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '01_chains_on_three_conversations.ipynb')


if __name__ == '__main__':
    build()
