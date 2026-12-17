"""Human-readable source joins. No field in these records is a Lean input."""
from functools import lru_cache
from coding import HERE, check, index, observation, options
from select_pilot import ROOT, STUDIES, digest, rows


@lru_cache(maxsize=None)
def table(path, key="key"):
    return index(rows(STUDIES / path), key)


def reviewed_source(case):
    """Use the reviewed decision window, including follow-up choices with new keys."""
    episode = case["id"]
    r = table(HERE / "reviewed.psv", "episode")[episode]
    origin, ref = r["reference"].split("#")
    key = ref.split("/")[0]
    if origin in ("pages/problems.psv", "interaction/new.psv"):
        t = table(ROOT / origin if origin.startswith("pages/") else origin, "id")[key]
        question, situation, after = t["problem"], t["situation"], t["after"]
    elif origin.startswith("follow-through/"):
        t = table("follow-through/cases.psv")[key]
        question = t["question"]
        situation = t["situation"] + (" " + t["next"] if episode.endswith(".2") else "")
        after = "-"
    elif origin.startswith(("narrative-pilot/", "standards-transfer/")):
        t = table(origin)[key]
        question, situation, after = t["question"], t["situation"], t["after"]
        if episode == "SHP-R10.2":
            question = "How did the worker respond to further messages?"
            situation = "The worker had declined unpaid standby on a day off. Further messages arrived."
            after = "-"
        elif episode == "Scruples-Satp2to.2":
            question = "What did the writer do after receiving the paperwork?"
            situation = "The writer had required finalization before dating. The other person brought the completed paperwork."
            after = "-"
    elif episode == "PFG-971":
        question = "What did the recipient do with the task payment?"
        situation = (
            "The recipient had described high bills, family expenses and an interest in giving later. "
            "At disclosure, the recipient mentioned birthday expenses."
        )
        after = "A further request for five cents was declined."
    elif episode == "PFG-15830":
        question = "What did the recipient do with the task payment?"
        situation = (
            "The recipient had given to familiar groups and wanted to learn more about this one. "
            "At disclosure the recipient mentioned research and limited time."
        )
        after = "-"
    else:
        raise ValueError("Missing reviewed source " + episode)
    return dict(
        source=r["reference"],
        question=question,
        situation=situation,
        after=after or "-",
        menu=dict(zip(r["options"], (r["first"], r["second"]), strict=True)),
        proposed=r["proposed"],
        record=observation(case),
    )


def property_source(case):
    """Restore the original stable permutation. Independently check it against the recorded positions."""
    key, audit = case["id"], case["audit"]
    if case["dataset"] == "PersuasionForGood":
        meta = table("properties-v1/cases.psv", "case")[key]
        for source in ("persuasion-pilot/cases", "persuasion-50/cases", "persuasion-final/development"):
            t = table(source + ".psv", "root").get(key.removeprefix("PFG-"))
            if t:
                return dict(
                    question="What did the recipient do with the task payment?",
                    situation=t["situation"],
                    cutoff=t["timing"],
                    chatPosition=meta["chat"],
                    menu={"G": "Give from the payment", "K": "Keep the payment"},
                    after="-",
                    problemSource=source + ".psv#" + t["root"],
                )
        raise ValueError("Missing donation case " + key)
    folder = audit["menuSource"]
    t = table(folder + "/cases.psv")[key]
    observed = table(folder + "/choices.psv").get(key)
    narrative = folder.startswith("narrative-")
    if narrative:
        values = ["one", "two"]
        basis = audit["sourceId"]
        position = values[int(observed["position"]) - 1] if observed else None
    else:
        values = ["act", "alternative"]
        basis = key
        position = observed["observed"] if observed else None
    if int(digest(basis), 16) % 2:
        values.reverse()
    mapping = dict(zip("AB", values, strict=True))
    check(mapping.get(observation(case)) == position, key + " source labels disagree with record")
    return dict(
        question=t["question"],
        situation=t["situation"],
        after=t["after"] or "-",
        problemSource=folder + "/cases.psv#" + key,
        menu={k: t[v] for k, v in mapping.items()},
    )


def scale_source(case):
    if "reviewedEpisode" in case:
        return dict(
            reviewed_source(dict(case, id=case["reviewedEpisode"])), projection=case["audit"]["source"]
        )
    key = case["id"]
    audit = dict(case["audit"])
    if case["batch"].startswith("foundations-"):
        details = dict(
            question="Which option did the participant select?",
            situation=audit.pop("inputs"),
            menu=dict(zip("LR", audit.pop("keys"), strict=True)),
            after="-",
        )
    elif case["batch"] == "properties-v1":
        details = property_source(case)
    else:
        k = key.split("-", 1)[1]
        if key.startswith("INT-"):
            t = table("interaction/new.psv", "id")[k]
            menu = {k: t[k] for k in "AB"}
        else:
            t = table(ROOT / "pages/problems.psv", "id")[k]
            labels = table("reconstruction-100/cases.psv", "id")[k]
            menu = {"A": labels["choice"], "B": labels["contrast"].removeprefix("?")}
        details = dict(
            question=t["problem"],
            situation=t["situation"],
            decision=t["decision"],
            after=t["after"] or "-",
            menu=menu,
        )
    check(list(details["menu"]) == options(case), key + " source menu differs")
    return dict(audit, **details, record=observation(case))
