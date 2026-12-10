#!/usr/bin/env python3
"""Replay source-scope controls over frozen CI concepts and selected programs.

These are authored mutations, not new observed workflow outcomes. Definitions and
rule selection remain fixed; target replacement is checked after proof search.
"""
import copy
import json
from pathlib import Path
import sys
import time

BASE = Path(__file__).resolve().parent
SCRIPTS = BASE / 'implementation/.claude/skills/decision-discovery-cycle/scripts'
sys.path.insert(0, str(SCRIPTS))
import constructors
import stages

synthesis = constructors.module('experiment_probe_synthesis', BASE / 'implementation/.claude/skills/decision-concept-stage/scripts/synthesis.py')
reasoning = constructors.module('experiment_probe_reasoning', BASE / 'implementation/.claude/skills/decision-rule-stage/scripts/search.py')


def frozen_output(run, stage):
    state = stages.read(run / 'state.json')
    return run / state['current'][stage] / 'output'


def execute(document, definitions, search_input):
    started = time.perf_counter()
    schema = copy.deepcopy(document['schema'])
    facts = copy.deepcopy(document['observations'])
    values = {}
    for concept in definitions:
        schema['predicates'][concept['id']] = {'arguments': [p['type'] for p in concept['parameters']], 'role': 'premise'}
        values[concept['id']] = synthesis.evaluate(concept, document)
        for index, value in enumerate(values[concept['id']]):
            arguments = [value['bindings'].get(p['name']) for p in concept['parameters']]
            if any(a is None for a in arguments):
                continue
            facts.append({'id': concept['id'] + ':' + str(index), 'case_id': value['case_id'],
                          'atom': {'predicate': concept['id'], 'arguments': arguments},
                          'value': value['value'], 'evidence_ids': value['evidence_ids'],
                          'kind': 'concept', 'modality': 'asserted',
                          'uncertainty': 'certain' if value['value'] != 'unknown' else 'unknown'})
    search = reasoning.search({'schema': schema, 'cases': document['cases'], 'facts': facts,
                               'templates': search_input['templates'], 'targets': document.get('targets', []),
                               'bounds': search_input['bounds']})
    return {'concept_values': values, 'search': search, 'wall_seconds': time.perf_counter() - started}


def run_probes():
    run = BASE / 'ci-policy/run'
    concept_output = frozen_output(run, 'concept')
    rule_output = frozen_output(run, 'rule')
    document = stages.read(concept_output / 'synthesis-input.json')
    observed = stages.read(frozen_output(run, 'observation') / 'semantic-store.json')
    document['targets'] = observed['targets']
    search_input = stages.read(rule_output / 'search-input.json')
    pool = stages.read(concept_output / 'synthesis.json')['candidates']
    called = {atom['predicate'] for template in search_input['templates'] for atom in template['premises']}
    for template in search_input['templates']:
        called.update(choice for choices in template.get('slots', {}).values() for choice in choices)
    definitions = [c for c in pool if c['id'] in called]
    assert definitions, 'Active program must use a generated concept'
    variants = {'baseline': copy.deepcopy(document)}
    selected = [o for o in document['observations'] if o['case_id'] == 'ci-positive' and o['atom']['predicate'] == 'succeeded']
    assert len(selected) == 1
    identity = selected[0]['id']
    for name in ('missing-success', 'other-run', 'other-prerequisite', 'target-replacement', 'identical-replay'):
        doc = copy.deepcopy(document)
        success = next(o for o in doc['observations'] if o['id'] == identity)
        if name == 'missing-success':
            doc['observations'].remove(success)
        elif name == 'other-run':
            success['atom']['arguments'][1]['value'] = 'counterfactual-other-run'
        elif name == 'other-prerequisite':
            success['atom']['arguments'][0]['value'] = 'counterfactual-other-job'
        elif name == 'target-replacement':
            for target in doc['targets']:
                target['atom']['arguments'][1]['value'] = 'target-only-job'
        variants[name] = doc
    results = {}
    folder = BASE / 'probes'; folder.mkdir(exist_ok=True)
    for name, doc in variants.items():
        result = execute(doc, definitions, search_input)
        stages.write(folder / (name + '.json'), {'evidence_class': 'authored counterfactual control', 'input': doc, **result})
        results[name] = result
    original = results['baseline']['search']
    for name in ('target-replacement', 'identical-replay'):
        assert original['cases'] == results[name]['search']['cases'], name
        assert original['candidates'] == results[name]['search']['candidates'], name
    assert original['target_checks'] != results['target-replacement']['search']['target_checks']
    outcomes = {}
    for name, value in results.items():
        positives = {case['case_id']: [f['atom'] for f in case['facts'] if f['atom']['predicate'] == 'dependency_satisfied'] for case in value['search']['cases']}
        assert not any(f['atom']['predicate'] == 'job_started' for case in value['search']['cases'] for f in case['facts'])
        if name in ('missing-success', 'other-run', 'other-prerequisite'):
            assert not positives['ci-positive'], name
        else:
            assert positives['ci-positive'], name
        outcomes[name] = {'wall_seconds': value['wall_seconds'], 'positive_bindings': positives,
                          'target_checks': value['search']['target_checks'],
                          'candidate_count': len(value['search']['candidates'])}
    summary = {'evidence_class': 'authored controls over source-grounded definitions',
               'generator_versions': [synthesis.VERSION, reasoning.VERSION], 'variants': outcomes,
               'target_invariance': 'exact candidates, facts and proofs unchanged',
               'definition_invariance': 'same frozen concepts and selected templates used in all controls'}
    stages.write(BASE / 'probe-results.json', summary)
    return summary


if __name__ == '__main__':
    print(json.dumps(run_probes(), indent=2))
