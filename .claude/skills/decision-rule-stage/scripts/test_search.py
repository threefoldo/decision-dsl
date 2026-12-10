"""Behavioral tests for typed, bounded, target-independent reasoning search."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

spec = importlib.util.spec_from_file_location('rule_search', Path(__file__).with_name('search.py'))
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)


def atom(predicate, *arguments):
    return {'predicate': predicate, 'arguments': list(arguments)}


def val(kind, value):
    return {'type': kind, 'value': value}


def fact(identity, case, predicate, *args, **extras):
    return dict(id=identity, case_id=case, atom=atom(predicate, *args), evidence_ids=[identity + ':e'], **extras)


def rule(identity, params, premises, head, **extras):
    return dict(id=identity, parameters=[{'name': n, 'type': t} for n, t in params],
                premises=premises, head=head, meaning=identity + ': declared operational implication.', **extras)


def hiring():
    p, j = val('person', 'Ada'), val('job', 'lab')
    return {'schema': {'predicates': {'qualified': {'arguments': ['person', 'job']},
                                     'eligible': {'arguments': ['person', 'job']},
                                     'offer': {'arguments': ['person', 'job'], 'role': 'outcome'}}},
            'cases': ['hire'], 'facts': [fact('q', 'hire', 'qualified', p, j)],
            'templates': [rule('qualification', [('p', 'person'), ('j', 'job')],
                               [atom('qualified', 'p', 'j')], atom('eligible', 'p', 'j')),
                          rule('offer', [('p', 'person'), ('j', 'job')],
                               [atom('eligible', 'p', 'j')], atom('offer', 'p', 'j'))],
            'targets': [{'id': 'observed-offer', 'case_id': 'hire', 'atom': atom('offer', p, j)}]}


class SearchTests(unittest.TestCase):
    def test_hiring_composition_and_dag(self):
        result = engine.search(hiring())
        self.assertEqual(result['status'], 'complete')
        self.assertEqual(result['target_checks'][0]['value'], 'reconstructed')
        trace = result['cases'][0]
        offer = next(f for f in trace['facts'] if f['atom']['predicate'] == 'offer')
        self.assertEqual(offer['depth'], 2)
        self.assertEqual(offer['evidence_ids'], ['q:e'])
        proof = next(p for p in trace['proofs'] if p['id'] in offer['proof_ids'])
        self.assertEqual(len(proof['dependencies']), 1)
        self.assertIn(proof['dependencies'][0], [f['id'] for f in trace['facts']])

    def test_logistics_concept_values_join_explicit_occurrence(self):
        a, b = val('load', 'A'), val('load', 'B')
        o1, o2, truck = val('occurrence', 'Monday'), val('occurrence', 'Tuesday'), val('truck', 'T')
        doc = {'schema': {'predicates': {'fits': {'arguments': ['load', 'truck', 'occurrence']},
                                        'available': {'arguments': ['truck', 'occurrence']},
                                        'ship': {'arguments': ['load', 'truck', 'occurrence'], 'role': 'outcome'}}},
               'cases': ['logistics'], 'facts': [fact('fits-a', 'logistics', 'fits', a, truck, o1, kind='concept', value='true'),
                                               fact('fits-b', 'logistics', 'fits', b, truck, o2, kind='concept', value='true'),
                                               fact('available', 'logistics', 'available', truck, o1)],
               'templates': [rule('ship-fit-load', [('l', 'load'), ('t', 'truck'), ('o', 'occurrence')],
                                  [atom('fits', 'l', 't', 'o'), atom('available', 't', 'o')], atom('ship', 'l', 't', 'o'))]}
        result = engine.search(doc)
        ships = [f['atom'] for f in result['cases'][0]['facts'] if f['atom']['predicate'] == 'ship']
        self.assertEqual(ships, [atom('ship', a, truck, o1)])

    def test_rivals_and_duplicate_provenance(self):
        doc = hiring();p,j=val('person','Ada'),val('job','lab')
        doc['facts'] += [fact('q-again','hire','qualified',p,j), fact('q-other','hire','qualified',p,val('job','field'))]
        result = engine.search(doc)
        self.assertEqual(len(result['target_checks'][0]['rival_fact_ids']),1)
        offer = next(f for f in result['cases'][0]['facts'] if f['atom'] == atom('offer',p,j))
        self.assertEqual(offer['evidence_ids'],['q-again:e','q:e'])
        qualified=next(f for f in result['cases'][0]['facts'] if f['atom']==atom('qualified',p,j))
        self.assertEqual(len(qualified['proof_ids']),2)
        self.assertEqual(len(offer['proof_ids']),1)

    def test_targets_do_not_steer_and_outcome_facts_excluded(self):
        original=hiring();changed=copy.deepcopy(original)
        changed['targets'][0]['atom']['arguments'][1]=val('job','other')
        a,b=engine.search(original),engine.search(changed)
        self.assertEqual(a['cases'],b['cases']);self.assertEqual(a['candidates'],b['candidates'])
        changed['facts']=[fact('leak','hire','offer',val('person','Ada'),val('job','other'))]
        result=engine.search(changed)
        self.assertEqual(result['cases'][0]['facts'],[])
        self.assertEqual(result['target_checks'][0]['value'],'unknown')
        self.assertEqual(result['excluded_facts'][0]['reason'],'outcome-fact')

    def test_only_asserted_certain_evidence_is_positive(self):
        for change in ({'value':False},{'value':None},{'value':'unknown'}, {'modality':'tentative'}, {'uncertainty':'uncertain'}, {'evidence_ids':[]}):
            doc=hiring();doc['facts'][0].update(change)
            result=engine.search(doc)
            self.assertFalse(result['cases'][0]['facts'])
            self.assertEqual(result['target_checks'][0]['value'],'unknown')

    def test_unknown_only_case_is_retained_without_explicit_case_list(self):
        doc=hiring();del doc['cases'];doc['facts'][0]['value']='unknown'
        result=engine.search(doc)
        self.assertEqual(result['cases'][0]['case_id'],'hire')
        self.assertEqual(result['cases'][0]['facts'],[])
        self.assertEqual(result['target_checks'][0]['value'],'unknown')

    def test_invalid_templates_and_facts_preserved(self):
        doc=hiring()
        doc['templates'][0]['head']['arguments'][0]='unbound'
        doc['facts'][0]['atom']['arguments'][0]=val('job','Ada')
        result=engine.search(doc)
        self.assertEqual(result['status'],'partial')
        self.assertTrue(any('variable type mismatch' in e['reason'] for e in result['errors']))
        self.assertTrue(any('typed argument mismatch' in e['reason'] for e in result['errors']))
        doc=hiring();doc['templates'][0]['premises']=[atom('offer','p','j')]
        result=engine.search(doc)
        self.assertTrue(any('outcome predicate in premise' in e['reason'] for e in result['errors']))
        doc=hiring();doc['templates'][0]['parameters'].append({'name':'missing','type':'person'})
        doc['templates'][0]['head']['arguments'][0]='missing'
        self.assertTrue(any('unbound head' in e['reason'] for e in engine.search(doc)['errors']))

    def test_declared_slots_and_determinism(self):
        doc=hiring();doc['templates']=[rule('slot-rule',[('p','person'),('j','job')],
                                          [atom('$source','p','j')],atom('offer','p','j'),slots={'source':['eligible','qualified']})]
        first=engine.search(doc)
        self.assertEqual(len(first['candidates']),2)
        shuffled=copy.deepcopy(doc);shuffled['templates'][0]['slots']['source'].reverse()
        self.assertEqual(first['candidates'],engine.search(shuffled)['candidates'])
        self.assertEqual(first['cases'],engine.search(shuffled)['cases'])
        doc['templates'][0]['slots']['source']=['invented']
        self.assertTrue(engine.search(doc)['errors'])

    def test_all_bounds_report_unknown_unvisited(self):
        for key in ('max_candidates','max_steps','max_facts','max_proofs','max_depth'):
            doc=hiring();doc['bounds']={key:1}
            result=engine.search(doc)
            self.assertEqual(result['status'],'partial',key)
            self.assertTrue(result['search']['stop_reason'] or result['cases'][0]['search']['stop_reasons'],key)
        doc=hiring();doc['facts'].append(fact('extra','hire','qualified',val('person','Bob'),val('job','lab')))
        doc['bounds']={'max_input_facts':1};result=engine.search(doc)
        self.assertTrue(result['search']['input_truncated'])
        doc=hiring();doc['bounds']={'max_template_variants':1}
        self.assertEqual(engine.search(doc)['search']['stop_reason'],'max_template_variants')

    def test_ground_constants_and_absence_unknown(self):
        doc=hiring();doc['templates'][0]['parameters']=[{'name':'p','type':'person'}]
        doc['templates'][0]['premises']=[atom('qualified','p',val('job','lab'))]
        doc['templates'][0]['head']=atom('eligible','p',val('job','lab'))
        self.assertEqual(engine.search(doc)['target_checks'][0]['value'],'reconstructed')
        doc['facts']=[]
        result=engine.search(doc)
        self.assertTrue(result['cases'][0]['blocked'])
        self.assertTrue(all(b['absence']=='unknown' for b in result['cases'][0]['blocked']))

    def test_cycles_are_not_self_support(self):
        doc=hiring();doc['templates'].append(rule('back',[('p','person'),('j','job')],
                                                 [atom('eligible','p','j')],atom('qualified','p','j')))
        result=engine.search(doc)
        self.assertEqual(result['status'],'complete')
        self.assertTrue(any(p['reason']=='cyclic-proof' for p in result['cases'][0]['blocked']))
        doc['facts']=[];self.assertFalse(engine.search(doc)['cases'][0]['facts'])

    def test_repeat_and_input_order(self):
        doc=hiring();first=engine.search(doc)
        self.assertEqual(first,engine.search(doc))
        doc['templates'].reverse();doc['facts'].reverse()
        result=engine.search(doc)
        self.assertEqual(first['candidates'],result['candidates'])
        self.assertEqual(first['cases'],result['cases'])

    def test_commitment_scopes_and_rival_partition(self):
        person=val('person','Ada');old=val('commitment','old');new=val('commitment','new')
        schema={'considered':{'arguments':['person','option','commitment']},
                'choose':{'arguments':['person','option','commitment'],'role':'outcome','scope_arguments':[0,2]}}
        doc={'schema':{'predicates':schema},'cases':['scoped'],
             'facts':[fact('bus','scoped','considered',person,val('option','bus'),old),
                      fact('taxi','scoped','considered',person,val('option','taxi'),new),
                      fact('walk','scoped','considered',person,val('option','walk'),new)],
             'templates':[rule('scoped-choice',[('p','person'),('o','option'),('c','commitment')],
                               [atom('considered','p','o','c')],atom('choose','p','o','c'))],
             'targets':[{'id':'new-choice','case_id':'scoped','atom':atom('choose',person,val('option','taxi'),new)}]}
        result=engine.search(doc)
        self.assertEqual(len(result['target_checks'][0]['rival_fact_ids']),1)
        target=result['target_checks'][0]
        facts={f['id']:f for f in result['cases'][0]['facts']}
        self.assertEqual(facts[target['rival_fact_ids'][0]]['atom']['arguments'][1],val('option','walk'))
        self.assertEqual(len([f for f in facts.values() if f['atom']['predicate']=='choose']),3)

    def test_cli_and_global_errors(self):
        completed=subprocess.run([sys.executable,str(Path(__file__).with_name('search.py')),'-'],
                                 input=json.dumps(hiring()),text=True,capture_output=True)
        self.assertEqual(completed.returncode,0,completed.stderr)
        self.assertEqual(json.loads(completed.stdout)['target_checks'][0]['value'],'reconstructed')
        with self.assertRaises(engine.SearchError):engine.search({'schema':{'predicates':{}}})
        with self.assertRaises(engine.SearchError):engine.search(dict(hiring(),bounds={'max_steps':0}))


if __name__=='__main__':unittest.main()
