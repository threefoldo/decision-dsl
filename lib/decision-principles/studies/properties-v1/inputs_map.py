"""Re-encode the already coded, answer-free inputs. Never open a forecast or score here."""
from pathlib import Path
import gzip
import json

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "repair-v1" / "programs.jsonl.gz"
PRESENCE = {"present": True, "expected": True, "absent": False, "unknown": None, "possible": None}


def encode(program):
    early = program["early"]
    sup = early["supplement"]
    change = program["revisions"]
    additions = program["additions"]
    observations = ["actor." + x for x in sup["recipient"]] + ["other." + x for x in sup["fundraiser"]]
    if sup["basis"] != "none":
        observations.append("basis." + sup["basis"])
    revision = change["revision"]
    if revision["event"] != "absent":
        observations.append("event." + revision["event"])
    inquiry = additions["inquiry"]
    if inquiry:
        observations.append("scope." + inquiry["scope"])
        if inquiry["outstanding"]:
            observations.append("outstanding")
    contrast = additions["contrast"]
    if contrast:
        observations.append("attribute." + contrast["kind"])
    rating = change["rating"]
    if rating:
        observations.extend(x for x in ("merit", "defect", "reputation") if rating[x])
    if change["invitation"] and change["invitation"]["partialOffer"]:
        observations.append("partial")
    exchange = additions["exchange"]
    if exchange:
        observations.extend(
            ["topic." + exchange["topic"], "reply." + exchange["answer"], "reaction." + exchange["reaction"]]
        )
    method = program["method"]
    if method:
        observations.extend(["question." + method["question"], "information." + method["information"]])
    options = []
    for i, plan in enumerate(sup["plans"]):
        properties = dict(
            participates=plan["participates"],
            feature=PRESENCE[sup["features"][i]],
            circumstance=revision["values"][i],
            attribute=contrast["features"][i] if contrast else None,
        )
        if rating:
            properties["level"] = rating["stars"][i]
        options.append(dict(key=plan["key"], properties=properties))
    library = dict(
        views=early["models"] | program["expanded"], situation=sup["situation"], evidence=sup["evidence"]
    )
    return dict(
        profile="comparison",
        parameters={},
        situation=dict(evidence=observations, options=options),
        claims=sup["claims"],
        library=library,
    )


def load():
    programs = {}
    with gzip.open(SOURCE, "rt") as lines:
        for line in lines:
            row = json.loads(line)
            if row["case"] in programs:
                raise ValueError("repeated program")
            programs[row["case"]] = encode(row["program"])
    return programs
