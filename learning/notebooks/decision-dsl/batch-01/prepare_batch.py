"""Prepare the ten samples of verification batch 01 (design/validation/BATCH-01.md).

Two separate steps, run in this order:
    python prepare_batch.py context    # writes data/NN-context.json: what a program may see
    python prepare_batch.py outcomes   # writes data/outcomes.json: the hidden answers, after programs are frozen

The context step never reads a target's own answer. Group information is computed from other people only.
Card-deck samples are the one exception by design: a program predicting trial t may use trials before t, so the
context file holds the whole sequence and the runner reads only earlier trials (see batch-dsl.rkt).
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
ROOT = HERE.parents[3]
DATA = HERE / 'data'
PSYCH = ROOT / 'corpus/psych-101/raw/train/prompts_training.jsonl'
SURVEYS = ROOT.parent / 'data/persona-questionnaire-v1/reference/surveys'
R01 = ROOT / 'corpus/R01/round-01'
SEED = 20260925

TRIPLET = re.compile(r'(\w): (.+?), (\w): (.+?), and (\w): (.+?)\. You press <<(\w)>>')
IPIP_HIDDEN = {  # hidden statement -> (visible partner, relation); chosen from wording alone
    'EXT9': ('EXT8', 'opposite'), 'EST10': ('EST4', 'opposite'), 'AGR7': ('AGR2', 'opposite'),
    'CSN6': ('CSN2', 'same meaning'), 'OPN6': ('OPN3', 'opposite')}


def psych(experiment):
    with open(PSYCH) as f:
        for line in f:
            d = json.loads(line)
            if d['experiment'] == experiment:
                yield d


def triplets(text):
    out = []
    for m in TRIPLET.finditer(text):
        k1, o1, k2, o2, k3, o3, pressed = m.groups()
        keys = {k1: o1, k2: o2, k3: o3}
        out.append({'objects': [o1, o2, o3], 'keys': keys, 'pressed': pressed, 'picked': keys[pressed]})
    return out


def odd_one_out_context():
    """Samples 01-02: one target who saw a repeated triplet; 03: participant 4276's first five triplets."""
    seen = {}
    for d in psych('hebart2023things/exp1.csv'):
        for t in triplets(d['text']):
            seen.setdefault(tuple(sorted(t['objects'])), []).append((d['participant'], t))
    out = {}
    for sample, objects in [('01', ('calculator', 'mulch', 'squirrel')), ('02', ('possum', 'stamp', 'sweeper'))]:
        viewers = sorted(seen[tuple(sorted(objects))], key=lambda v: v[0])
        target_id = random.Random(SEED).choice([v[0] for v in viewers])
        target = next(t for p, t in viewers if p == target_id)
        group = Counter(t['picked'] for p, t in viewers if p != target_id)   # other people only
        out[sample] = {'kind': 'odd-one-out', 'participant': target_id, 'trials': [
            {'objects': target['objects'], 'keys': target['keys']}],
            'group': {'description': f'the other {sum(group.values())} people shown the same three objects',
                      'picked': dict(group)}}
    p4276 = next(d for d in psych('hebart2023things/exp1.csv') if d['participant'] == '4276')
    out['03'] = {'kind': 'odd-one-out', 'participant': '4276',
                 'trials': [{'objects': t['objects'], 'keys': t['keys']} for t in triplets(p4276['text'])[:5]],
                 'group': None}
    return out


DECK = re.compile(r'You press <<(\w)>>\. You win ([\d.]+)\$ and lose ([\d.]+)\$\.')


def card_context():
    """Samples 04-05: the full sequence; the runner may read only trials before the one it predicts."""
    everyone = {d['participant']: [(k, float(w), float(l)) for k, w, l in DECK.findall(d['text'])]
                for d in psych('steingroever2015data/exp1.csv')}
    out = {}
    for sample, pid in [('04', '84'), ('05', '362')]:
        others = [seq for p, seq in everyone.items() if p != pid and len(seq) >= 30]
        # group: share of other players drawing from a bold deck (wins of 70 or more; cautious decks pay 40-60)
        bold = [sum(1 for s in others if s[t][1] >= 70) / len(others) for t in range(20, 30)]
        intro = next(d for d in psych('steingroever2015data/exp1.csv') if d['participant'] == pid)['text']
        decks = re.search(r'labeled (\w), (\w), (\w), and (\w)', intro).groups()
        out[sample] = {'kind': 'card-decks', 'participant': pid, 'decks': list(decks),
                       'trials': [{'trial': i + 1, 'deck': k, 'won': w, 'lost': l}
                                  for i, (k, w, l) in enumerate(everyone[pid][:30])],
                       'predict': list(range(21, 31)),
                       'group': {'description': f'{len(others)} other players',
                                 'share_choosing_bold_decks': [round(b, 2) for b in bold]}}
    return out


def gss_frame():
    import pandas as pd
    path = ROOT.parent / 'data/persona-questionnaire-v1/reference/surveys/GSS_stata.zip'
    cols = ['year', 'id', 'age', 'sex', 'degree', 'marital', 'childs', 'wrkstat', 'income16', 'region', 'relig',
            'pres20', 'satfin']
    with zipfile.ZipFile(path) as z, z.open('GSS_stata/gss7224_r3a.dta') as f:
        raw = io.BytesIO(f.read())
    parts = []
    for c in pd.read_stata(raw, columns=cols, iterator=True, chunksize=20000):
        y = pd.to_numeric(c['year'].astype(str), errors='coerce')
        parts.append(c[y >= 2021])
    df = pd.concat(parts)
    for c in df.columns:
        df[c] = df[c].astype(object).map(lambda v: 'nan' if v is None or (isinstance(v, float) and v != v) else str(v))
    return df


def shares(series):
    counts = Counter(v for v in series if v not in ('nan', 'None'))
    total = sum(counts.values())
    return {'n': total, 'shares': {k: round(v / total, 3) for k, v in counts.most_common()}}


def gss_context(df):
    out = {}
    for sample, year, rid in [('06', '2024', '473'), ('07', '2022', '1529')]:
        me = df[(df['year'] == year) & (df['id'] == rid)].iloc[0]
        voters = df[(df['year'] == year) & (df['pres20'] != 'nan') & ~((df['year'] == year) & (df['id'] == rid))]
        profile = {k: me[k] for k in ['age', 'sex', 'degree', 'marital', 'childs', 'wrkstat', 'income16', 'region', 'relig']}
        groups = {
            'same region and income': shares(voters[(voters['region'] == me['region']) & (voters['income16'] == me['income16'])]['pres20']),
            'same region and religion': shares(voters[(voters['region'] == me['region']) & (voters['relig'] == me['relig'])]['pres20']),
            'same region': shares(voters[voters['region'] == me['region']]['pres20']),
            'all voters surveyed that year': shares(voters['pres20'])}
        out[sample] = {'kind': 'gss-vote', 'year': year, 'respondent': rid, 'profile': profile,
                       'question': 'In 2020, you said you voted for [Biden], [Trump], or someone else?',
                       'options': ['biden', 'trump', 'other candidate'], 'groups': groups}
    # sample 08: R01 case P0010; groups from GSS 2022 and 2024 so the 2021 respondent is not among them
    case = json.loads((R01 / 'cases/P0010.json').read_text())
    attrs = {k: v['display_value'] for k, v in case['recorded_background']['attributes'].items()}
    later = df[df['year'].isin(['2022', '2024'])]
    income = attrs.get('income16')
    brackets = [b for b in later['income16'].unique() if b not in ('nan',)]
    out['08'] = {'kind': 'gss-satisfaction', 'case': 'P0010', 'profile': attrs,
                 'question': 'So far as you and your family are concerned, would you say that you are pretty well '
                             'satisfied with your present financial situation, more or less satisfied, or not '
                             'satisfied at all?',
                 'options': ['pretty well satisfied', 'more or less satisfied', 'not satisfied at all'],
                 'groups': {'same income bracket (2022 and 2024)': shares(later[later['income16'] == income]['satfin']),
                            'everyone (2022 and 2024)': shares(later['satfin'])},
                 'income_brackets_in_order': sorted(brackets, key=_bracket_low),
                 'median_income_bracket': _median_bracket(later['income16'])}
    return out


def _bracket_low(b):
    m = re.search(r'\$([\d,]+)', b)
    if 'under' in b.lower() or 'less' in b.lower():
        return 0
    return int(m.group(1).replace(',', '')) if m else 10 ** 9


def _median_bracket(series):
    vals = sorted((v for v in series if v != 'nan'), key=_bracket_low)
    return vals[len(vals) // 2]


def ipip_context():
    z = zipfile.ZipFile(SURVEYS / 'ipip.zip')
    rows, head = {}, None
    country_sums = {}
    with z.open('IPIP-FFM-data-8Nov2018/data-final.csv') as f:
        r = csv.reader(io.TextIOWrapper(f, encoding='utf-8'), delimiter='\t')
        head = next(r)
        ix = {k: head.index(k) for k in head}
        for i, row in enumerate(r, 1):
            if len(row) != len(head):
                continue
            if i in (183589, 489223):
                rows[i] = row
            if row[ix['IPC']] != '1':
                continue
            c = row[ix['country']]
            for item in IPIP_HIDDEN:
                v = row[ix[item]]
                if v in ('1', '2', '3', '4', '5'):
                    country_sums.setdefault((c, item), Counter())[v] += 1
    texts = {}
    for line in z.read('IPIP-FFM-data-8Nov2018/codebook.txt').decode().splitlines():
        m = re.match(r'^((?:EXT|EST|AGR|CSN|OPN)\d+)\t(.+)$', line)
        if m:
            texts[m.group(1)] = m.group(2)
    out = {}
    for sample, rownum in [('09', 183589), ('10', 489223)]:
        row = rows[rownum]
        ix = {k: head.index(k) for k in head}
        country = row[ix['country']]
        visible = {k: int(row[ix[k]]) for k in texts if k not in IPIP_HIDDEN and row[ix[k]] not in ('0', '')}
        group = {}
        for item in IPIP_HIDDEN:
            counts = country_sums.get((country, item), Counter()).copy()
            counts[row[ix[item]]] -= 1        # leave this respondent out of the group
            total = sum(counts.values())
            group[item] = {'n': total, 'shares': {k: round(v / total, 3) for k, v in sorted(counts.items())}}
        out[sample] = {'kind': 'ipip', 'row': rownum, 'country': country, 'seconds_on_page': int(row[ix['testelapse']]),
                       'scale': {'1': 'Disagree', '2': '(no label)', '3': 'Neutral', '4': '(no label)', '5': 'Agree'},
                       'statements': texts, 'visible_answers': visible,
                       'hidden': {k: {'partner': p, 'relation': rel} for k, (p, rel) in IPIP_HIDDEN.items()},
                       'group': {'description': f'respondents from {country} with one record per IP address',
                                 'by_statement': group}}
    return out


def write_context():
    DATA.mkdir(exist_ok=True)
    samples = {**odd_one_out_context(), **card_context(), **gss_context(gss_frame()), **ipip_context()}
    for sample, ctx in sorted(samples.items()):
        (DATA / f'{sample}-context.json').write_text(json.dumps(ctx, indent=1, ensure_ascii=False))
        print('wrote', f'{sample}-context.json', ctx['kind'])


def write_outcomes():
    out = {}
    for sample in ['01', '02', '03']:
        ctx = json.loads((DATA / f'{sample}-context.json').read_text())
        d = next(d for d in psych('hebart2023things/exp1.csv') if d['participant'] == ctx['participant'])
        mine = triplets(d['text'])
        out[sample] = [next(t['picked'] for t in mine if sorted(t['objects']) == sorted(c['objects']))
                       for c in ctx['trials']]
    for sample in ['04', '05']:
        ctx = json.loads((DATA / f'{sample}-context.json').read_text())
        out[sample] = [t['deck'] for t in ctx['trials'][20:30]]
    df = gss_frame()
    for sample in ['06', '07']:
        ctx = json.loads((DATA / f'{sample}-context.json').read_text())
        out[sample] = df[(df['year'] == ctx['year']) & (df['id'] == ctx['respondent'])].iloc[0]['pres20']
    for line in (R01 / 'answers-heldout.jsonl').read_text().splitlines():
        d = json.loads(line)
        if d.get('id') == 'P0010':
            out['08'] = d
    z = zipfile.ZipFile(SURVEYS / 'ipip.zip')
    with z.open('IPIP-FFM-data-8Nov2018/data-final.csv') as f:
        r = csv.reader(io.TextIOWrapper(f, encoding='utf-8'), delimiter='\t')
        head = next(r)
        for i, row in enumerate(r, 1):
            for sample, rownum in [('09', 183589), ('10', 489223)]:
                if i == rownum:
                    out[sample] = {k: int(row[head.index(k)]) for k in IPIP_HIDDEN}
            if i > 489223:
                break
    (DATA / 'outcomes.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print('wrote outcomes.json')


if __name__ == '__main__':
    {'context': write_context, 'outcomes': write_outcomes}[sys.argv[1]]()
