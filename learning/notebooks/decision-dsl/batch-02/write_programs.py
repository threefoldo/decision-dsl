"""Write the twelve batch-02 programs (grammar search-v0.4, library everyday-v4) from the sample contexts. Run before outcomes.

Rules, readings and policies are those fixed in design/validation/BATCH-02.md. Object features come from
programs/concepts-everyday.dsl and, for the triplet redrawn under the pre-outcome amendment,
programs/concepts-everyday-amendment.dsl (each hashed before any pick was read). The donation commitment codes below were
read from the persuadees' own messages, without the donation field, using the scheme in BATCH-02.md.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
OUT = HERE / 'programs'
CONCEPTS = {m.group(1): m.group(0) for f in ('concepts-everyday.dsl', 'concepts-everyday-amendment.dsl')
            for m in re.finditer(r'^\(thing ([\w-]+) .*$', (OUT / f).read_text(), re.M)}

COMMITMENT = {   # sample -> (code, quoted message it rests on)
    '11': ('firm', "I'm going to donate half .10 - So i Can feed a child for a day"),
    '12': ('firm', 'I will agree to donate $0.15 then.'),
}
CHECKS = [('EXT1', 'EXT4'), ('EST1', 'EST2'), ('AGR4', 'AGR1'), ('OPN7', 'OPN2')]
SATFIN = {'pretty well satisfied': 'pretty-well-satisfied', 'more or less satisfied': 'more-or-less-satisfied',
          'not satisfied at all': 'not-satisfied-at-all'}
VOTE = [('biden', 'biden'), ('trump', 'trump'), ('other candidate', 'other-candidate')]


def ctx(n):
    return json.loads((DATA / f'{n}-context.json').read_text())


def sym(x):
    return x.replace(' ', '-')


def things(objects):
    return '\n'.join('  ' + CONCEPTS[sym(o)] for o in dict.fromkeys(objects))


def odd(n):
    c = ctx(n)
    objs = [o for t in c['trials'] for o in t['objects']]
    head = '(decision odd-one-out\n  (uses everyday-v4)\n  (asks "Which object is the least similar to the other two?")\n'
    if c['group']:
        g = c['group']
        opts = ' '.join(sym(o) for o in c['trials'][0]['objects'])
        picks = ' '.join(f'(picked {sym(o)} {g["picked"].get(o, 0)})' for o in c['trials'][0]['objects'])
        return (head + f'  (options {opts})\n' + things(objs) + f'\n  (group "{g["description"]}"\n    {picks})\n'
                '  (try odd-on-a-salient-feature\n       least-shared-features\n       side-with-the-group)\n'
                '  (answer-with (first-rule-that-answers))\n  (predict once))\n')
    items = '\n                     '.join('(' + ' '.join(sym(o) for o in t['objects']) + ')' for t in c['trials'])
    return (head + things(objs) + '\n  (try odd-on-a-salient-feature\n       least-shared-features)\n'
            '  (answer-with (first-rule-that-answers))\n' + f'  (predict (each item in {items})))\n')


def cards(n):
    c = ctx(n)
    return f'''(decision card-decks
  (uses everyday-v4)
  (asks "Which deck do you draw the next card from?")
  (options {' '.join(c['decks'])})
  (events from "data/{n}-context.json" under trials ordered-by trial choice-in deck)
  (reads big-loss as (more-than-k-times-the-usual-win 2))
  (try stay-after-a-gain-switch-after-a-loss
       prefer-the-best-average-so-far
       avoid-decks-with-a-big-loss
       keep-to-the-same-deck
       try-the-least-tried-deck)
  (answer-with (the-rule-that-best-replays trials 11 to 20))
  (predict (each trial from 21 to 30)))
'''


def vote(n):
    c = ctx(n)
    p = c['profile']
    by = {'same region and income': 'region income', 'same region and religion': 'region religion', 'same region': 'region',
          'all voters surveyed that year': ''}
    groups = '\n'.join(
        f'  (group "{name}" (by{(" " + by[name]) if by[name] else ""}) (people {g["n"]})\n    '
        + ' '.join(f'(share {o} {g["shares"].get(k, 0)})' for k, o in VOTE) + ')'
        for name, g in c['groups'].items())
    age = p['age'] if p['age'] == 'nan' else int(float(p['age']))
    return f'''(decision presidential-vote
  (uses everyday-v4)
  (asks "In 2020, did you vote for Biden, Trump, or someone else?")
  (options biden trump other-candidate)
  (person (age "{age}") (sex "{p['sex']}") (degree "{p['degree']}") (marital "{p['marital']}")
          (children "{p['childs']}") (work "{p['wrkstat']}") (income "{p['income16']}")
          (region "{p['region']}") (religion "{p['relig']}"))
{groups}
  (reads most-people-like-me as (at-least-n-people-and-a-majority 30 0.5))
  (try side-with-the-group)
  (answer-with (most-detailed-group-first reporting conflicts))
  (predict once))
'''


def satisfaction(n):
    c = ctx(n)
    p = c['profile']
    g = c['groups']['same income bracket (2022 and 2024)']
    brackets = ' '.join(f'"{b}"' for b in c['income_brackets_in_order'])
    lately = p.get('finalter', 'unknown')
    person = [f'(age "{p.get("age")}")', f'(degree "{p.get("degree")}")', f'(work "{p.get("wrkstat")}")',
              f'(income "{p.get("income16")}")', f'(region "{p.get("region")}")']
    if lately not in ('unknown', None):
        person.append(f'(financial-situation-lately {sym(lately)})')
    return f'''(decision financial-satisfaction
  (uses everyday-v4)
  (asks "{c['question']}")
  (options pretty-well-satisfied more-or-less-satisfied not-satisfied-at-all)
  (person {chr(10).join(('          ' if i else '') + x for i, x in enumerate(person))})
  (population (median-income "{c['median_income_bracket']}")
              (income-brackets-in-order {brackets}))
  (group "same income bracket, surveyed in 2022 and 2024" (people {g['n']})
    {' '.join(f'(share {SATFIN[k]} {v})' for k, v in g['shares'].items())})
  (try compare-with-own-past
       compare-income-with-the-middle
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
'''


def ipip(n):
    c = ctx(n)
    t, v = c['statements'], c['visible_answers']
    needed = sorted({x for a, b in CHECKS for x in (a, b)} | {h['partner'] for h in c['hidden'].values()})
    lines = [f'  (thing "{t[k]}" (rating {v[k]}))' for k in needed]
    lines += [f'  (thing "{t[h]}" (relation {"opposite-of" if r["relation"] == "opposite" else "same-meaning-as"}) (partner "{t[r["partner"]]}"))'
              for h, r in c['hidden'].items()]
    lines += [f'  (check "{t[a]}" opposite-of "{t[b]}")' for a, b in CHECKS]
    for h in c['hidden']:
        g = c['group']['by_statement'][h]
        lines.append(f'  (group "{c["group"]["description"]}" (about "{t[h]}") (people {g["n"]}) '
                     + ' '.join(f'(share {k} {s})' for k, s in g['shares'].items() if k in '12345') + ')')
    items = '\n                     '.join(f'"{t[h]}"' for h in c['hidden'])
    return ('(decision self-description\n  (uses everyday-v4)\n  (asks "How well does each statement describe you?")\n'
            '  (options on-scale (1 disagree) (2 unlabeled) (3 neutral) (4 unlabeled) (5 agree))\n' + '\n'.join(lines) +
            '\n  (try use-the-related-statement\n       side-with-the-group)\n'
            '  (answer-with (if (applies answers-follow-meanings) use-the-related-statement side-with-the-group))\n'
            f'  (predict (each item in {items})))\n')


def donation(n):
    c = ctx(n)
    code, quote = COMMITMENT[n]
    p = c['profile']
    groups = '\n'.join(
        f'  (group "{name}"{" (by stated-amount)" if "same amount" in name else ""} (people {g["n"]})\n    '
        + ' '.join(f'(share {k} {s})' for k, s in g['shares'].items()) + ')'
        for name, g in c['groups'].items())
    return f'''(decision donation
  (uses everyday-v4)
  (asks "{c['question']}")
  (options donate-as-said give-nothing)
  (person (stated-amount {c['stated_amount']})
          (commitment {code})
          (commitment-words "{quote}")
          (age "{p['age']}") (sex "{p['sex']}") (income "{p['income']}") (benevolence "{p['benevolence']}"))
{groups}
  (try keep-a-stated-promise
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
'''


WRITERS = {'odd-one-out': odd, 'card-decks': cards, 'gss-vote': vote, 'gss-satisfaction': satisfaction,
           'ipip': ipip, 'donation': donation}

if __name__ == '__main__':
    for n in [f'{i:02d}' for i in range(1, 13)]:
        (OUT / f'{n}.dsl').write_text(WRITERS[ctx(n)['kind']](n))
        print('wrote', f'programs/{n}.dsl')
