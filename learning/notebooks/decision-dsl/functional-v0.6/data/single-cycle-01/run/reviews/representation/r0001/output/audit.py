"""Independent frozen-artifact audit; does not import construction helpers."""
import collections
import hashlib
import itertools
import json
from pathlib import Path

review = Path(__file__).resolve().parent.parent
request = json.loads((review / 'request.json').read_text())
out = Path(request['output'])
allowed = {}
for refs in request['inputs'].values():
    for ref in refs:
        allowed[ref['path']] = ref['sha256']
for ref in request['contracts']:
    allowed[ref['path']] = ref['sha256']
for upstream in request['upstream'].values():
    for name, digest in upstream['hashes'].items():
        allowed[str(Path(upstream['output']) / name)] = digest

def read(path):
    return json.loads(Path(path).read_text())

def evidence(path, locator):
    return {'path': path, 'sha256': allowed[path], 'locator': locator}

source_path = request['inputs']['source'][0]['path']
store_path = str(Path(request['upstream']['observation']['output']) / 'semantic-store.json')
synth_path = str(Path(request['upstream']['concept']['output']) / 'synthesis.json')
input_path = str(Path(request['upstream']['concept']['output']) / 'synthesis-input.json')
registry_path = str(Path(request['upstream']['concept']['output']) / 'candidate-registry.json')
source, store, synth, execution, registry = map(read, [source_path, store_path, synth_path, input_path, registry_path])
hash_errors = [p for p, h in allowed.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest() != h]
span_errors = []
text = source['conversation']
for e in store['evidence_records']:
    if text[e['char_start']:e['char_end']] != e['words']:
        span_errors.append(e['id'])
    line = text.splitlines()[e['turn'] - 1]
    if line.split(': ', 1)[0].split(' ', 1)[1] != e['speaker'].split(':')[1]:
        span_errors.append(e['id'] + ':speaker')
records = {r['id']: r for r in store['observations']}
claims = {r['id']: r for r in store['claim_records']}
evidence_ids = {r['id'] for r in store['evidence_records']}
reference_errors = []
for section in ['observations', 'grounded_observations', 'claim_records', 'targets']:
    for r in store[section]:
        if not set(r['evidence_ids']) <= evidence_ids:
            reference_errors.append(r['id'])
        if 'claim_id' in r and r['claim_id'] not in claims:
            reference_errors.append(r['id'] + ':claim')
        if 'question_observation_id' in r:
            q = records[r['question_observation_id']]
            if q['utterance_time'] >= r['utterance_time']:
                reference_errors.append(r['id'] + ':chronology')

def grounded(atom, binding):
    if any(binding.get(v) is None for v in atom['arguments']):
        return []
    arguments = [binding[v] for v in atom['arguments']]
    return [r for r in store['observations'] if r['atom'] == {'predicate': atom['predicate'], 'arguments': arguments} and r['value'] is True]

def binding_key(binding):
    return json.dumps(binding, sort_keys=True)

candidate_audits = []
evaluation_errors = []
for c in synth['aliases'] + synth['candidates']:
    counts = collections.Counter()
    for index, evaluation in enumerate(c['evaluations']):
        matches = [grounded(atom, evaluation['bindings']) for atom in c['body']['atoms']]
        expected = 'true' if all(matches) else 'unknown'
        support = {r['id'] for rows in matches for r in rows}
        spans = {eid for rid in support for eid in records[rid]['evidence_ids']}
        if evaluation['value'] != expected or set(evaluation['observation_ids']) != support or set(evaluation['evidence_ids']) != spans:
            evaluation_errors.append([c['id'], index, 'value-or-support'])
        expected_qualifications = [{'observation_id': rid, **{k: records[rid][k] for k in ['modality', 'uncertainty', 'event_time', 'utterance_time']}} for rid in support]
        if sorted(evaluation['qualifications'], key=lambda r:r['observation_id']) != sorted(expected_qualifications, key=lambda r:r['observation_id']):
            evaluation_errors.append([c['id'], index, 'qualifications'])
        counts[evaluation['value']] += 1
    # Recompute every positively grounded join over recorded observations.
    domains = [[r for r in store['observations'] if r['atom']['predicate'] == atom['predicate']] for atom in c['body']['atoms']]
    expected_positive = set()
    for rows in itertools.product(*domains):
        bindings = {}
        consistent = True
        for atom, r in zip(c['body']['atoms'], rows):
            for v, actual in zip(atom['arguments'], r['atom']['arguments']):
                if v in bindings and bindings[v] != actual:
                    consistent = False
                bindings[v] = actual
        if consistent:
            expected_positive.add(binding_key(bindings))
    actual_positive = {binding_key(e['bindings']) for e in c['evaluations'] if e['value'] == 'true'}
    if expected_positive != actual_positive:
        evaluation_errors.append([c['id'], 'positive-binding-coverage'])
    candidate_audits.append({'id': c['id'], 'classification': 'exact atomic alias' if c in synth['aliases'] else 'literal conjunction hypothesis', 'counts': dict(counts), 'positive_bindings_recomputed': len(expected_positive), 'body_size': c['size'], 'expanded_size': c['expanded_size'], 'temporal_constraints': c['body']['temporal'], 'dependencies': c['dependencies']})

registry_errors = []
for entry in registry:
    c = next(c for c in synth['candidates'] if c['id'] == entry['id'])
    definition = {k:v for k,v in c.items() if k not in ['id', 'evaluations', 'origins', 'supported_case_ids']}
    if definition != entry['definition']:
        registry_errors.append(entry['id'])

target_errors = []
if 'targets' in execution:
    target_errors.append('targets retained')
if any(r['atom']['predicate'] in ['commits_donation', 'question_has_response'] for r in execution['observations']):
    target_errors.append('outcome premises')
if any('one-dollar' in json.dumps(e['bindings']) for c in synth['candidates'] + synth['aliases'] for e in c['evaluations']):
    target_errors.append('one-dollar used in evaluated binding')

audit = {'scope': 'Only request-permitted snapshots and upstream outputs. No construction helper import or runtime replay.', 'pinned_files_hashed': len(allowed), 'hash_errors': hash_errors, 'source_spans_checked': len(store['evidence_records']), 'span_or_speaker_errors': span_errors, 'reference_errors': reference_errors, 'covered_turns': [r['turn'] for r in store['coverage']], 'observations': len(store['observations']), 'grounded_nonexecutable_observations': len(store['grounded_observations']), 'claims': len(store['claim_records']), 'targets': len(store['targets']), 'candidate_audits': candidate_audits, 'evaluation_errors': evaluation_errors, 'registry_errors': registry_errors, 'target_errors': target_errors, 'search': synth['search'], 'metadata_visibility': 'synthesis input retains the one-dollar entity and gaps, but targets are removed and that entity occurs in no premise/evaluation. This is reconstruction and not a masked prediction setup.'}
out.joinpath('audit.json').write_text(json.dumps(audit, indent=2) + '\n')
assert not any([hash_errors, span_errors, reference_errors, evaluation_errors, registry_errors, target_errors]), audit
print(json.dumps({'pinned_files_hashed':len(allowed), 'spans_checked':len(store['evidence_records']), 'evaluations_checked':sum(sum(a['counts'].values()) for a in candidate_audits), 'audit_errors':0, 'search':synth['search']}))
