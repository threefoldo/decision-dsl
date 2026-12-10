#!/usr/bin/env python3
"""Replay a pinned same-source observation account; no new extraction or repair."""
import json,sys
from pathlib import Path
request=json.loads(Path(sys.argv[1]).read_text())
source=[json.loads(Path(item["path"]).read_text()) for item in request["inputs"]["source"]]
raw=next(item for item in source if "conversation" in item)
store=next(item for item in source if "observations" in item)
assert store["cases"]==request["splits"]["propose"]==[raw["id"]]
output=Path(request["output"])
(output/"semantic-store.json").write_text(json.dumps(store,indent=2,ensure_ascii=False)+"\n")
result={"stage":"observation","status":"complete","summary":"Replayed pinned same-source observation account unchanged; fresh semantic reviews required.","payload":{"semantic_store":"semantic-store.json","reuse":"Same complete source and observation content as parent; no new extraction or field relabeling.","source_snapshots":request["inputs"]["source"]},"feedback":[]}
(output/"result.json").write_text(json.dumps(result,indent=2)+"\n")
