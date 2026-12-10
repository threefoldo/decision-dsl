#!/usr/bin/env python3
"""Bounded positive typed rule instantiation and target-independent proof search.

API: instantiate_templates(document), search(document). JSON CLI: search.py INPUT
--output OUTPUT; '-' uses stdio. This adapter does not invoke the Racket runtime.

schema.predicates maps names to {arguments: [type,...], role: premise|outcome,
scope_arguments?: [index,...]}. Outcome rivals must agree on scope arguments.
Without a scope declaration, all unequal outcomes of that predicate are rivals.
Templates: {id, meaning, parameters:[{name,type}], premises:[atom], head:atom,
slots?: {slot_name:[declared_predicate,...]}}. Atom arguments are variable names
or typed scalar constants {type,value}. Predicate '$slot_name' instantiates only
its declared choices. Premises are positive conjunctions; head variables must be
bound. Modality, negation, exception and temporal operators are unsupported.
Encode context, occurrence and commitment identities as explicit typed arguments.

facts: [{id,case_id,atom:{predicate,arguments:[{type,value},...]},evidence_ids:[...],
value?:true|false|null|"true"|"false"|"unknown", modality?:"asserted",
uncertainty?:"certain",kind?:"observation"|"concept"}]. Only certain, asserted,
evidenced true facts enter search. Outcomes never enter as facts or premises.
Concepts are pre-evaluated facts, not computed or revised here. targets are a
separate list of {id,case_id,atom}; inference never reads their atoms.

bounds optionally overrides recorded DEFAULT_BOUNDS. Candidate, input, join,
fact, proof and depth bounds preserve explicit truncation, never absence claims.
Unsupported template/input records remain errors; malformed global schema raises
SearchError. Search completeness concerns this finite adapter, not semantic truth.
"""
import argparse
import copy
import hashlib
import itertools
import json
import math
import sys
from collections import deque

VERSION = 'typed-positive-rules-1'
DEFAULT_BOUNDS = {'max_candidates': 100, 'max_template_variants': 1000,
                  'max_input_facts': 10000, 'max_steps': 20000,
                  'max_facts': 1000, 'max_proofs': 2000, 'max_depth': 8}


class SearchError(ValueError):
    pass


def _json(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


def _id(prefix, x):
    return prefix + hashlib.sha256(_json(x).encode()).hexdigest()[:24]


def _ensure(value, message):
    if not value:
        raise SearchError(message)


def _schema(document):
    schema = document.get('schema', {}).get('predicates')
    _ensure(isinstance(schema, dict) and schema, 'nonempty schema.predicates required')
    for name, spec in schema.items():
        _ensure(isinstance(name, str) and name and isinstance(spec, dict), 'invalid predicate declaration')
        types = spec.get('arguments')
        _ensure(isinstance(types, list) and all(isinstance(t, str) and t for t in types), 'predicate argument types required')
        _ensure(spec.get('role', 'premise') in ('premise', 'outcome'), 'unsupported predicate role')
        scope = spec.get('scope_arguments', [])
        _ensure(isinstance(scope, list) and all(type(i) is int and 0 <= i < len(types) for i in scope)
                and len(scope) == len(set(scope)), 'invalid scope argument indices')
    return schema


def _bounds(document):
    settings = document.get('bounds', {})
    _ensure(isinstance(settings, dict) and not set(settings) - set(DEFAULT_BOUNDS), 'unknown bounds')
    result = dict(DEFAULT_BOUNDS, **settings)
    _ensure(all(type(v) is int and v > 0 for v in result.values()), 'bounds must be positive integers')
    return result


def _typed(arg, expected):
    _ensure(isinstance(arg, dict) and set(arg) == {'type', 'value'} and arg['type'] == expected,
            'typed argument mismatch')
    value = arg['value']
    _ensure(value is not None and type(value) in (str, int, float, bool), 'non-null scalar argument required')
    _ensure(type(value) is not float or math.isfinite(value), 'nonfinite argument')
    return arg


def _atom(atom, schema, variables=None, premise=False):
    _ensure(isinstance(atom, dict) and set(atom) == {'predicate', 'arguments'}, 'positive atom requires only predicate and arguments')
    p, args = atom['predicate'], atom['arguments']
    _ensure(isinstance(p, str) and p in schema, 'undeclared predicate')
    if premise:
        _ensure(schema[p].get('role') != 'outcome', 'outcome predicate in premise')
    _ensure(isinstance(args, list) and len(args) == len(schema[p]['arguments']), 'wrong atom arity')
    used = set()
    for arg, expected in zip(args, schema[p]['arguments']):
        if isinstance(arg, str) and variables is not None:
            _ensure(variables.get(arg) == expected, 'variable type mismatch or undeclared variable')
            used.add(arg)
        else:
            _typed(arg, expected)
    return used


def _definition(template, chosen, schema):
    allowed = {'id', 'meaning', 'parameters', 'premises', 'head', 'slots'}
    _ensure(isinstance(template, dict) and not set(template) - allowed, 'unsupported template fields/operators')
    _ensure(isinstance(template.get('id'), str) and template['id'], 'template id required')
    _ensure(isinstance(template.get('meaning'), str) and template['meaning'].strip(), 'explicit operational meaning required')
    params = template.get('parameters')
    _ensure(isinstance(params, list), 'typed parameters required')
    variables = {}
    for p in params:
        _ensure(isinstance(p, dict) and set(p) == {'name', 'type'}, 'invalid parameter')
        name, kind = p['name'], p['type']
        _ensure(isinstance(name, str) and name and isinstance(kind, str) and kind and name not in variables, 'invalid or duplicate parameter')
        variables[name] = kind
    premises = template.get('premises')
    _ensure(isinstance(premises, list) and premises, 'nonempty positive premises required')
    atoms = copy.deepcopy(premises + [template.get('head')])
    for atom in atoms:
        _ensure(isinstance(atom, dict), 'invalid atom')
        p = atom.get('predicate')
        if isinstance(p, str) and p.startswith('$'):
            _ensure(p[1:] in chosen, 'undeclared predicate slot')
            atom['predicate'] = chosen[p[1:]]
    bound = set()
    for atom in atoms[:-1]:
        bound |= _atom(atom, schema, variables, premise=True)
    head_used = _atom(atoms[-1], schema, variables)
    _ensure(head_used <= bound, 'unbound head variable')
    _ensure(set(variables) == bound, 'unused template parameter')
    used_slots = {a['predicate'][1:] for a in premises + [template['head']]
                  if isinstance(a.get('predicate'), str) and a['predicate'].startswith('$')}
    _ensure(set(chosen) == used_slots, 'unused template slot')
    # Conjunction order and parameter declaration order do not alter identity.
    body = sorted({_json(a): a for a in atoms[:-1]}.values(), key=_json)
    return {'parameters': sorted(params, key=lambda p: p['name']), 'premises': body,
            'head': atoms[-1], 'meaning': template['meaning']}


def instantiate_templates(document):
    """Enumerate declared predicate slots, preserving rejected variants and budgets."""
    schema, bounds = _schema(document), _bounds(document)
    templates = document.get('templates', [])
    _ensure(isinstance(templates, list), 'templates must be a list')
    registry, errors, seen, visited, stop, total = {}, [], set(), 0, None, 0
    for index, template in sorted(enumerate(templates), key=lambda pair: _json(pair[1])):
        origin = template.get('id', f'template-{index}') if isinstance(template, dict) else f'template-{index}'
        try:
            _ensure(isinstance(template, dict), 'template must be an object')
            _ensure(origin not in seen, 'duplicate template id')
            seen.add(origin)
            slots = template.get('slots', {})
            _ensure(isinstance(slots, dict), 'slots must be an object')
            names, choices = [], []
            for name, values in sorted(slots.items()):
                _ensure(isinstance(name, str) and name and isinstance(values, list) and values,
                        'slot requires named nonempty choices')
                _ensure(all(isinstance(v, str) and v in schema for v in values), 'slot choice must be a declared predicate')
                names.append(name); choices.append(sorted(set(values)))
            total += math.prod(map(len, choices))
            for combination in itertools.product(*choices):
                if visited >= bounds['max_template_variants']:
                    stop = 'max_template_variants'; break
                chosen = dict(zip(names, combination)); visited += 1
                try:
                    definition = _definition(template, chosen, schema)
                    identity = _id('r_', definition)
                    if identity not in registry:
                        if len(registry) >= bounds['max_candidates']:
                            stop = 'max_candidates'; break
                        registry[identity] = {'id': identity, 'definition': definition, 'origins': []}
                    registry[identity]['origins'].append({'template_id': origin, 'slots': chosen})
                except (SearchError, TypeError, KeyError) as error:
                    errors.append({'template_id': origin, 'slots': chosen, 'reason': str(error)})
            if stop:
                break
        except (SearchError, TypeError, KeyError) as error:
            errors.append({'template_id': origin, 'reason': str(error)})
    return {'generator': VERSION, 'candidates': sorted(registry.values(), key=lambda c: c['id']),
            'errors': sorted(errors, key=_json), 'bounds': bounds,
            'search': {'variants_visited': visited, 'variants_counted': total,
                       'unvisited': 'unknown' if stop else 0, 'stop_reason': stop}}


def _ground(atom, binding):
    return {'predicate': atom['predicate'], 'arguments': [binding[a] if isinstance(a, str) else a for a in atom['arguments']]}


def _match(pattern, ground, binding):
    if pattern['predicate'] != ground['predicate']:
        return None
    extended = dict(binding)
    for p, arg in zip(pattern['arguments'], ground['arguments']):
        if isinstance(p, str):
            if p in extended and _json(extended[p]) != _json(arg):
                return None
            extended[p] = arg
        elif _json(p) != _json(arg):
            return None
    return extended


def _case_search(case, rows, candidates, bounds):
    facts, proofs = {}, {}
    stop_reasons, blocked, steps = set(), set(), 0
    input_truncated = False

    def fact_id(atom):
        return _id('f_', {'case_id': case, 'atom': atom})

    for row in rows:
        atom, evidence = row['atom'], row['evidence_ids']
        fid = fact_id(atom)
        pid = _id('p_', {'case_id': case, 'source_id': row['id'], 'atom': atom, 'evidence_ids': evidence})
        if fid not in facts and len(facts) >= bounds['max_facts']:
            stop_reasons.add('max_facts'); input_truncated = True; break
        if len(proofs) >= bounds['max_proofs']:
            stop_reasons.add('max_proofs'); input_truncated = True; break
        proofs[pid] = {'id': pid, 'kind': row.get('kind', 'observation'), 'source_id': row['id'],
                       'conclusion_id': fid, 'dependencies': [], 'evidence_ids': evidence,
                       'depth': 0}
        facts.setdefault(fid, {'id': fid, 'atom': atom, 'proof_ids': [], 'depth': 0})['proof_ids'].append(pid)

    def reaches(start, target):
        visited, pending = set(), [start]
        while pending:
            current = pending.pop()
            if current == target:
                return True
            if current in visited:
                continue
            visited.add(current)
            pending.extend(d for pid in facts[current]['proof_ids'] for d in proofs[pid]['dependencies'])
        return False

    changed = not input_truncated
    while changed and not stop_reasons - {'max_depth'}:
        changed = False
        pool = sorted(facts.values(), key=lambda f: f['id'])
        for candidate in candidates:
            definition = candidate['definition']
            states = [({}, [])]
            for atom in definition['premises']:
                next_states = []
                for binding, dependencies in states:
                    for row in pool:
                        if steps >= bounds['max_steps']:
                            stop_reasons.add('max_steps'); break
                        steps += 1
                        joined = _match(atom, row['atom'], binding)
                        if joined is not None:
                            next_states.append((joined, dependencies + [row['id']]))
                    if 'max_steps' in stop_reasons:
                        break
                states = next_states
                if 'max_steps' in stop_reasons:
                    break
                if not states:
                    blocked.add((candidate['id'], atom['predicate']))
                    break
            if 'max_steps' in stop_reasons:
                break
            for binding, dependencies in states:
                head = _ground(definition['head'], binding)
                fid = fact_id(head)
                deps = sorted(set(dependencies))
                pid = _id('p_', {'case_id': case, 'rule_id': candidate['id'], 'bindings': binding,
                                'conclusion_id': fid, 'dependencies': deps})
                if pid in proofs:
                    continue
                if any(reaches(d, fid) for d in deps):
                    blocked.add((candidate['id'], 'cyclic-proof')); continue
                depth = 1 + max(facts[d]['depth'] for d in deps)
                if depth > bounds['max_depth']:
                    stop_reasons.add('max_depth'); continue
                if len(proofs) >= bounds['max_proofs']:
                    stop_reasons.add('max_proofs'); break
                if fid not in facts and len(facts) >= bounds['max_facts']:
                    stop_reasons.add('max_facts'); break
                proofs[pid] = {'id': pid, 'kind': 'rule', 'rule_id': candidate['id'],
                               'conclusion_id': fid, 'dependencies': deps, 'bindings': binding, 'depth': depth}
                fact = facts.setdefault(fid, {'id': fid, 'atom': head, 'proof_ids': [], 'depth': depth})
                fact['depth'] = min(fact['depth'], depth); fact['proof_ids'].append(pid)
                changed = True
            if stop_reasons - {'max_depth'}:
                break

    # Traverse the acyclic proof graph once; shared subgraphs do not multiply work.
    supports, waiting, dependents = {}, {}, {fid: set() for fid in facts}
    for fid, fact in facts.items():
        supports[fid] = {e for pid in fact['proof_ids'] for e in proofs[pid].get('evidence_ids', [])}
        dependencies = {d for pid in fact['proof_ids'] for d in proofs[pid]['dependencies']}
        waiting[fid] = len(dependencies)
        for dep in dependencies:
            dependents[dep].add(fid)
    ready = deque(sorted(fid for fid in facts if not waiting[fid]))
    while ready:
        fid = ready.popleft()
        for child in sorted(dependents[fid]):
            supports[child].update(supports[fid]); waiting[child] -= 1
            if not waiting[child]:
                ready.append(child)
    for fid, fact in facts.items():
        fact['proof_ids'].sort(); fact['evidence_ids'] = sorted(supports[fid])
    for proof in proofs.values():
        if proof['kind'] == 'rule':
            proof['evidence_ids'] = sorted({e for d in proof['dependencies'] for e in facts[d]['evidence_ids']})
    return {'case_id': case, 'facts': sorted(facts.values(), key=lambda f: f['id']),
            'proofs': sorted(proofs.values(), key=lambda p: p['id']),
            'blocked': [{'rule_id': r, 'reason': p, 'absence': 'unknown', 'phase': 'during-search'} for r, p in sorted(blocked)],
            'search': {'steps': steps, 'stop_reasons': sorted(stop_reasons),
                       'exhausted': not stop_reasons, 'unvisited': 'unknown' if stop_reasons else 0}}


def search(document):
    """Search fixed declared theories without consulting reconstruction targets."""
    schema, bounds = _schema(document), _bounds(document)
    generated = instantiate_templates(document)
    cases = document.get('cases')
    _ensure(cases is None or isinstance(cases, list) and all(isinstance(c, str) and c for c in cases), 'invalid cases')
    if cases is not None:
        _ensure(len(cases) == len(set(cases)), 'duplicate case ids')
    source = document.get('facts', [])
    _ensure(isinstance(source, list), 'facts must be a list')
    errors, excluded, admitted, ids = list(generated['errors']), [], [], set()
    observed_cases = set()
    input_stop = len(source) > bounds['max_input_facts']
    for index, row in sorted(enumerate(source), key=lambda pair: _json(pair[1]))[:bounds['max_input_facts']]:
        identity = row.get('id', f'fact-{index}') if isinstance(row, dict) else f'fact-{index}'
        try:
            _ensure(isinstance(row, dict) and isinstance(row.get('id'), str) and row['id'], 'fact id required')
            _ensure(identity not in ids, 'duplicate source id'); ids.add(identity)
            _ensure(isinstance(row.get('case_id'), str) and row['case_id'], 'fact case_id required')
            _ensure(cases is None or row['case_id'] in cases, 'fact outside declared cases')
            observed_cases.add(row['case_id'])
            _atom(row.get('atom'), schema)
            evidence = row.get('evidence_ids', [])
            _ensure(isinstance(evidence, list) and all(isinstance(e, str) and e for e in evidence), 'evidence IDs must be strings')
            if row.get('role', schema[row['atom']['predicate']].get('role', 'premise')) == 'outcome' or schema[row['atom']['predicate']].get('role') == 'outcome':
                excluded.append({'id': identity, 'reason': 'outcome-fact'}); continue
            _ensure(row.get('role', 'premise') == 'premise', 'unsupported fact role')
            value = row.get('value', True)
            _ensure(value is None or type(value) is bool or type(value) is str and value in ('true', 'false', 'unknown'), 'unsupported fact value')
            if not evidence or not (value is True or value == 'true') or row.get('modality', 'asserted') != 'asserted' or row.get('uncertainty', 'certain') != 'certain':
                excluded.append({'id': identity, 'reason': 'not-positive-certain-evidence', 'value': value}); continue
            _ensure(row.get('kind', 'observation') in ('observation', 'concept'), 'unsupported fact kind')
            accepted = copy.deepcopy(row); accepted['evidence_ids'] = sorted(set(evidence)); admitted.append(accepted)
        except (SearchError, TypeError, KeyError) as error:
            errors.append({'fact_id': identity, 'reason': str(error)})
    if cases is None:
        cases = sorted(observed_cases)
    traces = [_case_search(c, sorted([r for r in admitted if r['case_id'] == c], key=_json), generated['candidates'], bounds) for c in sorted(cases)]
    # This is the first and only access to target atoms. They cannot steer inference.
    checks = []
    targets = document.get('targets', [])
    _ensure(isinstance(targets, list), 'targets must be a list')
    for index, target in sorted(enumerate(targets), key=lambda pair: _json(pair[1])):
        try:
            _ensure(isinstance(target, dict) and isinstance(target.get('id'), str) and target['id'], 'target id required')
            _atom(target.get('atom'), schema)
            _ensure(schema[target['atom']['predicate']].get('role') == 'outcome', 'target predicate must have outcome role')
            _ensure(target.get('case_id') in cases, 'target outside declared cases')
            trace = next(t for t in traces if t['case_id'] == target['case_id'])
            matched = [f['id'] for f in trace['facts'] if f['atom'] == target['atom']]
            scope = schema[target['atom']['predicate']].get('scope_arguments', [])
            rivals = [f['id'] for f in trace['facts'] if f['atom']['predicate'] == target['atom']['predicate']
                      and f['atom'] != target['atom']
                      and all(f['atom']['arguments'][i] == target['atom']['arguments'][i] for i in scope)]
            checks.append({'target_id': target['id'], 'case_id': target['case_id'], 'matched_fact_ids': matched,
                           'rival_fact_ids': rivals, 'value': 'reconstructed' if matched else 'unknown'})
        except (SearchError, TypeError, KeyError) as error:
            errors.append({'target_index': index, 'reason': str(error)})
    truncated = input_stop or generated['search']['stop_reason'] or any(t['search']['stop_reasons'] for t in traces)
    return {'generator': VERSION, 'status': 'partial' if errors or truncated else 'complete',
            'input_digest': _id('', document), 'bounds': bounds, 'candidates': generated['candidates'],
            'cases': traces, 'target_checks': checks, 'excluded_facts': sorted(excluded, key=_json),
            'errors': sorted(errors, key=_json), 'search': dict(generated['search'], input_truncated=input_stop)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('input'); parser.add_argument('--output', default='-')
    args = parser.parse_args(argv)
    try:
        if args.input == '-':
            document = json.load(sys.stdin)
        else:
            with open(args.input, encoding='utf-8') as source:
                document = json.load(source)
        result = search(document)
        serialized = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n'
        if args.output == '-':
            sys.stdout.write(serialized)
        else:
            with open(args.output, 'w', encoding='utf-8') as output:
                output.write(serialized)
    except (SearchError, OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, 'search: ' + str(error) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
