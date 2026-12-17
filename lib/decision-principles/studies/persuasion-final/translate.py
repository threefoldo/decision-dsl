"""Expand reviewed turn codes into case records, validating speakers and cutoffs."""
import re
from review import HERE, batches, PAY, ASK, prior
from sample import KNOWN, SEEN, sample
from replay import check

ZERO = re.compile(r'(?<![.\d])(?:0(?:\.0{1,2})?(?![.\d])|nothing|zero)\$?\s*(?:,?\s*(?:to\b|up to\b|-|and\b)|$)|keep (?:the|your) (?:entire|full) payment|donate \$0,',re.I)
CODES = {"d":"doubt","q":"question","t":"confidence","f":"failure"}
DESCRIPTIONS = {
    "n":"The recipient recognized a need or the importance of helping children.",
    "b":"The recipient described a personal budget constraint.",
    "s":"They indicated some money was affordable without naming a gift.",
    "h":"They indicated the entire payment was needed.",
    "d":"The recipient expressed doubts about the organization or its use of funds.",
    "q":"The recipient asked about credibility, impact or spending.",
    "t":"The recipient said contributions could make a difference through this charity.",
    "f":"The recipient expected the proposed help to fail."
}
OFFER = {
    "explicit":"The fundraiser explicitly allowed keeping all the task earnings.",
    "request":"The fundraiser asked about giving from task earnings. Declining is assumed possible.",
    "control":"The conversation concerns charitable giving. A choice about task earnings was not established in time.",
    "uncertain":"The timing, roles or payment terms are unclear. The two actions are hypothetical."
}


def expand(k,turns,line,cohort):
    position,code,topic=line.split(" ",2)
    check(re.fullmatch(r"(?:-|\d+)(?:[rz]\d+)?(?:[nbshtqdf]\d+)*x?",code),line)
    end=len(turns) if code.startswith("-") else int(re.match(r"\d+",code)[0])
    check(0<end<=len(turns) and (code.startswith("-") or end<len(turns) and turns[end]["meta"]["role"]==1),line)
    markers=re.findall(r"([a-z])(\d+)",code)
    refs={}
    for flag,idx in markers:
        i=int(idx)
        check(flag not in refs and i<end and turns[i]["meta"]["role"]==int(flag not in "rz"),line)
        refs[flag]=turns[i]["id"]
    check(len(set(refs)&CODES.keys())<=1 and len(set(refs)&set("rz"))<=1,line)
    check(not ("s" in refs or "h" in refs) or "b" in refs and not {"s","h"}<=refs.keys(),line)
    menu="explicit" if "z" in refs else "request" if "r" in refs else "control"
    if "z" in refs:
        check(ZERO.search(turns[int(dict(markers)["z"])]["text"]),line+" zero")
    if code.endswith("x"):
        menu="control"
    tag=next((c for c in refs if c in CODES),None)
    cues=[]
    if "n" in refs:
        cues.append("recipientNeed@"+refs["n"])
    if tag in ("q","d","f"):
        cues.append("sourceDoubt@"+refs[tag])
    reason="uncertain" if code.endswith("x") else menu
    facts=[DESCRIPTIONS[c] for c in refs if c in DESCRIPTIONS]
    if not facts:
        facts=["No earlier recipient statement met the criteria for need, budget or delivery."]
    situation=" ".join(["The conversation covered "+topic[0].lower()+topic[1:]+".",OFFER[reason],*facts])
    stop="-" if end==len(turns) else turns[end]["id"]
    timing=("No clear commitment was identified through the final turn." if stop=="-" else
            "The first possible decision and any reasons given in that turn are excluded.")
    if reason=="uncertain":
        timing="Conservative cutoff for an ambiguous exchange. This case is excluded."
    return dict(root=k,title=topic,through=turns[end-1]["id"],stop=stop,offer=refs.get("z",refs.get("r","-")),
        menu=menu,cue=";".join(cues) or "-",signal="limitedFunds@"+refs["b"] if "b" in refs else "-",
        situation=situation,timing=timing,evidence=CODES.get(tag,"unspecified"),deliveryRef=refs.get(tag,"-"),
        floor="some" if "s" in refs else "all" if "h" in refs else "unknown",floorRef=refs.get("s",refs.get("h","-")),
        cohort=cohort,position=position,reason=reason)


def collect(path,reserve):
    groups,manifest,hits,misses=batches(path,reserve)
    split="reserve" if reserve else "development"
    start=0 if reserve else 50
    selection=hits[start:]+misses[:10]
    codes=(HERE/(split+".txt")).read_text().splitlines()
    result=[]
    for pos,(k,line) in enumerate(zip(selection,codes,strict=True),start+1):
        check(str(pos)==line.split()[0],"Order at "+line)
        result.append(expand(k,groups[k],line,split+("-miss" if k in misses else "")))
    return groups,result


def inventory(path,rows):
    groups,manifest,selection=sample(path)
    pilot={r["root"]:r["menu"] for r in prior.pilot.read("cases.psv")}
    pilot.update({r["root"]:r["menu"] for r in prior.pilot.read("eligibility.psv")})
    first={r["root"]:r["menu"] for r in prior.read("cases.psv")}
    by_id={r["root"]:r for r in rows}
    check(len(pilot)+len(first)+len(rows)==len(set(pilot)|set(first)|set(by_id)),"Repeated case")
    records=[]
    for k in sorted(groups,key=int):
        turn=next((t["id"] for t in groups[k] if not t["meta"]["role"] and PAY.search(t["text"]) and ASK.search(t["text"])),"-")
        group,split,_=manifest[k]
        r=by_id.get(k)
        cohort="pilot" if k in pilot else "first50" if k in first else r["cohort"] if r else "screened-out"
        reason=pilot.get(k) or first.get(k) or (r["reason"] if r else "no same-turn payment and contribution match")
        check(turn=="-" or cohort!="screened-out","Unreviewed hit")
        records.append(dict(root=k,component=group,split=split,seen=str(k in SEEN),original=str(k in KNOWN),
            firstHit=turn,cohort=cohort,batch=str((int(r["position"])-1)//50+1) if r and "miss" not in cohort else "-",
            reason=reason,decision="PFG-"+k if cohort!="screened-out" else "-"))
    return records

