"""Paired, local line-reference translations. No answer keys or Lean result inputs."""
import argparse
import json
from pathlib import Path
import re
import time

from cohort import HERE, audit, capture, check, digest, file_hash, verify
from second import MODEL, OPTIONS, PROMPT, SHA, local_api

OLD = "They may be the same line."
NEW = ("If one line names both actions, repeat that line number for first and second "
       "instead of using a neighboring line.")
PROMPTS = {"original":PROMPT, "repeat":PROMPT.replace(OLD,NEW)}
FIELDS = ("first","second","completed","purpose")
SEEDS = (1703,1704)
CONTROLS = json.loads((HERE/"controls.json").read_text())
MODES = tuple(PROMPTS)


def unique(pairs):
    if len(pairs)!=len(dict(pairs)):
        raise ValueError("duplicate")
    return dict(pairs)


def parse(text, n, reason):
    """Return reference values without coercion or an explicit failure category."""
    if reason != "stop":
        return None,"unfinished"
    try:
        obj = json.loads(text,object_pairs_hook=unique)
    except (ValueError,TypeError):
        return None,"syntax"
    if not isinstance(obj,dict) or set(obj)!=set(FIELDS):
        return None,"fields"
    values = [obj[k] for k in FIELDS]
    if any(type(x) is not int for x in values):
        return None,"type"
    if any(x<0 or x>n for x in values):
        return None,"range"
    if any(values) and not (0 < obj["first"] <= obj["second"]):
        return None,"order" if min(values[:2])>0 else "incomplete"
    return values,"valid"


def matches(pred, expected):
    """Compare coordinates only. Last expected field permits several purpose lines."""
    if pred is None:
        return dict(valid=False, pair=False, completion=False, event=False, purpose=False, full=False)
    pair = pred[:2] == expected[:2]
    event = bool(pred[2]) == bool(expected[2])
    completed = pred[2] == expected[2]
    purpose = pred[3] in expected[3] if isinstance(expected[3], list) else pred[3]==expected[3]
    return dict(valid=True, pair=pair, completion=completed, event=event, purpose=purpose,
                full=pair and completed and purpose)


def fixtures():
    check(PROMPT.count(OLD)==1 and PROMPTS["repeat"].replace(NEW,OLD)==PROMPT,"prompt")
    for raw,reason in [("null","fields"),('{"first": 1}',"fields"),('{',"syntax"),
                       ('{"first":1,"first":2}',"syntax")]:
        check(parse(raw,2,"stop")== (None,reason),reason)
    for vals,reason in [([1,1,2,0],"valid"),([0,0,0,0],"valid"),([1,0,0,0],"incomplete"),
                        ([0,0,1,0],"incomplete"),([2,1,1,0],"order"),([1,1,1,3],"range"),
                        ([1,"1",2,0],"type"),([True,2,1,0],"type"),([1,1,0,None],"type")]:
        raw = json.dumps(dict(zip(FIELDS,vals)))
        check(parse(raw,2,"stop")[1]==reason, reason)
        check(parse(raw,2,"length")[1]=="unfinished","budget")
    correct = [it["expected"] for it in CONTROLS.values()]
    planted = [[1,2,2,1]] + correct[1:]
    def hits(rows):
        return sum(matches(p,q)["full"] for p,q in zip(rows,correct,strict=True))
    check(hits(correct)-hits(planted)==1 and hits(list(correct))==hits(correct),"planted or null")
    check(hits([[0]*4]*len(correct))==3 and hits([None]*len(correct))==0,"constant or invalid")
    check(matches([1,2,0,3],[1,2,0,[2,3]])["full"],"multiple purpose lines")


def schedule(keys):
    for repeat,seed in enumerate(SEEDS):
        for i,k in enumerate(keys):
            for mode in (MODES if (i+repeat)%2==0 else MODES[::-1]):
                yield k,seed,mode


def packet(lines,seed,mode):
    body = "\n".join(f"{i}. {s}" for i,s in enumerate(lines,1))
    return dict(model=MODEL,prompt=PROMPTS[mode]+body,options=dict(OPTIONS,seed=seed),format="json",stream=False)


def model_info():
    models = {r["name"]:r["digest"] for r in local_api("tags")["models"]}
    check(models[MODEL]==SHA, "model digest")
    model = local_api("show",{"name":MODEL})
    return dict(name=MODEL,digest=SHA,version=local_api("version")["version"],
                prompts=PROMPTS,options=OPTIONS,seeds=SEEDS,template=model["template"],
                parameters=model["parameters"],details=model["details"],
                tokenizer={k:v for k,v in model["model_info"].items() if k.startswith("tokenizer.")})


def token_info(response):
    # Ollama 0.3.6 returns the tokenized context. Locate the first numbered
    # source line and the closing user / opening assistant tokens in Phi-4.
    tokens = response.get("context",[])
    split = next((i for i in range(len(tokens)) if tokens[i:i+2]==[16,13]), None)
    end = next((i for i in range(len(tokens))
                if tokens[i:i+6]==[100265,198,100264,78191,100266,198]), None)
    check(split is not None and end is not None and split < end,"unexpected template or tokenizer")
    before, source, output = tokens[:split],tokens[split:end],tokens[end+6:]
    return dict(prefixHash=digest(json.dumps(before)),bodyHash=digest(json.dumps(source)),
                prefixTokens=len(before),sourceTokens=len(source),outputTokens=output,
                tokensEvaluated=response.get("prompt_eval_count"),generated=response.get("eval_count"))


def safe(text):
    return (not re.search(r'[^A-Za-z0-9\s":.,{}\[\]+-]',text)
            and set(re.findall("[a-zA-Z]+",text)) <= set(FIELDS)|{"null","true","false"})


def collect(base, path, vault):
    fixtures()
    audit.hashes(HERE/"probe.sha256")
    audit.hashes(HERE/"selection.sha256")
    check(not (HERE/"translations.jsonl").exists(),"use frozen translations")
    check(HERE not in vault.resolve().parents and vault.resolve()!=HERE,"private local folder required")
    check(json.loads((HERE/"model.json").read_text())==json.loads(json.dumps(model_info())),"model changed")
    _,texts = verify(base)
    items = {k:v["lines"] for k,v in CONTROLS.items()} | texts
    plans = list(schedule(items))
    prior = [json.loads(s) for s in path.read_text().splitlines()] if path.exists() else []
    check([(r["key"],r["seed"],r["mode"]) for r in prior]==plans[:len(prior)],"incomplete checkpoint")
    vault.mkdir(exist_ok=True,mode=0o700)
    with path.open("a") as f:
        for idx,(k,seed,mode) in enumerate(plans[len(prior):],len(prior)+1):
            req = packet(items[k],seed,mode)
            started = time.monotonic()
            res = local_api("generate",req)
            elapsed = round(time.monotonic()-started,4)
            token = token_info(res)
            text = res["response"]
            reason = res.get("done_reason") if res.get("done") else "unfinished"
            refs, status = parse(text,len(items[k]),reason)
            if not safe(text):
                # Keep unrestricted model text private. Retain the exact
                # original status and digest without exposing source prose.
                with (vault/f"{idx}.json").open("x") as private:
                    json.dump(dict(text=text,tokens=token.pop("outputTokens")),private)
                check(refs is None,"valid references should be numeric")
                text = None
            record = dict(key=k,seed=seed,mode=mode,promptHash=digest(req["prompt"]),
                          response=text,outputHash=digest(res["response"]),reason=reason,refs=refs,
                          status=status,elapsed=elapsed,**token)
            print(json.dumps(record,sort_keys=True),file=f,flush=True)
            if idx%20==0 or idx==len(plans):
                print(idx,len(plans),flush=True)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect",nargs=3,type=Path,metavar=("CORPUS","CHECKPOINT","PRIVATE"))
    p.add_argument("--capture-model",action="store_true")
    args = p.parse_args()
    fixtures()
    if args.capture_model:
        capture("model.json",(json.dumps(model_info(),sort_keys=True,indent=2)+"\n").encode(),True)
    if args.collect:
        collect(*args.collect)
