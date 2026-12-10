"""Independent audit of permitted frozen outputs; never reruns/repairs candidates."""
import collections
import hashlib
import itertools
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / 'output'
request = json.loads((BASE / 'request.json').read_text())
def read(stage, name):
    return json.loads((BASE / 'upstream' / stage / name).read_text())
def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + '\n')
allowed = {}
for group in request['inputs'].values():
    for item in group:
        allowed[item['path']] = item['sha256']
for item in request['contracts']:
    allowed[item['path']] = item['sha256']
for stage, upstream in request['upstream'].items():
    for name, digest in upstream['hashes'].items():
        allowed[str(Path(upstream['output']) / name)] = digest
hash_checks = {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() == h for p, h in allowed.items()}
assert all(hash_checks.values())
store = read('observation', 'semantic-store.json')
synthesis = read('concept', 'synthesis.json')
search_input = read('rule', 'search-input.json')
search = read('rule', 'search.json')
source_item = request['inputs']['source'][0]
source = json.loads(Path(source_item['path']).read_text())
observations = {o['id']: o for o in store['observations']}
evidence = {e['id']: e for e in store['evidence_records']}
assert all(source['conversation'][e['char_start']:e['char_end']] == e['words'] for e in evidence.values())
assert all(e['source_version'] == source_item['sha256'] for e in evidence.values())
def argkey(atom):
    return (atom['predicate'], tuple((a['type'], a['value']) for a in atom['arguments']))
evaluation_reviews = []
for candidate in synthesis['aliases'] + synthesis['candidates']:
    for index, evaluation in enumerate(candidate['evaluations']):
        binding = evaluation['bindings']
        matches = []
        for atom in candidate['body']['atoms']:
            rows = []
            for obs in observations.values():
                if obs['atom']['predicate'] != atom['predicate']:
                    continue
                if all(variable in binding and binding[variable] == actual for variable, actual in zip(atom['arguments'], obs['atom']['arguments'])):
                    rows.append(obs)
            matches.append(rows)
        expected = 'true' if all(matches) else 'unknown'
        # No negative records and no temporal operators in these frozen bodies.
        assert not candidate['body']['temporal']
        assert evaluation['value'] == expected, (candidate['id'], index)
        if expected == 'true':
            usable = [rows[0] for rows in matches]
            expected_ids = sorted(set(o['id'] for o in usable))
            expected_evidence = sorted(set(e for o in usable for e in o['evidence_ids']))
            assert sorted(evaluation['observation_ids']) == expected_ids
            assert sorted(evaluation['evidence_ids']) == expected_evidence
        else:
            usable = [o for rows in matches for o in rows]
        evaluation_reviews.append({'candidate_id': candidate['id'], 'evaluation_index': index,
            'value': expected, 'observation_ids': evaluation['observation_ids'],
            'evidence_ids': evaluation['evidence_ids'],
            'source_locators': [evidence[e]['locator'] for e in evaluation['evidence_ids']],
            'utterance_turns': sorted(set(o['utterance_time'] for o in usable)),
            'literal_body_grounded': True,
            'qualification': 'Conjunction only; no topical/causal/reply-content or event-order link beyond shared variables.'})
write('evaluation-traces.json', evaluation_reviews)
input_by_id = {f['id']: f for f in search_input['facts']}
candidate_by_id = {c['id']: c for c in synthesis['candidates']}
case = search['cases'][0]
facts = {f['id']: f for f in case['facts']}
proof_reviews = []
for proof in case['proofs']:
    origin = input_by_id[proof['source_id']]
    fact = facts[proof['conclusion_id']]
    assert proof['kind'] == 'concept'
    assert argkey(origin['atom']) == argkey(fact['atom'])
    assert sorted(origin['evidence_ids']) == sorted(proof['evidence_ids']) == sorted(fact['evidence_ids'])
    assert origin['value'] == 'true'
    identity, idx = proof['source_id'].rsplit(':', 1)
    ev = candidate_by_id[identity]['evaluations'][int(idx)]
    assert ev['value'] == 'true'
    assert proof['dependencies'] == []
    proof_reviews.append({'proof_id': proof['id'], 'fact_id': fact['id'], 'source_id': proof['source_id'],
        'candidate_id': identity, 'evaluation_index': int(idx), 'literal_body_grounded': True,
        'observation_ids': ev['observation_ids'], 'evidence_ids': proof['evidence_ids'],
        'source_locators': [evidence[e]['locator'] for e in proof['evidence_ids']],
        'dependency_limit': 'Frozen search proof is a concept leaf with no observation-DAG edges; upstream evaluation reconstructs its grounding.'})
write('proof-traces.json', proof_reviews)
assert len(proof_reviews) == len(facts) == 377
rejected = {e['fact_id'] for e in search['errors']}
assert rejected == set(observations)
assert all(e['reason'] == 'unsupported fact kind' for e in search['errors'])
assert all(f['atom']['predicate'] not in ('commits_donation', 'question_has_response') for f in facts.values())
assert 'targets' not in read('concept', 'synthesis-input.json')
assert all(o['atom']['predicate'] != 'commits_donation' for o in observations.values())
assert all(f['atom']['predicate'] != 'commits_donation' for f in search_input['facts'])
response_pairs = []
for response in observations.values():
    if response['atom']['predicate'] != 'responds_to':
        continue
    responder, asker, topic = response['atom']['arguments']
    question = next(o for o in observations.values() if o['atom']['predicate'] == 'asks_about' and o['atom']['arguments'] == [asker, topic])
    assert response['utterance_time'] > question['utterance_time']
    response_pairs.append({'question_id': question['id'], 'response_id': response['id'],
        'question_turn': question['utterance_time'], 'response_turn': response['utterance_time'],
        'topic': topic['value'], 'executable_firing_present': False,
        'semantic_premises_available_in_original_observations': True})
write('source-response-pairs.json', response_pairs)
audit = {'hash_checks': hash_checks, 'source_spans_checked': len(evidence),
    'observation_count': len(observations), 'evaluation_values_checked': len(evaluation_reviews),
    'actual_fact_count': len(facts), 'actual_proof_count': len(proof_reviews),
    'actual_fact_predicates': dict(collections.Counter(f['atom']['predicate'] for f in facts.values())),
    'actual_proof_kinds': dict(collections.Counter(p['kind'] for p in case['proofs'])),
    'rejected_source_observations': sorted(rejected),
    'source_supported_response_pairs': len(response_pairs), 'actual_rule_instances': 0,
    'actual_response_outcomes': 0, 'actual_donation_outcomes': 0,
    'target_checks': search['target_checks'], 'target_in_premises': False,
    'counterfactual_execution_performed': False, 'runtime_replay_performed': False,
    'engine_limit': 'Runtime JSON names backend but does not pin search.py/synthesis.py engine code; constructors imports unpinned relative modules. Review audited every existing value/fact/proof without accessing mutable engines or repairing/replaying candidates.'}
write('audit.json', audit)
print(json.dumps({k:v for k,v in audit.items() if k not in ('hash_checks','rejected_source_observations')}, indent=2))
