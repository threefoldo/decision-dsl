"""Replay the six illustrative, unscored calls in rooms.html. Never change a study."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1] / "lib/decision-principles/studies/properties-v1"
sys.path.insert(0, str(STUDY))
import runner


def examples():
    room = json.loads((STUDY / "examples/rooms.json").read_text())
    programs = {}
    for video, walk in product([False, True, None], [False, True]):
        p = deepcopy(room)
        annex = next(o for o in p["situation"]["options"] if o["key"] == "annex")
        annex["properties"]["video"] = video
        p["parameters"] = {"minimizeWalk": walk}
        key = json.dumps([video, walk], separators=(",", ":"))
        programs[key] = p
    runner.build()
    results = runner.forward(programs.values())
    for (key, p), forecast in zip(programs.items(), results, strict=True):
        runner.verify(forecast)
        yield key, dict(program=p, forecast=forecast)


if __name__ == "__main__":
    data = dict(examples())
    if sys.argv[1:] == ["--json"]:
        print(json.dumps(data, indent=2))
    elif not sys.argv[1:]:
        page = (HERE / "rooms.html").read_text()
        saved = page.split('<script type="application/json" id="runs">')[1].split("</script>")[0]
        runner.check(json.loads(saved) == data, "room inputs or Lean traces changed")
        for key, row in data.items():
            print(key, runner.outputs(row["forecast"])["room"]["result"])
        print("All six inputs and complete Lean forecasts match the illustration.")
    else:
        raise SystemExit("Usage: python3 rooms.py [--json]")
