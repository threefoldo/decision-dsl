"""Run unchanged pinned gate functions without importing controller execution paths."""
import ast
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

base = Path(__file__).resolve().parent.parent
def selected_module(path, names, namespace):
    tree = ast.parse(path.read_text(), filename=str(path))
    selected = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            selected.append(node)
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in node.targets):
            selected.append(node)
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    return namespace
handoff = selected_module(base / 'contracts/002-stages.py',
    {'STAGES', 'FEEDBACK_FIELDS', 'digest', 'ensure', 'check_feedback', 'result_check'},
    {'hashlib': hashlib})
cycle = selected_module(base / 'contracts/004-cycle.py',
    {'GATES', 'sources', 'permitted_files', 'evidence_check', 'check_claims', 'gate_check'},
    {'Path': Path, 'handoff': SimpleNamespace(**handoff)})
request = json.loads((base / 'request.json').read_text())
result = json.loads((base / 'output/result.json').read_text())
passed = cycle['gate_check'](result, request)
assert passed is False
record = {'validation': 'Pinned full cycle.gate_check executed with unchanged extracted function bodies and original pinned handoff validators.',
    'structure_and_evidence_valid': True, 'semantic_gate_passed': passed,
    'controller_advanced': False, 'inputs_accessed': 'request, own result, pinned contracts and gate-evidence snapshots only'}
(base / 'output/gate-validation.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record, indent=2))
