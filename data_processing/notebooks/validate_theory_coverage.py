"""Verify retained execution evidence and selected independent semantic/numerical controls.

This does not produce the authored source-fidelity or coverage verdicts.
"""
import hashlib
import json
import math
from pathlib import Path
import re
import sys
from types import SimpleNamespace
from urllib.parse import unquote, urlsplit

import nbformat

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'learning/notebooks/decision-dsl/theory-coverage'
MIME = 'application/vnd.decision-dsl.execution+json'


def verify_dialogue():
    from IPython.core.interactiveshell import InteractiveShell
    from IPython.utils.capture import capture_output
    from jupyter_client.kernelspec import KernelSpecManager
    adapter = Path(KernelSpecManager().get_kernel_spec('solveit').resource_dir)
    sys.path.insert(0,str(adapter))
    import solveit_kernel
    shell=InteractiveShell.instance(); dialogue=solveit_kernel.initialize(shell)
    calls=[]
    dialogue._BACKENDS={k:(lambda payload:calls.append(payload) or 'Mocked answer; no model request')
                        for k in dialogue._BACKENDS}
    with capture_output(): shell.run_line_magic('prompt','')
    assert not calls, 'Empty prompt must not dispatch a model request'
    cells=[{'cell_type':'markdown','source':'UNSAVED source'},
           {'cell_type':'code','source':'x = 2','outputs':[{'output_type':'stream','text':'CURRENT output 4'}]}]
    metadata={'cellId':'question','solveit_context':{'version':1,'cell_index':2,'cell_id':'question','cells':cells}}
    shell.kernel=SimpleNamespace(get_parent=lambda:{'metadata':metadata})
    count, context=dialogue.context()
    assert count==2 and 'UNSAVED source' in context and 'CURRENT output 4' in context
    with capture_output(): shell.run_line_magic('prompt','Explain x')
    assert len(calls)==1 and 'UNSAVED source' in calls[0] and 'CURRENT output 4' in calls[0]
    metadata.clear()
    try:
        with capture_output(): shell.run_line_magic('prompt','Refuse without context')
    except RuntimeError:
        pass
    else:
        raise AssertionError('Missing context was silently accepted')
    assert len(calls)==1
    return {'empty_prompt_no_call':True,'live_preceding_cells_and_outputs':True,
            'missing_context_refused':True,'dispatch_backend':'mocked; no live call',
            'configured_model':dialogue.CFG['backend'],
            'adapter_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in [adapter/'solveit_kernel.py',adapter/'solveit_dialogue.py']}}


def main():
    ledger=json.loads((BASE/'coverage.json').read_text())
    runs={r['id']:r for r in json.loads((BASE/'execution-results.json').read_text())}
    frozen=json.loads((BASE/'FROZEN-BASELINE.json').read_text())
    assert len(ledger)==len(runs)==47
    ids=[r['id'] for r in ledger];assert len(set(ids))==47
    families={f for r in ledger for f in r['families']}
    assert families=={f'{letter}{n:02d}' for letter,count in [('D',8),('T',8),('C',10)] for n in range(1,count+1)}
    for book,count in [('DQ',16),('TD',20),('RWC',11)]:
        assert [r['chapter'] for r in ledger if r['book']==book]==list(range(1,count+1))
    for relative, expected in {**frozen['dependency_sha256'],**frozen['sources']}.items():
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==expected,relative
    requirements=[x for r in ledger for x in r['requirements']]
    assert len(requirements)==len({x['id'] for x in requirements})==104
    documents=[];code_cells=0
    for row in ledger:
        path=BASE/row['notebook'];notebook=nbformat.read(path,as_version=4);nbformat.validate(notebook)
        assert notebook.cells[-1].source.startswith('## Codex evaluation against the original text')
        assert notebook.metadata.theory_coverage.dependency_sha256==frozen['dependency_sha256']
        assert notebook.metadata.theory_coverage.source_sha256=={row['source']:row['source_sha256']}
        model_cells=[c for c in notebook.cells if 'dsl-base' in c.metadata.get('tags',[])]
        assert len(model_cells)==1
        displayed=model_cells[0].source.split('\n',1)[1]
        assert hashlib.sha256(displayed.strip().encode()).hexdigest()==row['program_sha256']
        for cell in notebook.cells:
            metadata=cell.metadata;tags=metadata.get('tags',[])
            assert not any(t in tags for t in ['hide-input','hide-output','remove-cell','remove-input','remove-output'])
            assert not metadata.get('collapsed',False) and not metadata.get('jupyter',{}).get('source_hidden',False)
            if cell.cell_type=='markdown': documents.append((path,cell.source))
            if cell.cell_type=='code':
                code_cells+=1
                assert cell.execution_count is not None,(path,'unexecuted cell')
                assert all(o.output_type!='error' for o in cell.outputs),(path,'notebook exception')
                if 'learner-dialogue' in tags: assert cell.source=='%prompt'
                for tag,part in [('dsl-base','base'),('dsl-variation','variant')]:
                    if tag in tags:
                        saved=[o.get('data',{}).get(MIME) for o in cell.outputs if MIME in o.get('data',{})]
                        assert len(saved)==1 and saved[0]==runs[row['id']][part],(path,'evidence mismatch')
    def q(case,name,part='base'):
        return next(x['result'] for x in runs[case][part]['result']['queries'] if x['id']==name)
    def v(case,name,part='base'):return q(case,name,part)['value']
    def number(case,name,expected,part='base'):
        value=v(case,name,part)
        if isinstance(value,dict):value=value['value']
        assert math.isclose(value,expected,rel_tol=1e-12,abs_tol=1e-12),(case,name,value,expected)
    # Independent relationships and source arithmetic, not counts of successful parser calls.
    assert v('DQ-01','actual-events')==[] and len(v('DQ-01','actual-events','variant'))==1
    assert v('DQ-02','next-action')['option']=='revise'
    assert v('DQ-02','next-action','variant')['status']=='unresolved'
    assert len(v('DQ-02','next-action','variant')['checks'])==2  # no fallback after missing appraisal
    number('DQ-06','success-chance',.7)
    number('DQ-08','startup-value',.7*343+.3*293)
    number('DQ-08','startup-value',.9*343+.1*293,'variant')
    assert v('DQ-08','comparison')=='less' and v('DQ-08','comparison','variant')=='greater'
    assert v('DQ-09','prescribed')[0]=='prescribed' and v('DQ-09','executed')==[]
    assert v('DQ-09','prescribed','variant')==['pending']
    assert [v('DQ-13',name) for name in ['first-comparison','feared-comparison','final-comparison']]==['greater','less','greater']
    assert q('DQ-13','feared-comparison','variant')['status']=='unknown'
    number('DQ-14','projected-value',.2*360-.8*15)
    number('DQ-14','projected-value',.2*360-.8*20,'variant')
    number('TD-02','balanced-sequence',.5**6);number('TD-02','unbalanced-sequence',.5**6)
    assert [v('TD-04',name) for name in ['A','K','four','seven']]==[True,False,False,True]
    assert v('TD-04','A','variant') is False
    number('TD-05','true-positive-joint',.1*.9);number('TD-05','false-positive-joint',.9*.2)
    assert v('TD-07','after-negative-test')['option']==v('TD-07','after-negative-test','variant')['option']=='give'
    number('TD-10','lottery-utility',.5*math.sqrt(100)+.5*math.sqrt(0))
    assert v('TD-10','comparison')=='equal'
    assert v('TD-12','answer')['option']=='decline' and v('TD-12','answer','variant')['option']=='buy'
    assert v('TD-15','hiring-choice')['status']=='unresolved'
    allocation=v('TD-17','allocation','variant')['value']
    assert sum(x['value'] for x in allocation.values())==11  # retained false acceptance
    number('TD-20','high-reduction',.01);number('TD-20','low-reduction',.01)
    number('TD-20','remaining-relative',.95);number('TD-20','eliminated-relative',0)
    assert runs['TD-20']['variant']['result']['status']=='ok'  # probability above one is accepted by this ratio account
    assert math.isclose(v('RWC-01','distance')['distance'],.7)
    assert v('RWC-01','membership')['status']==v('RWC-01','membership','variant')['status']=='included'
    number('RWC-02','seam-gap',2)
    assert q('RWC-02','absent-hue')['status']=='inapplicable' and q('RWC-02','illegal-gray')['status']=='invalid'
    assert v('RWC-03','entailment')['status']=='subset' and v('RWC-03','entailment','variant')['status']=='not-subset'
    assert v('RWC-04','unchanged-observation')['value']['taste']['value']=='?'
    assert v('RWC-04','prediction','variant')['status']=='inactive'
    assert v('RWC-05','specific-default')['expected']=='no'
    assert v('RWC-05','original')['expected']=='yes' and v('RWC-05','observed-defeat')['status']=='defeated'
    assert v('RWC-06','remains-duck')['status']=='included' and v('RWC-06','individual-default')['status']=='defeated'
    assert v('RWC-07','contained')['status']=='not-subset' and v('RWC-07','contained','variant')['status']=='subset'
    assert v('RWC-10','kind','variant')['status']=='unresolved'
    assert v('RWC-11','expectation','variant')['status']=='defeated'
    assert {k for k,r in runs.items() if r['variant']['result']['status']=='rejected'}=={'DQ-04','DQ-06','TD-02','TD-05'}
    # Never mistake an outer ok for adoption or occurrence of a computed recommendation.
    for r in runs.values():
        for part in ['base','variant']:
            for query in r[part]['result'].get('queries',[]):
                value=query['result']['value']
                if isinstance(value,dict) and 'decision' in value and 'adopted' in value:
                    assert value['adopted'] is False and value['occurred'] is False
    for p in list(BASE.glob('*.md'))+[ROOT/'learning/reference/CHAPTER-COVERAGE-REPORT.md']:
        documents.append((p,p.read_text()))
    link_count=0
    for path,content in documents:
        for m in re.finditer(r'\[[^\]\n]*\]\((?:<([^>\n]+)>|([^)\n]+))\)',content):
            target=unquote(m.group(1) or m.group(2))
            if urlsplit(target).scheme:continue
            location,_,anchor=target.partition('#');dest=(path.parent/location).resolve() if location else path
            assert dest.exists(),(path,target)
            if anchor and dest.suffix=='.md':
                assert f'id="{anchor}"' in dest.read_text(),(path,anchor)
            link_count+=1
    dialogue=verify_dialogue()
    result={'notebooks':47,'executed_code_cells':code_cells,'dsl_invocations':94,'reviewed_requirements':104,
            'families_linked':26,'local_links_checked':link_count,
            'verification':'Source/runtime digests, visible code/output integrity, independent arithmetic and semantic controls passed; not a semantic admission verdict',
            'dialogue':dialogue}
    (BASE/'VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
