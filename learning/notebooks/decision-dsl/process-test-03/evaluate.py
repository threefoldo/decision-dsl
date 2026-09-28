"""Step 7 of process test 03: check the freeze, then read the outcomes and score. The pass mark is in README.md."""
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]

lines = (HERE / 'FROZEN-BEFORE-OUTCOMES.sha256').read_text().splitlines()[1:]
for line in lines:
    digest, path = line.split(maxsplit=1)
    if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
        sys.exit(f'freeze broken: {path}')
print('freeze intact:', len(lines), 'entries')

import importlib.util
spec = importlib.util.spec_from_file_location('b2', HERE.parent / 'batch-02' / 'prepare_batch.py')
b2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b2)
conv, _, _ = b2.p4g_frames()
subsets = json.loads((HERE / 'data' / 'subsets.json').read_text())
test = subsets['test']
outcome = {}
for cid in test:
    m = conv[cid]['meta'] if 'meta' in conv[cid] else conv[cid]
    outcome[cid] = 'donate' if (m['donation_ee'] or 0) > 0 else 'give-nothing'
(HERE / 'data' / 'outcomes.json').write_text(json.dumps(outcome, indent=0) + '\n')

ex = {json.loads(l)['id']: json.loads(l) for l in (HERE / 'data' / 'execution.jsonl').open()}
pred = {i: (ex[i]['prediction'] or {}).get('answer') for i in test}
majority = Counter(outcome.values()).most_common(1)[0][0]
hit = {i: pred[i] == outcome[i] for i in test}
base = {'always donate': {i: outcome[i] == 'donate' for i in test},
        f'always the majority ({majority})': {i: outcome[i] == majority for i in test}}
better = max(base, key=lambda k: sum(base[k].values()))
d = [hit[i] - base[better][i] for i in test]
rnd = random.Random(20260929)
boot = sorted(sum(rnd.choice(d) for _ in d) / len(d) for _ in range(5000))
ci = (boot[124], boot[4874])
res = {'n': len(test), 'donated': sum(o == 'donate' for o in outcome.values()),
       'correct': {'LLM programs': sum(hit.values()), **{k: sum(v.values()) for k, v in base.items()}},
       'no prediction (rejected program)': sum(p is None for p in pred.values()),
       'difference vs better baseline': {'baseline': better, 'mean': sum(d) / len(d), 'ci95': ci}}
res['pass'] = res['correct']['LLM programs'] > max(res['correct'][k] for k in base) and ci[0] > 0

# predictions by what the LLM expected to decide (the first answering rule)
by_rule = Counter()
for i in test:
    by = (ex[i]['prediction'] or {}).get('by')
    by_rule[(by, pred[i] == outcome[i])] += 1
res['deciding rule'] = {r: {'decided': by_rule[(r, True)] + by_rule[(r, False)], 'correct': by_rule[(r, True)]}
                        for r in sorted({r for r, _ in by_rule}, key=str)}
# generalization of each rule: when it gives an answer, how often is that the person's choice
gen = Counter()
for i in test:
    for r in (ex[i]['prediction'] or {}).get('rules', []):
        if r['answer'] is not None:
            gen[(r['rule'], r['answer'] == outcome[i])] += 1
res['rule generalization'] = {r: {'answered': gen[(r, True)] + gen[(r, False)], 'correct': gen[(r, True)]}
                              for r in sorted({r for r, _ in gen})}
# rival paths: how many paths reach the person's actual choice
npaths = Counter(len((ex[i].get('paths') or {}).get(outcome[i]) or []) for i in test)
res['paths reaching the actual choice'] = dict(sorted(npaths.items()))
# stability
run2 = json.loads((HERE / 'data' / 'run2-predictions.json').read_text())
res['stability'] = {'same prediction in run 2': sum(run2[i] == pred[i] for i in run2), 'of': len(run2)}
# representation check (outcome-independent, repeated here for the report)
w = [x for i in test for x in ex[i].get('whatifs', [])]
res['representation'] = {'what-ifs': len(w), 'agree': sum(1 for x in w if x.get('agrees')),
                         'disagree': sum(1 for x in w if x.get('agrees') is False),
                         'not applicable': sum(1 for x in w if x.get('result') is None),
                         'programs by number of settled what-ifs': dict(sorted(Counter(len(ex[i].get('whatifs', [])) for i in test).items()))}
# provenance (pipeline step 7): outcome-independent counts, then accuracy by what the prediction rests on
res['provenance'] = {
    'paths by label': dict(Counter(x['label'] for i in test for ps in (ex[i].get('path_detail') or {}).values() for x in (ps or []))),
    'predictions by label': dict(Counter(str(ex[i].get('prediction_label')) for i in test)),
    'gaps by kind': dict(Counter(x.get('kind') for i in test for x in ex[i].get('gaps', []))),
    'programs with an unimplemented function': sum(bool(ex[i].get('unimplemented_functions')) for i in test)}
lab = Counter((str(ex[i].get('prediction_label')), hit[i]) for i in test)
res['correct by prediction label'] = {l: {'predicted': lab[(l, True)] + lab[(l, False)], 'correct': lab[(l, True)]}
                                      for l in sorted({l for l, _ in lab})}
dis = [json.loads(l) for l in (HERE / 'data' / 'disagreements.jsonl').open()]
res['disagreement causes'] = dict(Counter(x['cause'] for x in dis))
(HERE / 'data' / 'results.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
