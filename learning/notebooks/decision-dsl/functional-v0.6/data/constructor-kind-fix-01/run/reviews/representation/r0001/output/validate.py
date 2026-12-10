"""Call pinned structural validators only; never advance the controller."""
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[1]

def load(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

stages = load('stages', root / 'contracts/002-stages.py')
cycle = load('review_pinned_cycle', root / 'contracts/004-cycle.py')
request = json.loads((root / 'request.json').read_text())
result = json.loads((root / 'output/result.json').read_text())
stages.result_check(result, 'evaluation')
cycle.feedback_scope_check(result, request)
passed = cycle.gate_check(result, request)
record = {'envelope_valid': True, 'feedback_shape_and_scope_valid': True,
          'required_gate_checks_and_permitted_hashed_citations_valid': True,
          'gate_returned': passed, 'controller_advanced': False,
          'note': 'Structural validation does not verify semantic judgments or independence.'}
(root / 'output/validation.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record, indent=2))
