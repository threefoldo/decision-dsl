# Psych-101 local dataset

Downloaded and verified on 21 September 2026 from
[marcelbinz/Psych-101](https://huggingface.co/datasets/marcelbinz/Psych-101),
revision `611565c66395e2787cd7e3305149bb75dc138024`.

The dataset is available locally at
[raw/train/prompts_training.jsonl](raw/train/prompts_training.jsonl).
It is the original downloaded file, not a converted or filtered copy.

| Item | Verified value |
|---|---|
| File size | 859,179,475 bytes (859.2 MB; 819.4 MiB) |
| JSONL records | 60,092 |
| Fields | `text`, `experiment`, `participant`, all strings |
| Distinct experiment identifiers | 76 |
| Distinct experiment/participant pairs | 60,092 |
| Opening response markers `<<` | 10,681,650; opening/closing counts match in every record |
| SHA-256 | `7a370a94084acd6f73f20d6559214683cfadcab8a1f69e369df285ba75ccef01` |
| Source-declared license | Apache-2.0 |

Each record contains an experimental transcript with instructions, stimuli, responses and
feedback. Human responses are marked with `<<` and `>>`. The 76 literal `experiment` identifiers
in the file are not the same counting unit as the paper's 160 experimental settings; this
inventory does not reconstruct the mapping between them.

Read it without installing additional packages, from the repository root:

```python
import json
from pathlib import Path

path = Path("corpus/psych-101/raw/train/prompts_training.jsonl")
with path.open(encoding="utf-8") as stream:
    first_record = json.loads(next(stream))

print(first_record["experiment"])
print(first_record["text"][:1000])
```

For all records, iterate over the lines and apply `json.loads` to each line rather than
loading the entire file into memory. [experiments.csv](experiments.csv) lists record counts
by source experiment identifier.

The separate [Psych-101-test](https://huggingface.co/datasets/marcelbinz/Psych-101-test)
repository is gated. Its data was **not downloaded**: the file-access check returned HTTP 403
with the current authentication. Hugging Face requires account access and acceptance of its
access conditions, including contact-information sharing. No access request was submitted.
The public repository's `train` designation is preserved; no new train/test split was created.

The [source dataset card](raw/train/README.md), source Git attributes and raw data are retained
together. [manifest.json](manifest.json) records exact download URLs, revisions, file sizes,
hashes and test-access status. [validation.json](validation.json) records full-file JSON parsing,
field checks and counts; [metadata](metadata) contains repository API snapshots. The data file's
SHA-256 matches the publisher's LFS checksum. These checks establish download integrity and
basic structure, not independent validation of the behavioral records.

Raw downloads are excluded from Git by the repository's `.gitignore`; provenance and the
small inventory files remain available for version control.
