"""Prepare the twelve samples of verification batch 02 (design/validation/BATCH-02.md).

Two separate steps, run in this order:
    python prepare_batch.py context    # data/NN-context.json: what a program may see
    python prepare_batch.py outcomes   # data/outcomes.json: hidden answers, only after the programs are frozen

Eligibility, exclusions and the seed are those written in BATCH-02.md before any draw, with its pre-outcome
amendment (after the grammar-v0.2 review): odd-one-out triplets need 20 distinct people, groups count each other
person's first response once, the target's first viewing is the one predicted, and each context stores the
participant's verbatim instructions. The context step never reads a target's own answer; group information comes
from other people. Extraction helpers are shared with
batch 01 (../batch-01/prepare_batch.py).
"""
import csv
import io
import json
import random
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'batch-01'))
import prepare_batch as b1  # noqa: E402  (shared helpers: psych, triplets, DECK, gss_frame, shares, brackets, IPIP)

DATA = HERE / 'data'
SEED = 20260927
P4G = b1.ROOT.parent / 'data/decision-corpus/dialogue-persuasion-for-good/persuasionforgood.zip'

EXCLUDED = {'participants': {'6026', '7039', '4276', '84', '362'},
            'triplets': {('calculator', 'mulch', 'squirrel'), ('possum', 'stamp', 'sweeper')},
            'gss': {('2024', '473'), ('2022', '1529')}, 'r01': {'P0010'}, 'ipip_rows': {183589, 489223}}
IPIP_NEEDED = ['EXT1', 'EXT4', 'EST1', 'EST2', 'AGR4', 'AGR1', 'OPN7', 'OPN2', 'EXT8', 'EST4', 'AGR2', 'CSN2', 'OPN3']


def draw(items, k):
    return random.Random(SEED).sample(sorted(items), k)


def instructions(text):
    """The instructions a Psych-101 participant was shown: the first paragraph of their record, verbatim."""
    return text.split('\n\n')[0].strip()


def odd_one_out_context():
    seen = {}
    per_person = {}
    texts = {}
    for d in b1.psych('hebart2023things/exp1.csv'):
        ts = b1.triplets(d['text'])            # in trial order
        per_person[d['participant']] = ts
        texts[d['participant']] = d['text']
        for t in ts:
            seen.setdefault(tuple(sorted(t['objects'])), []).append((d['participant'], t))
    repeated = [k for k, v in seen.items() if len({p for p, _ in v}) >= 20 and k not in EXCLUDED['triplets']]
    out = {}
    for sample, key in zip(['01', '02'], draw(repeated, 2)):
        first = {}                              # each viewer's first viewing of this triplet
        for p, t in seen[key]:
            first.setdefault(p, t)
        candidates = sorted(p for p in first if p not in EXCLUDED['participants'])
        target_id = random.Random(SEED).choice(candidates)
        group = Counter(t['picked'] for p, t in first.items() if p != target_id)
        out[sample] = {'kind': 'odd-one-out', 'participant': target_id, 'instructions': instructions(texts[target_id]),
                       'trials': [{'objects': first[target_id]['objects'], 'keys': first[target_id]['keys']}],
                       'group': {'description': f'the other {sum(group.values())} people shown the same three objects '
                                                '(each person\'s first response)',
                                 'people': sum(group.values()), 'picked': dict(group)}}
    unique = [p for p, ts in per_person.items()
              if p not in EXCLUDED['participants'] and len(ts) >= 5
              and all(len(seen[tuple(sorted(t['objects']))]) == 1 for t in ts[:5])]
    pid = draw(unique, 1)[0]
    out['03'] = {'kind': 'odd-one-out', 'participant': pid, 'instructions': instructions(texts[pid]),
                 'trials': [{'objects': t['objects'], 'keys': t['keys']} for t in per_person[pid][:5]], 'group': None}
    return out


def card_context():
    everyone = {d['participant']: [(k, float(w), float(l)) for k, w, l in b1.DECK.findall(d['text'])]
                for d in b1.psych('steingroever2015data/exp1.csv')}
    texts = {d['participant']: d['text'] for d in b1.psych('steingroever2015data/exp1.csv')}
    eligible = [p for p, seq in everyone.items() if p not in EXCLUDED['participants'] and len(seq) >= 30]
    out = {}
    for sample, pid in zip(['04', '05'], draw(eligible, 2)):
        others = [seq for p, seq in everyone.items() if p != pid and len(seq) >= 30]
        bold = [sum(1 for s in others if s[t][1] >= 70) / len(others) for t in range(20, 30)]
        decks = re.search(r'labeled (\w), (\w), (\w), and (\w)', texts[pid]).groups()
        out[sample] = {'kind': 'card-decks', 'participant': pid, 'decks': list(decks), 'instructions': instructions(texts[pid]),
                       'note': 'trials holds all 30 draws; a rule predicting trial t is given only the draws before t',
                       'trials': [{'trial': i + 1, 'deck': k, 'won': w, 'lost': l} for i, (k, w, l) in enumerate(everyone[pid][:30])],
                       'predict': list(range(21, 31)),
                       'group': {'description': f'{len(others)} other players',
                                 'share_choosing_bold_decks': [round(x, 2) for x in bold]}}
    return out


def gss_context(df):
    voters_all = df[df['pres20'] != 'nan']
    eligible = [(y, i) for y, i in zip(voters_all['year'], voters_all['id']) if (y, i) not in EXCLUDED['gss']]
    out = {}
    for sample, (year, rid) in zip(['06', '07'], draw(eligible, 2)):
        me = df[(df['year'] == year) & (df['id'] == rid)].iloc[0]
        voters = voters_all[(voters_all['year'] == year) & ~(voters_all['id'] == rid)]
        profile = {k: me[k] for k in ['age', 'sex', 'degree', 'marital', 'childs', 'wrkstat', 'income16', 'region', 'relig']}
        groups = {
            'same region and income': b1.shares(voters[(voters['region'] == me['region']) & (voters['income16'] == me['income16'])]['pres20']),
            'same region and religion': b1.shares(voters[(voters['region'] == me['region']) & (voters['relig'] == me['relig'])]['pres20']),
            'same region': b1.shares(voters[voters['region'] == me['region']]['pres20']),
            'all voters surveyed that year': b1.shares(voters['pres20'])}
        out[sample] = {'kind': 'gss-vote', 'year': year, 'respondent': rid, 'profile': profile,
                       'question': 'In 2020, you said you voted for [Biden], [Trump], or someone else?',
                       'options': ['biden', 'trump', 'other candidate'], 'groups': groups}
    cases = sorted(p.stem for p in (b1.R01 / 'cases').glob('P*.json') if p.stem not in EXCLUDED['r01'])
    case_id = draw(cases, 1)[0]
    case = json.loads((b1.R01 / f'cases/{case_id}.json').read_text())
    attrs = {k: v['display_value'] for k, v in case['recorded_background']['attributes'].items()}
    later = df[df['year'].isin(['2022', '2024'])]
    brackets = [x for x in later['income16'].unique() if x != 'nan']
    out['08'] = {'kind': 'gss-satisfaction', 'case': case_id, 'profile': attrs,
                 'question': 'So far as you and your family are concerned, would you say that you are pretty well '
                             'satisfied with your present financial situation, more or less satisfied, or not '
                             'satisfied at all?',
                 'options': ['pretty well satisfied', 'more or less satisfied', 'not satisfied at all'],
                 'groups': {'same income bracket (2022 and 2024)': b1.shares(later[later['income16'] == attrs.get('income16')]['satfin']),
                            'everyone (2022 and 2024)': b1.shares(later['satfin'])},
                 'income_brackets_in_order': sorted(brackets, key=b1._bracket_low),
                 'median_income_bracket': b1._median_bracket(later['income16'])}
    return out


def ipip_context():
    z = zipfile.ZipFile(b1.SURVEYS / 'ipip.zip')
    eligible, rows, head = [], {}, None
    with z.open('IPIP-FFM-data-8Nov2018/data-final.csv') as f:
        r = csv.reader(io.TextIOWrapper(f, encoding='utf-8'), delimiter='\t')
        head = next(r)
        ix = {k: head.index(k) for k in head}
        for i, row in enumerate(r, 1):
            if (len(row) == len(head) and row[ix['IPC']] == '1' and i not in EXCLUDED['ipip_rows']
                    and all(row[ix[k]] in ('1', '2', '3', '4', '5') for k in IPIP_NEEDED)):
                eligible.append(i)
    picks = draw(eligible, 2)
    country_counts = {}
    with z.open('IPIP-FFM-data-8Nov2018/data-final.csv') as f:
        r = csv.reader(io.TextIOWrapper(f, encoding='utf-8'), delimiter='\t')
        next(r)
        for i, row in enumerate(r, 1):
            if len(row) != len(head):
                continue
            if i in picks:
                rows[i] = row
            if row[ix['IPC']] != '1':
                continue
            for item in b1.IPIP_HIDDEN:
                if row[ix[item]] in ('1', '2', '3', '4', '5'):
                    country_counts.setdefault((row[ix['country']], item), Counter())[row[ix[item]]] += 1
    texts = {}
    for line in z.read('IPIP-FFM-data-8Nov2018/codebook.txt').decode().splitlines():
        m = re.match(r'^((?:EXT|EST|AGR|CSN|OPN)\d+)\t(.+)$', line)
        if m:
            texts[m.group(1)] = m.group(2)
    out = {}
    for sample, rownum in zip(['09', '10'], picks):
        row = rows[rownum]
        country = row[ix['country']]
        visible = {k: int(row[ix[k]]) for k in texts if k not in b1.IPIP_HIDDEN and row[ix[k]] not in ('0', '')}
        group = {}
        for item in b1.IPIP_HIDDEN:
            counts = country_counts.get((country, item), Counter()).copy()
            if row[ix[item]] in counts:
                counts[row[ix[item]]] -= 1                     # leave this respondent out of the group
            total = sum(counts.values())
            group[item] = {'n': total, 'shares': {k: round(v / total, 3) for k, v in sorted(counts.items())}}
        out[sample] = {'kind': 'ipip', 'row': rownum, 'country': country, 'seconds_on_page': int(row[ix['testelapse']]),
                       'scale': {'1': 'Disagree', '2': '(no label)', '3': 'Neutral', '4': '(no label)', '5': 'Agree'},
                       'statements': texts, 'visible_answers': visible,
                       'hidden': {k: {'partner': p, 'relation': rel} for k, (p, rel) in b1.IPIP_HIDDEN.items()},
                       'group': {'description': f'respondents from {country} with one record per IP address',
                                 'by_statement': group}}
    return out


def p4g_frames():
    z = zipfile.ZipFile(P4G)
    conv = json.loads(z.read('persuasionforgood_corpus/conversations.json'))
    users = json.loads(z.read('persuasionforgood_corpus/users.json'))
    utts = {}
    with z.open('persuasionforgood_corpus/utterances.jsonl') as f:
        for line in f:
            u = json.loads(line)
            utts.setdefault(u['root'], []).append(u)
    return conv, users, utts


def p4g_context():
    conv, users, utts = p4g_frames()
    meta = {k: (v['meta'] if 'meta' in v else v) for k, v in conv.items()}
    eligible = [k for k, m in meta.items() if (m.get('intended') or 0) > 0]
    out = {}
    for sample, cid in zip(['11', '12'], draw(eligible, 2)):
        m = meta[cid]
        others = [x for k, x in meta.items() if k != cid and (x.get('intended') or 0) > 0]   # the group: other persuadees
        same_amount = [x for x in others if abs(x['intended'] - m['intended']) < 1e-9]
        def rate(xs):
            gave = sum(1 for x in xs if (x.get('donation_ee') or 0) > 0)
            return {'n': len(xs), 'shares': {'donate-as-said': round(gave / len(xs), 3),
                                              'give-nothing': round(1 - gave / len(xs), 3)}}
        dialogue = [{'speaker': 'persuadee' if u['meta']['role'] == 1 else 'persuader', 'text': u['text'].strip()}
                    for u in sorted(utts[cid], key=lambda u: int(u['id']))]
        profile = {k: users[m['user_ee']].get(k) for k in ['age', 'sex', 'edu', 'employment', 'income', 'marital',
                                                          'religion', 'ideology', 'benevolence', 'universalism']}
        out[sample] = {'kind': 'donation', 'conversation': cid, 'stated_amount': m['intended'], 'profile': profile,
                       'question': 'After the conversation, did the persuadee donate as they said, or give nothing?',
                       'options': ['donate-as-said', 'give-nothing'], 'dialogue': dialogue,
                       'groups': {'persuadees who stated the same amount': rate(same_amount),
                                  'all persuadees who stated an intention': rate(others)}}
    return out


def write_context():
    DATA.mkdir(exist_ok=True)
    samples = {**odd_one_out_context(), **card_context(), **gss_context(b1.gss_frame()), **ipip_context(), **p4g_context()}
    for sample, ctx in sorted(samples.items()):
        (DATA / f'{sample}-context.json').write_text(json.dumps(ctx, indent=1, ensure_ascii=False))
        print('wrote', f'{sample}-context.json', ctx['kind'])


def write_outcomes():
    out = {}
    for sample in ['01', '02', '03']:
        ctx = json.loads((DATA / f'{sample}-context.json').read_text())
        d = next(d for d in b1.psych('hebart2023things/exp1.csv') if d['participant'] == ctx['participant'])
        mine = b1.triplets(d['text'])          # in trial order, so next() takes the target's first viewing
        out[sample] = [next(t['picked'] for t in mine if sorted(t['objects']) == sorted(c['objects'])) for c in ctx['trials']]
    for sample in ['04', '05']:
        ctx = json.loads((DATA / f'{sample}-context.json').read_text())
        out[sample] = [t['deck'] for t in ctx['trials'][20:30]]
    df = b1.gss_frame()
    for sample in ['06', '07']:
        ctx = json.loads((DATA / f'{sample}-context.json').read_text())
        out[sample] = df[(df['year'] == ctx['year']) & (df['id'] == ctx['respondent'])].iloc[0]['pres20']
    case = json.loads((DATA / '08-context.json').read_text())['case']
    for line in (b1.R01 / 'answers-heldout.jsonl').read_text().splitlines():
        d = json.loads(line)
        if d.get('id') == case:
            out['08'] = d
    z = zipfile.ZipFile(b1.SURVEYS / 'ipip.zip')
    rows = {json.loads((DATA / f'{s}-context.json').read_text())['row']: s for s in ['09', '10']}
    with z.open('IPIP-FFM-data-8Nov2018/data-final.csv') as f:
        r = csv.reader(io.TextIOWrapper(f, encoding='utf-8'), delimiter='\t')
        head = next(r)
        for i, row in enumerate(r, 1):
            if i in rows:
                out[rows[i]] = {k: int(row[head.index(k)]) for k in b1.IPIP_HIDDEN}
    conv, _, _ = p4g_frames()
    for sample in ['11', '12']:
        cid = json.loads((DATA / f'{sample}-context.json').read_text())['conversation']
        m = conv[cid]['meta'] if 'meta' in conv[cid] else conv[cid]
        out[sample] = {'donation': m['donation_ee'], 'answer': 'donate-as-said' if m['donation_ee'] > 0 else 'give-nothing'}
    (DATA / 'outcomes.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print('wrote outcomes.json')


if __name__ == '__main__':
    {'context': write_context, 'outcomes': write_outcomes}[sys.argv[1]]()
