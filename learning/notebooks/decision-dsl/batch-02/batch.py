"""Shared Python for the batch-02 notebooks: batch 01's helpers (../batch-01/batch.py), pointed at this batch's data.

A cell that starts with `%%dsl NAME` holds only DSL (grammar search-v0.4) and runs in Racket; the result is kept as
the Python variable NAME. Batch 02 differs from batch 01 in three places, handled here:
- odd-one-out groups already count each other person's first response once, and contexts carry the instructions;
- donation samples (PersuasionForGood) are new;
- comparisons are those fixed in design/validation/BATCH-02.md.
"""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('batch01', HERE.parent / 'batch-01' / 'batch.py')
b1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b1)          # registers the %%dsl magic

# batch 01's functions look these up at call time, so pointing them here reuses the functions unchanged
b1.HERE = HERE                        # programs read data/NN-context.json relative to this folder
b1.DATA = HERE / 'data'
b1.instructions = lambda sample: b1.context(sample)['instructions']

md, table, context, show_conclusions, show_outcome, show_search = (
    b1.md, b1.table, b1.context, b1.show_conclusions, b1.show_outcome, b1.show_search)


_b1_outcome = b1.outcome


def outcome(sample):
    c = context(sample)
    if c['kind'] == 'donation':
        return [json.loads((HERE / 'data' / 'outcomes.json').read_text())[sample]['answer']]
    return _b1_outcome(sample)


b1.outcome = outcome


def show_context(sample):
    c = context(sample)
    if c['kind'] == 'odd-one-out':
        md('**Instructions shown to the participant** (Psych-101, `hebart2023things`, verbatim):\n\n> '
           + c['instructions'].replace('\n', ' '))
        table(['trial', 'objects shown'], [[i + 1, ', '.join(t['objects'])] for i, t in enumerate(c['trials'])])
        if c['group']:
            g = c['group']
            md(f'**What {g["description"]} picked** (people, not responses):')
            table(['object', 'people who picked it'], sorted(g['picked'].items(), key=lambda kv: -kv[1]))
        else:
            md('No one else was shown these exact triplets, so there is no group answer to compare with.')
    elif c['kind'] == 'donation':
        md(f'**The setting** (PersuasionForGood, conversation {c["conversation"]}): an online worker (the *persuader*) '
           'tries to persuade another (the *persuadee*) to give part of their task payment to Save the Children. '
           f'At the end the persuadee states an amount: here **${c["stated_amount"]:.2f}**. The question: *{c["question"]}*')
        md('**What the persuadee said**, in their own words (the persuader\'s turns are shortened to their first words):')
        table(['speaker', 'text'], [[d['speaker'], d['text'] if d['speaker'] == 'persuadee' else d['text'][:80] + ('…' if len(d['text']) > 80 else '')]
                                    for d in c['dialogue']])
        table(['profile field', 'value'], list(c['profile'].items()))
        md('**How other persuadees who stated an intention acted** (this persuadee left out):')
        table(['group', 'people', 'donated', 'gave nothing'],
              [[k, g['n'], g['shares']['donate-as-said'], g['shares']['give-nothing']] for k, g in c['groups'].items()])
    else:
        b1.show_context(sample)


def evaluate(sample, result):
    b1.evaluate(sample, result)


def _baselines(sample, result):
    c, o = context(sample), outcome(sample)
    if c['kind'] == 'odd-one-out':
        per_rule = {}
        for d, actual in zip(result['decisions'], o):
            for r in d['rules']:
                per_rule[r['rule']] = per_rule.get(r['rule'], 0) + (r['answer'] == actual)
        rows = [[f'rule: {k}', f'{v} of {len(o)}'] for k, v in per_rule.items()]
        if c['group']:
            g = c['group']['picked']
            top = max(g, key=g.get)
            rows.append([f'group majority ({g[top]} of {sum(g.values())} people picked {top})',
                         f'{int(top.replace(" ", "-") == o[0])} of 1'])
        rows.append(['a random pick', 'one time in three'])
        table(['comparison (fixed in BATCH-02.md)', 'correct'], rows)
    elif c['kind'] == 'donation':
        rows = [[f'majority of: {k} ({g["n"]} people)', max(g['shares'], key=g['shares'].get),
                 'match' if max(g['shares'], key=g['shares'].get) == o[0] else 'miss'] for k, g in c['groups'].items()]
        table(['comparison', 'answer', 'verdict'], rows)
    else:
        b1_baselines(sample, result)


b1_baselines = b1.baselines
b1.baselines = _baselines
