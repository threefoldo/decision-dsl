#!/usr/bin/env python3
"""Independent proof audit; reads only assigned snapshots, writes only its output."""
import collections
import hashlib
import importlib.util
import json
import pathlib
import sys
sys.dont_write_bytecode = True
BASE = pathlib.Path(__file__).resolve().parent.parent
REQUEST = BASE / 'request.json'
R = json.loads(REQUEST.read_text())
OUT = pathlib.Path(R['output'])
def read(p): return json.loads(pathlib.Path(p).read_text())
def key(atom): return json.dumps(atom, sort_keys=True)
errors = []
def check(condition, message):
    if not condition: errors.append(message)
pins = [f for group in R['inputs'].values() for f in group] + R['contracts']
pins += [{'path': str(pathlib.Path(u['output'])/n), 'sha256': h} for u in R['upstream'].values() for n,h in u['hashes'].items()]
for p in pins:
    check(hashlib.sha256(pathlib.Path(p['path']).read_bytes()).hexdigest()==p['sha256'], 'hash '+p['path'])
source = read(R['inputs']['source'][0]['path'])
obs = read(pathlib.Path(R['upstream']['observation']['output'])/'semantic-store.json')
synth = read(pathlib.Path(R['upstream']['concept']['output'])/'synthesis.json')
synth_input = read(pathlib.Path(R['upstream']['concept']['output'])/'synthesis-input.json')
check('targets' not in synth_input, 'synthesis target removal')
search_in = read(pathlib.Path(R['upstream']['rule']['output'])/'search-input.json')
search = read(pathlib.Path(R['upstream']['rule']['output'])/'search.json')
o_by_id = {o['id']:o for o in obs['observations']}
e_by_id = {e['id']:e for e in obs['evidence_records']}
for e in obs['evidence_records']:
    check(source['conversation'][e['char_start']:e['char_end']]==e['words'], 'span '+e['id'])
for o in obs['observations']:
    check(all(e in e_by_id for e in o['evidence_ids']), 'observation evidence '+o['id'])
input_by_id = {f['id']:f for f in search_in['facts']}
for o in obs['observations']:
    normalized = dict(o)
    normalized['semantic_kind'] = normalized.pop('kind')
    normalized['kind'] = 'observation'
    check(input_by_id.get(o['id'])==normalized, 'normalization '+o['id'])
concept_audits=[]
for concept in synth['candidates']+synth['aliases']:
    true_count=unknown_count=0
    for index, ev in enumerate(concept['evaluations']):
        expected_atoms=[{'predicate':a['predicate'], 'arguments':[ev['bindings'][v] for v in a['arguments']]} for a in concept['body']['atoms']]
        supports=[]
        for a in expected_atoms:
            supports.append([o for o in obs['observations'] if o['atom']==a and o['value'] is True])
        is_true=all(supports)
        check(ev['value']==('true' if is_true else 'unknown'), 'concept value '+concept['id']+':'+str(index))
        if is_true:
            true_count+=1
            expected_o={o['id'] for group in supports for o in group}
            expected_e={e for group in supports for o in group for e in o['evidence_ids']}
            check(set(ev['observation_ids'])==expected_o, 'concept observation link '+concept['id']+':'+str(index))
            check(set(ev['evidence_ids'])==expected_e, 'concept evidence '+concept['id']+':'+str(index))
            check({q['observation_id'] for q in ev['qualifications']}==expected_o, 'qualification coverage '+concept['id']+':'+str(index))
            for q in ev['qualifications']:
                o=o_by_id[q['observation_id']]
                check(all(q.get(k)==o.get(k) for k in ['modality','uncertainty','event_time','utterance_time']), 'qualification '+concept['id']+':'+str(index))
        else: unknown_count+=1
        if concept in synth['candidates']:
            fact=input_by_id.get(concept['id']+':'+str(index))
            check((fact is not None)==is_true, 'positive-only concept input '+concept['id']+':'+str(index))
    concept_audits.append({'id':concept['id'],'alias':concept in synth['aliases'],'true_evaluations':true_count,'unknown_evaluations':unknown_count,'expanded_size':concept['expanded_size'],'temporal_constraints':concept['body']['temporal']})
def instantiate(atom, bindings):
    return {'predicate':atom['predicate'],'arguments':[bindings[v] for v in atom['arguments']]}
def rule_instances(facts, rule):
    states=[({},[])]
    for premise in rule['premises']:
        new=[]
        for bindings, used in states:
            for fact in facts:
                atom=fact['atom']
                if atom['predicate']!=premise['predicate']:continue
                b=dict(bindings)
                for v,value in zip(premise['arguments'],atom['arguments']):
                    if v in b and b[v]!=value:break
                    b[v]=value
                else:new.append((b,used+[fact]))
        states=new
    return [(instantiate(rule['head'],b),b,used) for b,used in states]
case=search['cases'][0]
f_by_id={f['id']:f for f in case['facts']}
p_by_id={p['id']:p for p in case['proofs']}
rule=search['candidates'][0]['definition']
instances=rule_instances(search_in['facts'],rule)
expected_input={key(f['atom']) for f in search_in['facts']}
expected_derived={key(atom) for atom,_,_ in instances}
check({key(f['atom']) for f in case['facts']}==expected_input|expected_derived, 'exact independent closure')
rule_proofs=[]
for p in case['proofs']:
    conclusion=f_by_id[p['conclusion_id']]
    check(p['id'] in conclusion['proof_ids'], 'proof backlink '+p['id'])
    check(all(e in e_by_id for e in p['evidence_ids']), 'proof evidence exists '+p['id'])
    if p['kind'] in ['observation','concept']:
        origin=input_by_id[p['source_id']]
        check(origin['kind']==p['kind'], 'proof origin '+p['id'])
        check(origin['atom']==conclusion['atom'], 'proof atom '+p['id'])
        check(set(origin['evidence_ids'])==set(p['evidence_ids']), 'proof origin evidence '+p['id'])
    else:
        check(p['kind']=='rule' and p['rule_id']==search['candidates'][0]['id'], 'rule identity '+p['id'])
        deps=[f_by_id[f] for f in p['dependencies']]
        check(len(deps)==len(rule['premises']), 'rule premise count '+p['id'])
        check({key(instantiate(a,p['bindings'])) for a in rule['premises']}=={key(d['atom']) for d in deps}, 'rule dependencies '+p['id'])
        check(instantiate(rule['head'],p['bindings'])==conclusion['atom'], 'rule head '+p['id'])
        check(set(p['evidence_ids'])=={e for d in deps for e in d['evidence_ids']}, 'rule evidence union '+p['id'])
        source_records=[input_by_id[next(p_by_id[pid]['source_id'] for pid in d['proof_ids'] if p_by_id[pid]['kind']=='observation')] for d in deps]
        source_records.sort(key=lambda o: 0 if o['atom']['predicate']=='asks_about' else 1)
        check(source_records[1]['question_observation_id']==source_records[0]['id'], 'explicit question link '+p['id'])
        check(source_records[1]['utterance_time']>source_records[0]['utterance_time'], 'chronology '+p['id'])
        rule_proofs.append({'proof_id':p['id'],'conclusion':conclusion['atom'],'observations':[o['id'] for o in source_records],'evidence_ids':p['evidence_ids'],'source_words':[e_by_id[e]['words'] for e in p['evidence_ids']]})
    check(set(conclusion['evidence_ids'])==set(p['evidence_ids']), 'fact/proof evidence '+p['id'])
    check(conclusion['depth']==p['depth'], 'proof depth '+p['id'])
def response_count(facts): return len(rule_instances(facts,rule))
original_obs=[f for f in search_in['facts'] if f['kind']=='observation']
counterexamples=[]
for remove in ['3771:O18-03','3771:O19-02']:
    altered=[f for f in original_obs if f['id']!=remove]
    count=response_count(altered)
    check(count==9, 'remove-linked-premise '+remove)
    counterexamples.append({'intervention':'remove '+remove,'kind':'synthetic source-derived boundary audit','response_conclusions':count,'donation_conclusions':0})
for arg in [1,2]:
    altered=json.loads(json.dumps(original_obs))
    f=next(f for f in altered if f['id']=='3771:O19-02')
    f['atom']['arguments'][arg]['value']='audit:wrong-asker' if arg==1 else 'audit:wrong-topic'
    count=response_count(altered)
    check(count==9,'wrong linked argument '+str(arg))
    counterexamples.append({'intervention':'change allocation response '+('asker' if arg==1 else 'topic'),'kind':'synthetic source-derived boundary audit','response_conclusions':count,'donation_conclusions':0})
check(not any(f['atom']['predicate']=='commits_donation' for f in search_in['facts']), 'target not premise')
check(not any('3771:E20-03' in f['evidence_ids'] for f in search_in['facts']), 'commitment evidence not premise')
check(not any(f['atom']['predicate']=='commits_donation' for f in case['facts']), 'no reconstructed commitment')
used={o for p in rule_proofs for o in p['observations']}
report={'method':'Independent source-span, metadata, concept-body, proof-DAG and exact positive-join closure audit; not a re-execution of the constructor helper.',
 'pinned_files_checked':len(pins),'source_spans_checked':len(e_by_id),'observations_normalized':len(o_by_id),
 'concepts':concept_audits,'input_fact_kinds':dict(collections.Counter(f['kind'] for f in search_in['facts'])),
 'facts':len(case['facts']),'proof_kinds':dict(collections.Counter(p['kind'] for p in case['proofs'])),
 'canonical_rule_instances':len(instances),'rule_proofs':rule_proofs,'unused_observation_ids':sorted(set(o_by_id)-used),
 'counterexample_audits':counterexamples,'target_checks':search['target_checks'],
 'synthesis_bounds':synth['bounds'],'synthesis_search':synth['search'],'rule_bounds':search['bounds'],'rule_search':case['search'],
 'errors':errors}
(OUT/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'audit_errors':errors,'rule_instances':len(instances),'concept_evaluations':sum(len(c['evaluations']) for c in synth['candidates']),'proofs':len(case['proofs'])}))
if (OUT/'result.json').exists():
    def load_module(name, filename):
        spec=importlib.util.spec_from_file_location(name,BASE/'contracts'/filename)
        module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
    stages=load_module('stages','002-stages.py')
    controller=load_module('pinned_cycle','004-cycle.py')
    result=read(OUT/'result.json')
    stages.result_check(result,'evaluation')
    passed=controller.gate_check(result,R)
    controller.feedback_scope_check(result,R)
    validation={'envelope_valid':True,'gate_structure_and_evidence_valid':True,'feedback_scope_valid':True,'semantic_gate_passed':passed,'controller_advanced':False}
    (OUT/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
    print(json.dumps(validation))
