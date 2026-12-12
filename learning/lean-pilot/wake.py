"""One bounded Wake pass. Model output only orders predeclared typed proof actions."""
import json
import os
import re
import subprocess
import time
import urllib.request
from pathlib import Path

from cases import HERE, POLICIES, CRITERIA, RULES, witnesses

MODEL = "llama3:latest"
MODEL_SHA = "365c0bd3c000a25d28ddbf732fe1c6add414de7275464c4e4d1c3b5fcb5d8ad1"
ENDPOINT = "http://127.0.0.1:11434/api/"
TOKENS = 2048
SECONDS = 40
ALLOWED = {"propext", "Quot.sound", "Classical.choice"}


def verify_model():
    with urllib.request.urlopen(ENDPOINT + "tags", timeout=5) as response:
        tags = json.load(response)["models"]
    if not any(m["name"] == MODEL and m["digest"] == MODEL_SHA for m in tags):
        raise RuntimeError("required frozen local model digest unavailable")


def ask(prompt, cap, deadline):
    body = {"model": MODEL, "prompt": prompt, "format": "json", "stream": True,
            "options": {"temperature": 0, "seed": 17, "num_predict": cap, "num_ctx": 4096, "stop": ["}"]}}
    start = time.monotonic()
    with urllib.request.urlopen(ENDPOINT + "generate", json.dumps(body).encode(),
                                timeout=max(.01, deadline-start)) as response:
        chunks = [json.loads(line) for line in response if line.strip()]
    data = chunks[-1] if chunks else {}
    answer = "".join(x.get("response", "") for x in chunks)
    # All replies use a flat JSON object. Ollama strips the requested stop delimiter.
    if data.get("done_reason") == "stop" and not answer.rstrip().endswith("}"):
        answer += "}"
    complete = data.get("done") is True and "eval_count" in data and "context" in data
    # Ollama can omit cached input tokens from prompt_eval_count. Charge at
    # least the returned full context, as well as all explicitly reported work.
    tokens = (max(len(data["context"]), data.get("prompt_eval_count", 0) + data["eval_count"])
              if complete else len(prompt.encode()) + cap + 32)
    try:
        reply = json.loads(answer) if complete else None
    except ValueError:
        reply = None
    return reply, {"prompt": prompt, "response": answer, "complete": complete, "tokens": tokens,
                   "generated": data.get("eval_count"), "seconds": round(time.monotonic()-start, 5)}


def compile_lean(folder, path, deadline, output=None):
    cmd = ["lean", "+"+(HERE/"lean-toolchain").read_text().strip(), "-DwarningAsError=true"]
    if output:
        cmd += ["-o", str(output)]
    proc = subprocess.run(cmd+[str(path)], cwd=path.parent, env=dict(os.environ, LEAN_PATH=str(folder)),
                          capture_output=True, text=True, timeout=max(.01, deadline-time.monotonic()))
    log = proc.stdout + proc.stderr
    if proc.returncode == 0:
        for deps in re.findall(r"depends on axioms: \[([^\]]*)\]", log):
            if set(deps.split(", ")) - ALLOWED:
                raise ValueError(f"unexpected axiom dependencies: {deps}")
    return proc.returncode == 0, log


def construct(policy):
    return f"Favors.via .{CRITERIA[policy]} Uses.{RULES[policy]}"


def helper(policy):
    return (f"theorem learned_{policy} {{a b : Row}} "
            f"(h : score .{CRITERIA[policy]} a > score .{CRITERIA[policy]} b) : "
            f"Favors .{policy} a b := {construct(policy)} h\n#print axioms learned_{policy}\n")


def library(folder, active):
    # Each environment explicitly imports only its own active rules.
    path = folder/"Library.lean"
    source = "import Ratings\nopen Ratings\n" + "".join(helper(p) for p in active)
    path.write_text(source)
    ok, log = compile_lean(folder, path, time.monotonic()+SECONDS, folder/"Library.olean")
    if not ok:
        raise RuntimeError(log)
    return source, log


def trial(folder, stmt, tactic, deadline):
    path = folder/"Trial.lean"
    path.write_text("import Library\nopen Ratings\n" +
                    f"theorem trial : {stmt} := by\n  {tactic}\n#print axioms trial\n")
    return compile_lean(folder, path, deadline)


def row(values):
    return "(row " + " ".join("true" if x else "false" for x in values) + ")"


def wake(folder, case, active):
    start = time.monotonic()
    deadline = start + SECONDS
    result = {"conclusions": {}, "events": [], "calls": [], "tokens": 0, "status": "complete"}
    a, b = map(row, case["ratings"])
    for policy, info in witnesses(case).items():
        c = CRITERIA[policy]
        tie = info["option"] is None
        x, y = (a, b) if tie or info["option"] == case["options"][0] else (b, a)
        stmt = f"score .{c} {x} = score .{c} {y}" if tie else f"Favors .{policy} {x} {y}"
        event = {"policy": policy, "statement": stmt, "attempts": []}
        result["events"].append(event)

        def attempt(tier, tactic, pattern=None):
            ok, log = trial(folder, stmt, tactic, deadline)
            event["attempts"].append({"tier": tier, "tactic": tactic, "ok": ok, "diagnostic": log.strip()})
            if ok:
                event.update(tier=tier, pattern=pattern, tie=tie)
                if not tie:
                    result["conclusions"][policy] = info
            return ok

        try:
            quick = ["assumption", "rfl", "decide", "solve_by_elim"]
            if attempt(0, "first | " + " | ".join(quick)):
                continue
            if policy in active and attempt(0, f"exact learned_{policy} (by decide)", "learned_"+policy):
                continue
            # Retrieval matches the Favors goal head. Both compositions end
            # there. The model orders them; Lean checks their instantiated types.
            prompt = ("Order two candidate proof compositions for this Lean goal. "
                      'Return {"first":"tally"} or {"first":"priority"}.\n'
                      + "\n".join(f"{p}: {construct(p)} (by decide)" for p in POLICIES)
                      + "\nGoal: " + stmt + "\nLean: " + event["attempts"][-1]["diagnostic"][:240])
            if result["tokens"] + len(prompt.encode()) + 64 > TOKENS:
                result["status"] = "token_budget"
                break
            rank, call = ask(prompt, 24, deadline)
            result["calls"].append(call)
            result["tokens"] += call["tokens"]
            if result["tokens"] > TOKENS:
                raise RuntimeError("token accounting exceeded reservation")
            first = rank.get("first") if isinstance(rank, dict) else None
            order = sorted(POLICIES, key=lambda p: p != first)
            if not any(attempt(2, f"exact {construct(p)} (by decide)", p) for p in order):
                result["status"] = "unresolved"
        except (TimeoutError, subprocess.TimeoutExpired):
            result["status"] = "time_budget"
            break
    result["seconds"] = round(time.monotonic()-start, 6)
    return result
