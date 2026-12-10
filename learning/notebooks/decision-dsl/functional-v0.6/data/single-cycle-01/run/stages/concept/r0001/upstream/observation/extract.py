import json, hashlib, re
from pathlib import Path
base=Path('/home/norman/work/paper-copilot/decision-dsl/learning/notebooks/decision-dsl/functional-v0.6/data/single-cycle-01/run/stages/observation/r0001')
request=json.loads((base/'request.json').read_text())
source_item=request['inputs']['source'][0]
source=json.loads(Path(source_item['path']).read_text())
vocabulary=json.loads(Path(request['inputs']['vocabulary'][0]['path']).read_text())
for group in request['inputs'].values():
 for item in group:
  assert hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()==item['sha256']
case='3771'
people={s:f'{case}:{s}' for s in ['persuader','persuadee']}
turns={}
offset=0
for line in source['conversation'].splitlines(True):
 m=re.match(r'(\d+) (persuader|persuadee): (.*)',line.rstrip('\n'))
 n,s,w=m.groups(); n=int(n)
 turns[n]={'speaker':people[s],'words':w,'char_start':offset+m.start(3),'char_end':offset+m.end(3)}
 offset+=len(line)
evidence=[]; observations=[]; grounded=[]; claims=[]; targets=[]
counts={}
def ev(n,quote=None):
 t=turns[n]; quote=t['words'] if quote is None else quote
 assert quote in t['words']
 key=(n,quote)
 for e in evidence:
  if (e['turn'],e['words'])==key:return e['id']
 i=sum(e['turn']==n for e in evidence)+1
 eid=f'{case}:E{n:02d}-{i:02d}'
 a=t['char_start']+t['words'].index(quote)
 evidence.append({'id':eid,'case_id':case,'words':quote,'turn':n,'speaker':t['speaker'],'source_version':source_item['sha256'],'source_row_sha256':source['source_row_sha256'],'source_path':source_item['path'],'locator':f'$.conversation turn {n}, characters [{a},{a+len(quote)})','char_start':a,'char_end':a+len(quote),'utterance_time':n,'event_time':None,'attribution':'source transcript reports this utterance; no independent corroboration'})
 return eid
def obs(n,pred,args,eid,kind,extra=None):
 counts[n]=counts.get(n,0)+1
 o={'id':f'{case}:O{n:02d}-{counts[n]:02d}','case_id':case,'atom':{'predicate':pred,'arguments':[{'type':typ,'value':val} for typ,val in args]},'evidence_ids':[eid],'kind':kind,'value':True,'modality':'asserted','uncertainty':'certain','utterance_time':n,'event_time':n,'speaker':turns[n]['speaker'],'source_version':source_item['sha256'],'certainty_scope':'certainty concerns the transcript-supported utterance, not external truth of any reported proposition'}
 if extra:o.update(extra)
 observations.append(o)
 return o['id']
def plain(n,kind,proposition,quote=None,extra=None):
 g={'id':f'{case}:G{n:02d}-{sum(x["turn"]==n for x in grounded)+1:02d}','case_id':case,'turn':n,'kind':kind,'proposition':proposition,'evidence_ids':[ev(n,quote)],'speaker':turns[n]['speaker'],'utterance_time':n,'event_time':None,'modality':'attributed utterance','uncertainty':'external truth unverified','executable':False}
 if extra:g.update(extra)
 grounded.append(g);return g['id']
def report(n,quote,kind,proposition,extra=None):
 cid=f'{case}:C{n:02d}-{sum(c["utterance_time"]==n for c in claims)+1:02d}'
 eid=ev(n,quote)
 c={'id':cid,'case_id':case,'kind':kind,'proposition':proposition,'speaker':turns[n]['speaker'],'utterance_time':n,'event_time':None,'evidence_ids':[eid],'source_words':quote,'modality':'attributed assertion','external_truth':'unknown','source_version':source_item['sha256']}
 if extra:c.update(extra)
 claims.append(c)
 return obs(n,'asserted_report',[('Person',turns[n]['speaker']),('Claim',cid)],eid,kind,{'claim_id':cid,'event_time':None,'reported_event_time':c.get('reported_event_time')})
topics=[]
def topic(key,meaning):
 tid=f'{case}:topic:{key}';topics.append({'id':tid,'type':'Topic','meaning':meaning});return tid
def ask(n,quote,key,meaning):
 tid=topic(key,meaning);eid=ev(n,quote)
 oid=obs(n,'asks_about',[('Person',turns[n]['speaker']),('Topic',tid)],eid,'action',{'question_words':quote,'question_status':'asked; answer adequacy separately unknown'})
 return tid,oid
def response(n,quote,asker,tid,qid,adequacy):
 return obs(n,'responds_to',[('Person',turns[n]['speaker']),('Person',people[asker]),('Topic',tid)],ev(n,quote),'action',{'question_observation_id':qid,'response_quality':adequacy,'link_basis':'direct adjacent reply addressing the recorded question; does not assert satisfaction'})
# Original whole-turn evidence ensures complete character-level source coverage.
for n in turns:ev(n)
plain(1,'action','Persuader greets persuadee.')
plain(2,'action','Persuadee greets persuader.','hello')
t2,q2=ask(2,'how are you','persuader-wellbeing','Persuader current wellbeing')
report(3,"I'm great.",'state','Persuader reports feeling great.')
response(3,"I'm great.",'persuadee',t2,q2,'reports own wellbeing')
t3,q3=ask(3,'What about you?','persuadee-wellbeing','Persuadee current wellbeing')
report(4,'Doing well other than poison ivy on my arms.','state','Persuadee reports doing well except poison ivy on their arms.',{'body_location':'arms','health_assertion':'attributed self-report; no diagnosis independently verified'})
response(4,'Doing well other than poison ivy on my arms.','persuader',t3,q3,'reports wellbeing with qualification')
plain(4,'action','Persuadee thanks persuader.','Thank you.')
plain(5,'action','Persuader reacts to report of poison ivy.','Oh my.')
t5,q5=ask(5,'How did that happen?','ivy-cause','How persuadee came to have poison ivy on their arms')
report(6,'Weed wacking some tall grass and not realizing I was getting it all over my arms','event','Persuadee attributes the exposure to weed wacking tall grass without realizing it was getting over their arms.',{'reported_event_time':None,'temporal_scope':'occurred before the utterance; exact date/time absent','causal_status':'speaker-attributed explanation only'})
response(6,turns[6]['words'],'persuader',t5,q5,'supplies attributed prior-event explanation')
plain(7,'action','Persuader reacts to the explanation.','Wow.')
report(7,"I don't do yard work, so I have no idea.",'habit','Persuader says they do not do yard work and links this to having no idea about the exposure.',{'negation_scope':'doing yard work','causal_status':'speaker-reported reason, not established causal fact'})
report(8,"I usually don't either, but lesson learned!",'habit','Persuadee says they usually do not do yard work and describes a lesson learned.',{'frequency':'usually','negation_scope':'doing yard work','reported_event_time':None,'temporal_scope':'utterance follows turn 7; lesson content unspecified'})
t9,q9=ask(9,'So where are you from?','persuadee-origin','Where persuadee is from')
report(10,'The great midwest!','statement','Persuadee says they are from the midwest.',{'geographic_scope':'source term midwest; specific location absent'})
response(10,'The great midwest!','persuader',t9,q9,'gives self-reported broad region')
t10,q10=ask(10,'You?','persuader-origin','Where persuader is from; reciprocal origin question')
report(11,'The South. North Carolina, specifically.','statement','Persuader says they are from the South, specifically North Carolina.')
response(11,'The South. North Carolina, specifically.','persuadee',t10,q10,'gives self-reported region and specific place')
t11,q11=ask(11,'What is the Midwest like?','midwest-character','What the Midwest is like')
report(12,"Its nice. Cold about half the year. Can't complain though.",'belief','Persuadee describes the Midwest as nice, cold about half the year, and says they cannot complain.',{'quantity':{'source_words':'about half the year','value':0.5,'unit':'year fraction','approximation':True},'scope':'attributed regional description, not verified climate fact'})
response(12,"Its nice. Cold about half the year. Can't complain though.",'persuader',t11,q11,'gives attributed regional assessment with approximation')
t12,q12=ask(12,'What about the south?','south-character','What the South is like')
report(13,"It's really hot here, pretty much all the time.",'belief','Persuader describes their location as really hot pretty much all the time.',{'frequency':'pretty much all the time','external_truth':'unknown'})
report(13,"I like the mix of urban and rural that we have going on so that's good.",'preference','Persuader likes the local mix of urban and rural.')
response(13,turns[13]['words'],'persuadee',t12,q12,'gives attributed local climate and preference assessment')
plain(14,'statement','Persuadee positively acknowledges the preceding description.','Thats awesome!')
report(14,'I enjoy the heat, but too much and I get a little woozy.','preference','Persuadee enjoys heat but reports getting a little woozy when there is too much.',{'conditional_scope':'too much heat','symptom_degree':'a little','threshold':'unspecified','scope':'self-report, not medical inference'})
report(15,'Right. I know that feeling.','state','Persuader acknowledges familiarity with the described feeling; does not state a current symptom.')
t15,q15=ask(15,'Have you heard of a charity called Save the Children?','charity-familiarity','Whether persuadee has heard of Save the Children')
report(16,'I sure have!','belief','Persuadee reports having heard of Save the Children.',{'reference_evidence_ids':[ev(15,'Have you heard of a charity called Save the Children?')]})
response(16,'I sure have!','persuader',t15,q15,'asserts familiarity only; does not establish prior donation or knowledge of operations')
t17,q17=ask(17,turns[17]['words'],'donation-invitation','Whether persuadee would like to donate some of their payment to Save the Children')
plain(17,'statement','Persuader invites donation of some payment between $0 and $2 to Save the Children.',extra={'offer_scope':{'amount':{'minimum':0,'maximum':2,'source_words':'between $0 and $2','unit':'$','national_currency':None},'funding_source':'some of your payment','recipient':'3771:charity:save-the-children','conditionality':'question inviting willingness; no donation occurrence'}})
unspecified='3771:donation:some-payment-unspecified'
obs(18,'states_willingness',[('Person',people['persuadee']),('Donation',unspecified)],ev(18,'I sure would!'),'preference',{'scope':'willingness to invited donation; amount unspecified and no commitment or occurrence established','invitation_observation_id':q17})
response(18,'I sure would!','persuader',t17,q17,'affirmative willingness; leaves amount unspecified')
t18,q18=ask(18,'Do you know what part of the charity my donation would go to?','donation-allocation','Which part of Save the Children would receive persuadee donation')
obs(19,'expresses_uncertainty',[('Person',people['persuader']),('Topic',t18)],ev(19,"I'm not sure"),'state',{'uncertain_content':'specific part of the charity receiving donation','question_observation_id':q18,'uncertainty':'certain','embedded_uncertainty':'allocation unknown to speaker'})
response(19,turns[19]['words'],'persuadee',t18,q18,'addresses question with explicit uncertainty; no charity part supplied')
plan='3771:donation:all-collected-donations'
report(19,'the research team will collect all donations and send it to Save the Children.','statement','Persuader reports that the research team will collect all donations and send it to Save the Children.',{'proposition_modality':'reported future plan','narrated_actor':'3771:research-team','reported_event_time':None,'temporal_scope':'future relative to turn 19; no exact date or actual transfer supplied','recipient':'3771:charity:save-the-children','quantification':'all donations','allocation_part':None})
obs(19,'reports_plan',[('Person',people['persuader']),('Donation',plan)],ev(19,'the research team will collect all donations and send it to Save the Children.'),'statement',{'event_time':None,'plan_actor':'3771:research-team','proposition_modality':'reported future plan','plan_is_occurrence':False,'qualification':'reported plan, not a guarantee or observed collection/transfer'})
report(20,'That sounds great!','statement','Persuadee positively evaluates the preceding reported arrangement.',{'reference_evidence_ids':[ev(19)],'causal_status':'no explicit assertion that this caused the later commitment; no satisfaction inferred'})
eid=ev(20,'I will donate a dollar!')
targets.append({'id':'3771:T20-01','case_id':case,'atom':{'predicate':'commits_donation','arguments':[{'type':'Person','value':people['persuadee']},{'type':'Donation','value':'3771:donation:one-dollar'}]},'evidence_ids':[eid],'kind':'statement','value':True,'speaker':people['persuadee'],'modality':'stated future commitment','uncertainty':'certain utterance; realization unknown','utterance_time':20,'event_time':None,'source_version':source_item['sha256'],'source_words':'I will donate a dollar!','content':'Persuadee commits in speech to donate one dollar.','reported_event_time':None,'available_at_turn':20,'comparison_only':True,'premise_allowed':False,'reason_links':[]})
plain(21,'statement','Persuader positively reacts and praises persuadee.','Great. Wow. You\'re awesome!')
report(22,"Well, I couldn't be awesome without my awesome partner!",'statement','Persuadee reciprocates praise, referring to their awesome partner.',{'modality':'attributed compliment with counterfactual phrasing','partner_referent':'context supports conversational partner; specific external relationship not established','causal_status':'conversational praise, not independently established causal explanation'})
plain(23,'action','Persuader thanks persuadee, offers a night/evening farewell, and positively assesses the conversation.')
entities=[{'id':v,'type':'Person','role':k,'identity':'anonymous transcript role; personal identity and gender unknown'} for k,v in people.items()]
entities += topics+[
 {'id':'3771:charity:save-the-children','type':'Organization','source_name':'Save the Children','external_identity_verified':False},
 {'id':'3771:research-team','type':'Group','source_name':'the research team','identity_details':'unknown'},
 {'id':unspecified,'type':'Donation','meaning':'some payment invited in turn 17 and willingness expressed at turn 18; amount unspecified','source_qualification':{'minimum':0,'maximum':2,'unit':'$','national_currency':None,'source_words':'between $0 and $2'},'recipient':'3771:charity:save-the-children','occurrence':'unknown'},
 {'id':plan,'type':'Donation','meaning':'all donations in persuader reported future collective collection/transfer plan','amount':None,'unit':None,'national_currency':None,'source_words':'all donations','planned_actor':'3771:research-team','recipient':'3771:charity:save-the-children','occurrence':'unknown'},
 {'id':'3771:donation:one-dollar','type':'Donation','meaning':'the one-dollar future donation stated by persuadee at turn 20','amount':1,'unit':'dollar','national_currency':None,'source_words':'a dollar','recipient':'3771:charity:save-the-children','recipient_link_basis':'ongoing donation invitation conversation, turns 17–20','occurrence':'unknown'}]
gaps=[
 {'id':'3771:U-allocation','status':'unknown','meaning':'Specific charity part receiving donation; question at turn 18 has an uncertain response at turn 19 rather than a specified allocation.','evidence_ids':[ev(18),ev(19)]},
 {'id':'3771:U-occurrence','status':'unknown','meaning':'Whether persuadee donated or any money was collected/transferred; only willingness, a reported future plan, and future commitment appear.','evidence_ids':[ev(18),ev(19),ev(20)]},
 {'id':'3771:U-currency','status':'unknown','meaning':'National currency denoted by $ and dollar is unstated. Geography does not supply this missing denomination.','evidence_ids':[ev(17),eid]},
 {'id':'3771:U-timing','status':'unknown','meaning':'Wall-clock utterance times, prior yard-work event date, and future collection/transfer/donation times are absent; turn indices preserve utterance order.','evidence_ids':[ev(6),ev(19),eid]},
 {'id':'3771:U-reason','status':'unknown','meaning':'No explicit stated causal reason for choosing the one-dollar amount; adjacent positive appraisal is preserved at turn 20 without a causal reason link.','evidence_ids':[ev(20)]},
 {'id':'3771:U-understanding','status':'unknown','meaning':'Whether persuadee regards the allocation question as satisfactorily answered, or knows exact allocation, is not asserted.','evidence_ids':[ev(18),ev(19),ev(20)]},
 {'id':'3771:U-context','status':'unknown','meaning':'Payment total, donation execution mechanism, personal identities, past donations, durable charitable preference, and independent truth of all reports are unavailable.','evidence_ids':[ev(17),ev(20)]}]
proposals=[
 {'id':'3771:V1','status':'provisional','name':'invites_donation_with_source_amount_range','arity':3,'kind':'action','argument_types':['Person','Person','Donation'],'meaning':'Speaker invites addressee to donate within the exact source-qualified range carried by the Donation label. Invitation alone establishes neither willingness nor commitment.','supporting_evidence':[ev(17)],'overlap':'asks_about preserves interrogative act; states_willingness concerns addressee response, not invitation. Current source proposition retained as nonexecutable grounded observation.'},
 {'id':'3771:V2','status':'provisional','name':'positively_evaluates_report','arity':2,'kind':'statement','argument_types':['Person','Claim'],'meaning':'Speaker expresses a positive evaluation of an identified preceding report, without establishing belief in its truth, answer satisfaction, or a causal reason for a commitment.','supporting_evidence':[ev(20,'That sounds great!'),ev(19)],'overlap':'asserted_report retains appraisal content with explicit reference evidence; no silently admitted new predicate is necessary for current preservation.'}]
coverage=[]
for n in turns:
 ids=[o['id'] for o in observations if o['utterance_time']==n]+[g['id'] for g in grounded if g['turn']==n]+[t['id'] for t in targets if t['utterance_time']==n]
 assert ids,n
 coverage.append({'turn':n,'whole_passage_evidence_id':ev(n),'disposition':'retained','record_ids':ids,'scope':'donation decision context' if n>=15 and n<=20 else 'complete dialogue conversational context; no inferred donation premise from casual content'})
store={'format':'typed-semantic-store-1','cases':[case],'schema':vocabulary['schema'],'observations':observations,'grounded_observations':grounded,'evidence_records':evidence,'claim_records':claims,'targets':targets,'entities':entities,'coverage':coverage,'gaps':gaps,'vocabulary_proposals':proposals,'chronology':{'utterance_time_unit':'source turn index','event_time_policy':'current conversation actions use turn index; external past or future event times are null, with reported temporal scope separately stated','source_turns':23},'evidence_type_audit':{'task':'turn 17 invitation, turns 18–20 decision dialogue','behaviour':'questions, direct replies, willingness, commitment target','verbal':'preserved claims and speech acts','order':'all 23 numbered turns; no causal upgrade from sequence','context':'turns 1–14 and 21–23 retained','intervention':'source-supported invitation and adjacent uncertain response','cross-case':'unknown: no other decisions by the same person supplied','exception':'unknown: no independently supported general regularity and exception supplied'},'attribution_policy':'Certain asserted executable values establish transcript-backed reports or speech acts only. All embedded propositions remain attributed and externally unverified.','targets_policy':'commits_donation is only a comparison target. No target content appears as an asserted_report, reports_plan, or other observation premise. question_has_response is not extracted as a premise or invented target.'}
result={'stage':'observation','status':'complete','summary':'All 23 source turns covered; willingness, allocation question and uncertain response, reported future collective plan, and later one-dollar commitment preserved separately. Commitment is target-only; donation occurrence and national currency remain unknown.','payload':{'semantic_store':'semantic-store.json','input_snapshots':request['inputs'],'contract_snapshots':request['contracts'],'schema_source':request['inputs']['vocabulary'][0],'schema_summary_provenance':'Coordinator supplied required field summary of frozen typed-conjunctions-1 / typed-positive-rules-1 schemas; no downstream results inspected.','cases':[case],'observation_records':{'path':'semantic-store.json','field':'observations'},'original_evidence':{'path':'semantic-store.json','field':'evidence_records'},'choice_targets':{'path':'semantic-store.json','field':'targets'},'claim_records':{'path':'semantic-store.json','field':'claim_records'},'coverage':{'path':'semantic-store.json','field':'coverage','covered_turns':23,'total_turns':23,'omitted_passages':[]},'gaps':gaps,'vocabulary_proposals':proposals,'revision_log':[{'revision':1,'operation':'initial source-grounded extraction','added_ids':[x['id'] for x in observations+grounded+targets],'replaced_ids':[],'withdrawn_ids':[],'feedback_ids':[]}],'feedback_dispositions':[],'limits':'Previously used proposal dialogue only. Exact donation realization, allocation and national currency unavailable. No traits, causal commitment reason, concepts or rules inferred.','validation':{'all_source_turns_covered':True,'exact_words_checked':True,'typed_arguments_match_pinned_schema':True,'target_predicates_excluded_from_observations':True}},'feedback':[]}
feedback={'id':'3771:F-OBS-UNKNOWN-01','from_stage':'observation','to_stage':'manager','kind':'source-absent-evidence','basis':'proposal','affected_ids':['3771:U-allocation','3771:U-occurrence','3771:U-currency','3771:U-timing','3771:U-reason','3771:U-understanding','3771:U-context'],'problem':'The frozen dialogue does not supply allocation part, completed donation/transfer, national currency, wall-clock/event dates, explicit cause of the one-dollar amount, answer satisfaction, or independent corroboration of attributed reports. These are preserved as unknown rather than negative or certain external facts.','evidence':[ev(18),ev(19),ev(20)],'requested_change':'Record these as unresolved source boundaries for this cycle. Retain turn-based timing and source-qualified denominations. Do not fabricate missing facts or rerun unchanged extraction; any later evidence enrichment requires a separately authorized new source snapshot/cycle.','disposition':'unresolved evidence boundary; no observation repair requested'}
result['feedback']=[feedback]
result['payload']['feedback_dispositions']=[{'id':feedback['id'],'status':'unresolved','owner':'manager','reason':'Missing facts are absent from the permitted source; extraction is complete.'}]
# Validate the output against evidence, immutable vocabulary types and target separation.
byev={e['id']:e for e in evidence}; schema=vocabulary['schema']['predicates']
assert len(byev)==len(evidence)
assert len({o['id'] for o in observations})==len(observations)
for e in evidence:
 assert source['conversation'][e['char_start']:e['char_end']]==e['words']
for o in observations:
 pred=o['atom']['predicate']
 assert schema[pred].get('role')!='outcome'
 assert [a['type'] for a in o['atom']['arguments']]==schema[pred]['arguments']
 assert all(i in byev for i in o['evidence_ids'])
for t in targets:
 assert schema[t['atom']['predicate']].get('role')=='outcome'
 assert [a['type'] for a in t['atom']['arguments']]==schema[t['atom']['predicate']]['arguments']
for filename,data in [('semantic-store.json',store),('result.json',result)]:
 (base/'output'/filename).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'result':str(base/'output/result.json'),'observations':len(observations),'grounded_observations':len(grounded),'evidence_records':len(evidence),'claim_records':len(claims),'targets':len(targets),'covered_turns':len(coverage)}))
