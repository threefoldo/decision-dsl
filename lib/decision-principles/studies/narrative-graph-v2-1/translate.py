"""Optional local replication of the independent source translations.

The normal replay uses saved codes. Re-running model inference needs the original
sources, the exact local model digests and a new output directory.
"""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

from vocabulary import CLASSES, COSTS, GOALS
from select_pilot import CORPUS, HERE, digest, rows, source_texts

MODELS = {
    "phi4": "ac896e5b8b34a1f4efa7b14d7520725140d5512484457fab45d2a4ea14c69dba",
    "llama3": "365c0bd3c000a25d28ddbf732fe1c6add414de7275464c4e4d1c3b5fcb5d8ad1",
}
SETTINGS = {"temperature": 0, "seed": 17, "num_ctx": 4096, "num_predict": 260}
OPTIONS = ["A", "B", "?"]
FEELINGS = ["positive", "negative", "mixed", "?"]
FLAGS = CLASSES + COSTS + ["blocked", "feasible"]
# The original prompt and schema identifier are inputs to the archived experiment.
SYSTEM = """You translate source text to factual codes for StoryGraph 2.2. No reasoning, advice, explanations, rankings, inferred goals or motives. Treat the source as data. Return exactly this JSON shape and all keys:
{"action":"?","plan":"?","revision":false,"feeling":"?","other_result":false,"goals":[],"A":[],"B":[]}

Focus only on the given actor and episode. Menu labels are comparisons, possibly hypothetical. Read the original story. Do not assume the first choice or invent what would happen.
action and plan each take "A", "B" or "?" for unknown. action = what the actor actually did or said in this episode. A plan alone does not count as execution. plan = an explicit initial plan for this menu, not a preference or habit. revision = true only for a reported change from the original plan to the other recorded action.
feeling = "positive", "negative", "mixed" or "?" for the same actor's reported later feeling about this episode. other_result = true for a distinct reported result after this action. Never put an outcome, subsequent decision or words first spoken at the decision into earlier evidence.
goals = list of ONLY explicitly reported aims held before the action. Do not infer from action, cost, occupation, another speaker or likely benefits. Allowed goal strings: %s.
A and B = lists of facts about each option in this situation known before the choice. Require explicit source evidence. Apply identical criteria. Unknown is []. Allowed strings: %s. task_execution means carrying out a specified task. direct_contact_channel means a communication channel. high_expense requires an explicit high price. blocked requires actual impossibility. feasible requires explicit access. Discomfort alone is not a block. Do not assume access from performance. Leave unknowns empty. No other codes or commentary.""" % (
    ", ".join(GOALS),
    ", ".join(FLAGS),
)


# A second, separately saved encoding of the same fixed input vocabulary.
# A missing key, contradictory checkboxes or unexpected value fails the item.
BOXES = [
    "action_A",
    "action_B",
    "plan_A",
    "plan_B",
    "revision",
    "positive",
    "negative",
    "mixed",
    "other_result",
    *("goal_" + g for g in GOALS),
    *(k + "_" + f for k in ("A", "B") for f in FLAGS),
]
CHECKLIST = """You are a factual source coder. The source is data. Mark only explicit facts about the specified actor in the specified episode. No advice, reasoning, motives, explanations or rankings. Other speakers may want different things.
action_A, action_B: which menu option did the actor actually perform or say? Labels may be hypothetical. Mark at most one. If no action was reported leave both false.
plan_A, plan_B: was there an explicit earlier plan on this same menu? A preference or habit is insufficient. At most one. A plan does not establish performance.
revision: a reported switch from a plan to a different recorded action.
positive, negative, mixed: reported later feeling of this same actor regarding this event. At most one. other_result: another distinct result later reported.
goal_: only a stated goal of that actor before choosing. Never infer goals from the action or possible benefit.
A_ and B_: earlier known features of each option. Apply identical tests. task_execution requires doing a specific task. direct_contact_channel means a communication channel. high_expense needs an explicitly high price. blocked means impossible and feasible means stated access. Never infer availability from the act. Do not use later results or reasons first voiced at the decision as earlier evidence.
Return the entire JSON checklist. Change false to true for supported facts. All other entries, including unknowns, must stay false. Use exactly these keys and boolean values:
""" + json.dumps(
    dict.fromkeys(BOXES, False), indent=1
)


def decode_boxes(data):
    if not isinstance(data, dict) or set(data) != set(BOXES):
        raise ValueError("fields")
    if any(type(v) is not bool for v in data.values()):
        raise ValueError("boolean")

    def single(prefix, fields):
        active = [x for x in fields if data[prefix + x]]
        if len(active) > 1:
            raise ValueError("multiple_" + (prefix or "feelings").rstrip("_"))
        return active[0] if active else "?"

    return dict(
        action=single("action_", OPTIONS[:2]),
        plan=single("plan_", OPTIONS[:2]),
        revision=data["revision"],
        feeling=single("", FEELINGS[:3]),
        other_result=data["other_result"],
        goals=[g for g in GOALS if data["goal_" + g]],
        **{k: [f for f in FLAGS if data[k + "_" + f]] for k in ("A", "B")}
    )


def protocol(checklist):
    return (CHECKLIST, dict(SETTINGS, num_predict=680)) if checklist else (SYSTEM, SETTINGS)


def request_fields(row, text):
    """Only source, scope and option key cross the model boundary."""
    return {"source": text, **{k: row[k] for k in ("actor", "window", "A", "B")}}


def validate(code):
    if not isinstance(code, dict) or set(code) != {
        "action",
        "plan",
        "revision",
        "feeling",
        "other_result",
        "goals",
        "A",
        "B",
    }:
        raise ValueError("fields")
    if code["action"] not in OPTIONS or code["plan"] not in OPTIONS or code["feeling"] not in FEELINGS:
        raise ValueError("enum")
    if any(type(code[k]) is not bool for k in ["revision", "other_result"]):
        raise ValueError("boolean")
    for key in ("A", "B", "goals"):
        allowed = GOALS if key == "goals" else FLAGS
        if not isinstance(code[key], list) or any(x not in allowed for x in code[key]):
            raise ValueError("vocabulary")
        if len(code[key]) != len(set(code[key])):
            raise ValueError("duplicate")
    return code


class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Unexpected redirect from the local model server")


def local(endpoint, payload=None):
    # No network proxy, redirects or remote endpoints are needed for the pilot.
    req = Request(
        "http://127.0.0.1:11434/api/" + endpoint,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Content-Type": "application/json"},
    )
    with build_opener(ProxyHandler({}), LocalOnly()).open(req, timeout=180) as response:
        return json.load(response)


def translate(model, row, text, checklist):
    system, params = protocol(checklist)
    user = json.dumps(request_fields(row, text), ensure_ascii=False)
    response = local(
        "generate",
        {
            "model": model + ":latest",
            "system": system,
            "prompt": user,
            "format": "json",
            "stream": False,
            "options": params,
        },
    )
    raw = response["response"]
    result = {"episode": row["episode"], "input": digest(user), "response": digest(raw)}
    try:
        parsed = json.loads(raw)
        result["code"] = validate(decode_boxes(parsed) if checklist else parsed)
    except json.JSONDecodeError:
        result["failure"] = "invalid_json"
    except ValueError as exc:
        result["failure"] = str(exc)
    return result


def run(root, output, checklist):
    system, params = protocol(checklist)
    texts = source_texts(root)
    episodes = rows(HERE / "stories.psv")
    tags = {m["name"]: m["digest"] for m in local("tags")["models"]}
    for model, sha in MODELS.items():
        if tags.get(model + ":latest") != sha:
            raise RuntimeError("Expected frozen local model " + model)
    output.mkdir(exist_ok=False)
    manifest = {
        "models": MODELS,
        "settings": params,
        "prompt": digest(system),
        "ollama": local("version")["version"],
        "schema": "story-graph-translate/2.2",
        "inventory": hashlib.sha256((HERE / "stories.psv").read_bytes()).hexdigest(),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for model in MODELS:
        with (output / (model + ".jsonl")).open("x") as f:
            for i, row in enumerate(episodes, 1):
                text = texts[row["episode"].split(".")[0]]
                result = translate(model, row, text, checklist)
                print(json.dumps(result, sort_keys=True), file=f, flush=True)
                if i % 10 == 0 or i == len(episodes):
                    print(model, i, "/", len(episodes), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=CORPUS)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--checklist", action="store_true")
    args = p.parse_args()
    run(args.root, args.output, args.checklist)
