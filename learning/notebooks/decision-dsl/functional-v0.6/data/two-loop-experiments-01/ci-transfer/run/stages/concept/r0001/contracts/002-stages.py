#!/usr/bin/env python3
"""Versioned file handoffs for the four DecisionDSL discovery agents. No LLM execution."""
import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


REPO = Path(__file__).resolve().parents[4]
STAGES = ("observation", "concept", "rule", "evaluation")
READS = {
    "observation": {"source", "scenario", "vocabulary"},
    "concept": {"scenario", "vocabulary", "primitives", "seeds", "operators", "runtime", "concepts", "proofs"},
    "rule": {"scenario", "vocabulary", "primitives", "seeds", "operators", "runtime", "concepts", "proofs"},
}
REQUIRED = {"source", "scenario", "vocabulary", "primitives", "seeds", "operators", "runtime"}
CATEGORIES = REQUIRED | {"checks", "concepts", "proofs"}
FEEDBACK_FIELDS = {"id", "from_stage", "to_stage", "kind", "affected_ids", "problem", "evidence", "requested_change"}


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def tree(path):
    ensure(path.is_dir(), f"Missing artifact directory: {path}")
    out = {}
    for p in sorted(path.rglob("*")):
        ensure(not p.is_symlink(), f"Symlink is not a frozen artifact: {p}")
        if p.is_file():
            out[str(p.relative_to(path))] = digest(p)
    return out


def snapshot(files, dest):
    ensure(bool(files), "An input snapshot requires at least one file")
    ensure(all(p.is_file() for p in files), "All input paths must be existing files")
    ensure(not dest.exists(), f"Snapshot already exists: {dest}")
    dest.mkdir(parents=True)
    records = []
    for i, p in enumerate(files):
        q = dest / f"{i:03d}-{p.name}"
        shutil.copyfile(p, q)
        records.append({"original": str(p), "path": str(q), "sha256": digest(q)})
    return records


def contracts(stage):
    skillroot = REPO / ".claude/skills"
    shared = [skillroot / "decision-discovery-cycle/SKILL.md",
              skillroot / "decision-discovery-cycle/references/protocol.md", Path(__file__).resolve(),
              skillroot / "decision-discovery-cycle/references/two-loops.md",
              Path(__file__).with_name("cycle.py"), Path(__file__).with_name("constructors.py")]
    reused = {
        "observation": [skillroot / "decision-evidence-matrix/SKILL.md"],
        "concept": [skillroot / "decision-concept-stage/scripts/synthesis.py"],
        "rule": [skillroot / "decision-library-update/SKILL.md",
                 skillroot / "decision-rule-stage/scripts/search.py"],
        "evaluation": [skillroot / "decision-trace-compare/SKILL.md"],
    }
    return shared + [REPO / f".claude/agents/decision-{stage}.md",
                     skillroot / f"decision-{stage}-stage/SKILL.md"] + reused[stage]


def invalidate(state, stage, reason):
    for s in STAGES[STAGES.index(stage):]:
        if s in state["current"]:
            state["history"].append({"stage": s, "attempt": state["current"].pop(s), "reason": reason, "at": now()})


def verify_request(path, live_contracts=True):
    request = read(path / "request.json")
    for group in request["inputs"].values():
        for item in group:
            p = Path(item["path"])
            ensure(p.is_file() and digest(p) == item["sha256"], f"Fixed input changed: {p}")
    for item in request["contracts"]:
        p = Path(item["path"])
        ensure(p.is_file() and digest(p) == item["sha256"], f"Pinned contract changed: {p}")
        if live_contracts:
            original = Path(item["original"])
            ensure(original.is_file() and digest(original) == item["sha256"], f"Stage contract updated: {original}")
    for parent in request["upstream"].values():
        ensure(tree(Path(parent["output"])) == parent["hashes"], "Upstream snapshot changed")
    return request


def inspect_current(run, state, stage):
    attempt = run / state["current"][stage]
    key = state["current"][stage]
    ensure(digest(attempt / "request.json") == state["requests"][key], f"Attempt request changed: {attempt}")
    verify_request(attempt)
    receipt = attempt / "receipt.json"
    ensure(key not in state["receipts"] or receipt.is_file(), f"Completed receipt missing: {attempt}")
    if receipt.exists():
        ensure(digest(receipt) == state["receipts"].get(key), f"Completed receipt changed: {attempt}")
        r = read(receipt)
        ensure(r["request_sha256"] == state["requests"][key], "Receipt refers to a different request")
        ensure(tree(attempt / "output") == r["hashes"], f"Completed output changed: {attempt}")
        return r["status"]
    return "running"


def refresh(run, state):
    for stage in STAGES:
        if stage in state["current"]:
            try:
                inspect_current(run, state, stage)
            except (ValueError, OSError, KeyError, TypeError) as e:
                invalidate(state, stage, str(e))
                break


def check_feedback(item, from_stage=None):
    ensure(isinstance(item, dict) and FEEDBACK_FIELDS <= item.keys(), "Incomplete feedback record")
    ensure(item["from_stage"] in STAGES and item["to_stage"] in (*STAGES, "manager"), "Invalid feedback stage")
    ensure(from_stage is None or item["from_stage"] == from_stage, "Feedback sender does not match result stage")
    for key in ("id", "kind", "problem", "requested_change"):
        ensure(isinstance(item[key], str) and item[key].strip(), f"Feedback {key} must be nonempty")
    for key in ("affected_ids", "evidence"):
        ensure(isinstance(item[key], list) and all(isinstance(v, str) for v in item[key]), f"Feedback {key} must be a list of strings")


def result_check(result, stage):
    ensure(stage in STAGES, "Unknown result stage")
    ensure(isinstance(result, dict) and {"stage", "status", "summary", "payload", "feedback"} <= result.keys(), "Incomplete stage result")
    ensure(result["stage"] == stage and result["status"] in ("complete", "partial"), "Invalid stage/status")
    ensure(isinstance(result["summary"], str) and bool(result["summary"].strip()), "Result needs a summary")
    ensure(isinstance(result["payload"], dict) and isinstance(result["feedback"], list), "Invalid payload/feedback")
    ids = []
    for item in result["feedback"]:
        check_feedback(item, stage)
        ids.append(item["id"])
    ensure(len(set(ids)) == len(ids), "Duplicate feedback IDs")


def init(args, run):
    ensure(not run.exists(), "Run directory already exists; resume or choose a new path")
    configpath = Path(args.config).resolve()
    config = read(configpath)
    ensure(config.get("mode") in ("reconstruction", "prediction"), "Declare reconstruction or prediction mode")
    ensure(isinstance(config.get("bounds"), dict) and config["bounds"], "Declare search/iteration bounds")
    splits = config.get("splits", {})
    ensure(isinstance(splits, dict) and set(splits) == {"propose", "validate", "test"}, "Declare all three split lists")
    allids = []
    for value in splits.values():
        ensure(isinstance(value, list) and all(isinstance(v, str) for v in value), "Split IDs must be strings")
        allids.extend(value)
    ensure(len(set(allids)) == len(allids), "Split IDs overlap or repeat")
    inputs = config.get("inputs", {})
    ensure(isinstance(inputs, dict) and REQUIRED <= inputs.keys() and set(inputs) <= CATEGORIES, "Missing or unknown input categories")
    paths = {}
    for name, values in inputs.items():
        ensure(isinstance(values, list) and values and all(isinstance(v, str) for v in values), f"Input {name} requires file paths")
        paths[name] = [(configpath.parent / p).resolve() for p in values]
        ensure(all(p.is_file() for p in paths[name]), f"Missing input file in {name}")
    run.mkdir(parents=True)
    state = {"protocol_version": "1.0", "config": config, "inputs": {}, "current": {}, "history": [], "feedback": [],
             "requests": {}, "receipts": {}}
    for name, files in paths.items():
        state["inputs"][name] = snapshot(files, run / "inputs" / name / "r0001")
    write(run / "config.json", config)
    write(run / "state.json", state)
    return {"run": str(run), "next": "observation"}


def start(args, run, state):
    stage = args.stage
    refresh(run, state)
    write(run / "state.json", state)
    if args.rerun:
        invalidate(state, stage, "Explicit stage revision")
        write(run / "state.json", state)
    ensure(stage not in state["current"], "Stage already started; finish it or use --rerun")
    parents = {}
    for upstream in STAGES[:STAGES.index(stage)]:
        ensure(upstream in state["current"] and inspect_current(run, state, upstream) == "complete", f"Need completed {upstream} handoff")
        p = run / state["current"][upstream]
        parents[upstream] = p
    folder = run / "stages" / stage
    rev = len(list(folder.glob("r*"))) + 1
    attempt = folder / f"r{rev:04d}"
    allowed = set(state["inputs"]) if stage == "evaluation" else READS[stage]
    inputs = {name: items for name, items in state["inputs"].items() if name in allowed}
    for group in inputs.values():
        for item in group:
            ensure(digest(Path(item["path"])) == item["sha256"], "Run input snapshot changed")
    pinned = snapshot(contracts(stage), attempt / "contracts")
    upstream = {}
    for name, p in parents.items():
        dest = attempt / "upstream" / name
        shutil.copytree(p / "output", dest)
        upstream[name] = {"attempt": str(p), "output": str(dest), "hashes": tree(dest)}
    output = attempt / "output"
    output.mkdir()
    prior = next((h["attempt"] for h in reversed(state["history"]) if h.get("stage") == stage), None)
    request = {"stage": stage, "revision": rev, "created": now(), "mode": state["config"]["mode"],
               "splits": state["config"]["splits"], "bounds": state["config"]["bounds"],
               "inputs": inputs, "contracts": pinned, "upstream": upstream, "output": str(output),
               "previous_attempt": str(run / prior) if prior else None,
               "feedback": [read(run / f) for f in state["feedback"] if read(run / f)["to_stage"] == stage]}
    write(attempt / "request.json", request)
    state["current"][stage] = str(attempt.relative_to(run))
    state["requests"][state["current"][stage]] = digest(attempt / "request.json")
    write(run / "state.json", state)
    return {"request": str(attempt / "request.json"), "output": str(output)}


def finish(args, run, state):
    ensure(args.stage in state["current"], "Stage has not started")
    attempt = run / state["current"][args.stage]
    ensure(state["current"][args.stage] not in state["receipts"], "Stage already finished; create another attempt to revise")
    ensure(not (attempt / "receipt.json").exists(), "Stage already finished; create another attempt to revise")
    inspect_current(run, state, args.stage)
    request = read(attempt / "request.json")
    for upstream in STAGES[:STAGES.index(args.stage)]:
        ensure(upstream in state["current"] and inspect_current(run, state, upstream) == "complete", "Current upstream handoff is stale")
        ensure(request["upstream"][upstream]["attempt"] == str(run / state["current"][upstream]), "Upstream revision changed")
    result = read(attempt / "output/result.json")
    result_check(result, args.stage)
    receipt = {"stage": args.stage, "status": result["status"], "finished": now(), "hashes": tree(attempt / "output"),
               "request_sha256": digest(attempt / "request.json")}
    write(attempt / "receipt.json", receipt)
    state["receipts"][state["current"][args.stage]] = digest(attempt / "receipt.json")
    write(run / "state.json", state)
    return receipt


def feedback(args, run, state):
    result = read(Path(args.file))
    result_check(result, result.get("stage"))
    matches = [f for f in result["feedback"] if f["id"] == args.id]
    ensure(len(matches) == 1, "Feedback ID must identify one record")
    item = matches[0]
    content = lambda f: {k: v for k, v in f.items() if k != "id"}
    ensure(not any(content(read(run / p)) == content(item) for p in state["feedback"]), "Identical feedback already routed; resolve or defer it")
    name = f"feedback/{len(state['feedback']) + 1:04d}.json"
    write(run / name, item)
    state["feedback"].append(name)
    if item["to_stage"] != "manager":
        invalidate(state, item["to_stage"], f"Feedback {item['id']}: {item['problem']}")
    write(run / "state.json", state)
    return {"feedback": name, "to_stage": item["to_stage"]}


def update_input(args, run, state):
    ensure(args.reason.strip(), "An input revision needs a reason")
    files = [Path(f).resolve() for f in args.files]
    folder = run / "inputs" / args.name
    rev = len(list(folder.glob("r*"))) + 1
    state["inputs"][args.name] = snapshot(files, folder / f"r{rev:04d}")
    earliest = next(s for s in STAGES if s == "evaluation" or args.name in READS[s])
    invalidate(state, earliest, f"Input {args.name} revised: {args.reason}")
    state["history"].append({"input": args.name, "revision": rev, "reason": args.reason, "at": now()})
    write(run / "state.json", state)
    return {"input": args.name, "revision": rev, "rerun_from": earliest}


def status(run, state):
    stages = {}
    stale = None
    for s in STAGES:
        if stale:
            stages[s] = {"status": "stale", "reason": f"Depends on {stale}"}
        elif s not in state["current"]:
            stages[s] = {"status": "pending"}
        else:
            try:
                stages[s] = {"status": inspect_current(run, state, s), "attempt": state["current"][s]}
            except (ValueError, OSError, KeyError, TypeError) as e:
                stale = s
                stages[s] = {"status": "stale", "reason": str(e)}
    return {"stages": stages, "history_count": len(state["history"]), "routed_feedback": state["feedback"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "start", "finish", "status", "feedback", "update-input"):
        p = sub.add_parser(command)
        p.add_argument("run")
        if command == "init":
            p.add_argument("--config", required=True)
        elif command in ("start", "finish"):
            p.add_argument("stage", choices=STAGES)
            if command == "start":
                p.add_argument("--rerun", action="store_true")
        elif command == "feedback":
            p.add_argument("--file", required=True)
            p.add_argument("--id", required=True)
        elif command == "update-input":
            p.add_argument("--name", choices=sorted(CATEGORIES), required=True)
            p.add_argument("--files", nargs="+", required=True)
            p.add_argument("--reason", required=True)
    args = parser.parse_args()
    run = Path(args.run).resolve()
    try:
        if args.command == "init":
            response = init(args, run)
        else:
            state = read(run / "state.json")
            if args.command == "status":
                response = status(run, state)
            else:
                response = {"start": start, "finish": finish, "feedback": feedback, "update-input": update_input}[args.command](args, run, state)
        print(json.dumps(response, indent=2))
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.exit(1, f"Handoff error: {error}\n")


if __name__ == "__main__":
    main()
