"""Step 6 of process test 03: hash everything made before the outcomes, into FROZEN-BEFORE-OUTCOMES.sha256."""
import datetime
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
T = 'learning/notebooks/decision-dsl/process-test-03/'
FILES = [T + f for f in ('README.md', 'prepare.py', 'library.py', 'generate.py', 'execute.py', 'classify.py', 'freeze.py',
                         'evaluate.py', 'collect.py', 'instructions.py', 'batches.py', 'classify_claude.py', 'data/inputs.jsonl', 'data/claude/INSTRUCTIONS.md',
                         'data/api-partial-programs-run1.jsonl', 'data/api-partial-programs-run2.jsonl', 'data/subsets.json', 'data/library-reply.txt',
                         'data/vocabulary.json', 'data/programs-check.jsonl', 'data/programs-run1.jsonl',
                         'data/programs-run2.jsonl', 'data/execution.jsonl', 'data/run2-predictions.json',
                         'data/disagreements.jsonl')]
FILES += ['lib/representation/search-v0.4/library/donation-illustrative-v1.dsl', 'design/process-v0.1/DISCUSSION.md',
          '.claude/skills/decision-pipeline/SKILL.md', '.claude/skills/decision-evidence-matrix/SKILL.md',
          '.claude/skills/decision-functional-spec/SKILL.md', '.claude/skills/decision-computational-interpretation/SKILL.md',
          '.claude/skills/decision-trace-compare/SKILL.md',
          'lib/representation/search-v0.4/search.rkt', 'lib/representation/search-v0.4/run.rkt']
lines = [datetime.datetime.now().astimezone().isoformat(timespec='seconds')]
FILES += sorted(str(p.relative_to(ROOT)) for p in (HERE / 'data' / 'claude').glob('*/*.jsonl'))
lines += [f'{hashlib.sha256((ROOT / f).read_bytes()).hexdigest()}  {f}' for f in FILES]
(HERE / 'FROZEN-BEFORE-OUTCOMES.sha256').write_text('\n'.join(lines) + '\n')
print(len(FILES), 'files hashed')
