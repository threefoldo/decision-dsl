"""Read-only checks of assigned snapshots; this is not a construction engine."""
import collections
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUEST = json.loads((ROOT / 'request.json').read_text())
OUT = Path(REQUEST['output'])

def read(path):
    return json.loads(Path(path).read_text())

def norm(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))

refs = [x for xs in REQUEST['inputs'].values() for x in xs] + REQUEST['contracts']
for upstream in REQUEST['upstream'].values():
    refs.extend({'path': str(Path(upstream['output']) / name), 'sha256': sha}
                for name, sha in upstream['hashes'].items())
for ref in refs:
    assert hashlib.sha256(Path(ref['path']).read_bytes()).hexdigest() == ref['sha256'], ref['path']

source = read(REQUEST['inputs']['source'][0]['path'])
store = read(Path(REQUEST['upstream']['observation']['output']) / 'semantic-store.json')
syn = read(Path(REQUEST['upstream']['concept']['output']) / 'synthesis.json')
inp = read(Path(REQUEST['upstream']['concept']['output']) / 'synthesis-input.json')
reg = read(Path(REQUEST['upstream']['concept']['output']) / 'candidate-registry.json')
evidence = {x['id']: x for x in store['evidence_records']}
observations = {x['id']: x for x in store['observations']}
claims = {x['id']: x for x in store['claim_records']}
schema = store['schema']['predicates']
errors = []
for e in evidence.values():
    if source['conversation'][e['char_start']:e['char_end']] != e['words']:
        errors.append(['span', e['id']])
    prefix = source['conversation'][:e['char_start']].split('\n')[-1]
    line = source['conversation'].splitlines()[e['turn'] - 1]
    if not line.startswith(str(e['turn']) + ' ' + e['speaker'].split(':')[-1] + ':'):
        errors.append(['speaker', e['id']])
    if e['utterance_time'] != e['turn'] or e['source_version'] != REQUEST['inputs']['source'][0]['sha256']:
        errors.append(['time_or_version', e['id']])
for o in observations.values():
    args = o['atom']['arguments']
    if [a['type'] for a in args] != schema[o['atom']['predicate']]['arguments']:
        errors.append(['type', o['id']])
    for eid in o['evidence_ids']:
        if eid not in evidence or evidence[eid]['speaker'] != o['speaker'] or evidence[eid]['turn'] != o['utterance_time']:
            errors.append(['observation_evidence', o['id'], eid])
    if 'claim_id' in o and (claims[o['claim_id']]['speaker'] != o['speaker'] or
                            claims[o['claim_id']]['evidence_ids'] != o['evidence_ids']):
        errors.append(['claim', o['id']])
    if 'question_observation_id' in o:
        q = observations[o['question_observation_id']]
        if q['atom']['predicate'] != 'asks_about' or q['utterance_time'] >= o['utterance_time']:
            errors.append(['question_link', o['id']])
assert not errors, errors
assert store['observations'] == inp['observations'] == syn['observation_records']
assert evidence == {e['id']: e for e in syn['evidence_records']}
assert 'targets' not in inp
for key in store:
    if key != 'targets':
        assert store[key] == inp[key], key
target_evidence = {e for t in store['targets'] for e in t['evidence_ids']}
assert not target_evidence.intersection(e for o in observations.values() for e in o['evidence_ids'])
assert [c['turn'] for c in store['coverage']] == list(range(1, 24))
known_ids = set(observations) | {x['id'] for x in store['grounded_observations']} | {x['id'] for x in store['targets']}
assert all(set(c['record_ids']) <= known_ids for c in store['coverage'])

def matched(atom, bindings, case):
    result = []
    for o in observations.values():
        if o['case_id'] != case or o['atom']['predicate'] != atom['predicate']:
            continue
        local = {}
        good = True
        for var, arg in zip(atom['arguments'], o['atom']['arguments']):
            if (var in local and local[var] != arg) or (bindings.get(var) is not None and bindings[var] != arg):
                good = False
                break
            local[var] = arg
        if good:
            result.append(o)
    return result

records = []
for c in syn['aliases'] + syn['candidates']:
    assert c['output_type'] == 'Boolean' and c['missing_evidence'] == 'unknown'
    assert c['dependencies'] == {} and c['body']['temporal'] == []
    declared = {p['name']: p['type'] for p in c['parameters']}
    for atom in c['body']['atoms']:
        assert atom['kind'] == 'observation'
        assert [declared[v] for v in atom['arguments']] == schema[atom['predicate']]['arguments']
    true_count = unknown_count = 0
    for index, ev in enumerate(c['evaluations']):
        matches = [matched(atom, ev['bindings'], ev['case_id']) for atom in c['body']['atoms']]
        expected = 'true' if all(matches) and all(v is not None for v in ev['bindings'].values()) else 'unknown'
        assert ev['value'] == expected, (c['id'], index, expected, ev['value'])
        available = {o['id'] for ms in matches for o in ms}
        assert set(ev['observation_ids']) <= available
        cited = [observations[oid] for oid in ev['observation_ids']]
        assert set(ev['evidence_ids']) == {eid for o in cited for eid in o['evidence_ids']}
        assert {x['observation_id'] for x in ev['qualifications']} == set(ev['observation_ids'])
        for qual in ev['qualifications']:
            o = observations[qual['observation_id']]
            assert all(qual[k] == o[k] for k in ('modality', 'uncertainty', 'event_time', 'utterance_time'))
        if expected == 'true':
            true_count += 1
            assert not ev['missing']
            assert all(any(o['id'] in ev['observation_ids'] for o in ms) for ms in matches)
        else:
            unknown_count += 1
            assert ev['missing']
            assert all(not matches[x['atom']] and x['reason'] == 'missing_observation' for x in ev['missing'])
    # Verify the complete positive join set independently, including reflexive bindings.
    expected_bindings = set()
    for combination in itertools.product(*(matched(atom, {}, '3771') for atom in c['body']['atoms'])):
        bindings = {}
        good = True
        for atom, o in zip(c['body']['atoms'], combination):
            for var, arg in zip(atom['arguments'], o['atom']['arguments']):
                if var in bindings and bindings[var] != arg:
                    good = False
                    break
                bindings[var] = arg
        if good:
            expected_bindings.add(norm(bindings))
    reported_bindings = {norm(ev['bindings']) for ev in c['evaluations'] if ev['value'] == 'true'}
    assert expected_bindings == reported_bindings, c['id']
    records.append({'id': c['id'], 'kind': 'alias' if c in syn['aliases'] else 'composition',
                    'true': true_count, 'unknown': unknown_count,
                    'full_positive_join_agrees': True, 'all_evidence_and_qualifications_agree': True})
for entry in reg:
    c = next(x for x in syn['candidates'] if x['id'] == entry['id'])
    assert entry['definition'] == {k: v for k, v in c.items() if k not in ('id', 'evaluations', 'origins', 'supported_case_ids')}
report = {'snapshot_hashes_checked': len(refs), 'evidence_spans_checked': len(evidence),
          'observations_checked': len(observations), 'claims_checked': len(claims),
          'turns_retained': len(store['coverage']), 'target_evidence_absent_from_premises': True,
          'synthesis_records_preserved_exactly': True, 'registry_definitions_agree': True,
          'evaluation_records_checked': sum(x['true'] + x['unknown'] for x in records), 'concepts': records,
          'limits': ['Literal positive-conjunction evaluation only; no engine replay or unseen counterexample execution.',
                     'Does not independently establish psychological process, prediction, transfer, usefulness, or source truth.']}
(OUT / 'audit.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
