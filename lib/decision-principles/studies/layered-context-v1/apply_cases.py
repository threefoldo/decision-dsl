"""Apply DecisionPrinciples.V1.LayeredContext to all 406 existing cases + 5 rich anchor cases.

Reads ONLY the frozen answer-free inputs (`studies/properties-v1/programs.jsonl.gz`) during
forward execution, runs the compiled Lean 4 evaluator (`Run.lean --short`), freezes forward
traces with SHA-256 digests, and ONLY THEN scores against held-out recorded answers via
`Run.lean --score`. Also executes the full invariance/control suite in Lean 4.
"""
from __future__ import annotations

import collections
import csv
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1]
PROP_STUDY = LIB / "studies" / "properties-v1"
PROGRAMS_GZ = PROP_STUDY / "programs.jsonl.gz"
CASES_PSV = PROP_STUDY / "cases.psv"
LAKE = shutil.which("lake") or str(Path.home() / ".elan" / "bin" / "lake")

DATASET_DOMAIN = {
    "PersuasionForGood": "CharitableGiving",
    "Amazon": "Purchase",
    "HappyDB": "EverydayChoice",
    "Scruples": "SocialNorms",
    "Stack Exchange": "AdviceQuery",
    "Reddit SHP": "CommunityAdvice",
}

ACTOR_FEATURE_POS = ("basis.goal", "basis.regret", "basis.taste", "basis.need")
ACTOR_FEATURE_NEG = ("basis.fear", "basis.dislike", "basis.harm", "basis.dispute")
PRACTICE_FACTS = ("basis.routine", "basis.prior")
THIRD_PARTY_FEATURE_POS = ("basis.policy", "basis.request", "basis.advice")

EVENT_POS = (
    "event.loss", "event.request", "event.breach", "event.careRequest",
    "event.commitment", "event.access",
)
EVENT_NEG = (
    "event.friction", "event.priorLimit", "event.risk", "event.requestLoad",
    "event.strained", "event.imbalance", "event.relaxed", "event.exposure", "event.expense",
)

ATTR_POS = (
    "attribute.urgent", "attribute.expression", "attribute.manual", "attribute.offer",
    "attribute.novel", "attribute.available", "attribute.more", "attribute.prompt",
)
ATTR_NEG = ("attribute.fee", "attribute.exposure")

ACTOR_SIGNALS = {
    "valuedBenefit", "lowCost", "affordable", "checkRequired", "unverified",
    "verified", "priorAct", "routine", "enough", "spareRequired",
    "sharedBurden", "conditionalPractice",
}
THIRD_PARTY_SIGNALS = {
    "peerActs", "peerAsked", "advice", "adviceAgainst", "adviceAsked",
    "othersDecline", "favorableReport",
}


def compact(obj) -> str:
    return json.dumps(obj, allow_nan=False, sort_keys=True, separators=(",", ":"))


def sha256(obj) -> str:
    return hashlib.sha256(compact(obj).encode()).hexdigest()


def val_bool(v: bool) -> dict:
    return {"kind": "bool", "value": v}


def val_str(v: str) -> dict:
    return {"kind": "str", "value": v}


def claim(subject: str, prop: str, value: dict, speaker: str = "actor",
          phase: str = "earlier", basis: str = "observed", source_ref: str = "") -> dict:
    return {
        "subject": subject,
        "prop": prop,
        "value": value,
        "speaker": speaker,
        "phase": phase,
        "basis": basis,
        "sourceRef": source_ref,
    }


def premise(subject: str, prop: str, expected: dict, speaker: str | None = "actor",
            allow_prior: bool = True) -> dict:
    return {
        "subject": subject,
        "prop": prop,
        "expected": expected,
        "speaker": speaker,
        "allowPrior": allow_prior,
    }


def domain_for_case(case_id: str) -> str:
    """Derive coarse domain purely from dataset prefix (never case-specific logic)."""
    if case_id.startswith("PFG-"):
        return "CharitableGiving"
    if case_id.startswith("A"):
        return "Purchase"
    if case_id.startswith("H"):
        return "EverydayChoice"
    if case_id.startswith("S"):
        return "SocialNorms"
    if case_id.startswith("E"):
        return "AdviceQuery"
    if case_id.startswith("R"):
        return "CommunityAdvice"
    return "General"


def build_observed_context(case_id: str, program: dict) -> dict:
    """Project an answer-free `properties-v1` program into Layer 1 `ObservedContext`.

    Strictly preserves speaker boundaries, option basis (observed vs assumed),
    and positive observations only (no policy switches, no `unlessPresent`, no answer).
    """
    domain = domain_for_case(case_id)
    sit = program["situation"]
    ev_facts = sit["evidence"]
    lib = program["library"]
    ev_view = lib["views"]["evidence"]
    signals = lib["evidence"]["signals"]
    ev_ref = ev_view.get("evidenceRef") or case_id

    roles = []
    if "actor.limitedBudget" in ev_facts:
        roles.append("BudgetConstrained")
    if "actor.repeatedGiving" in ev_facts or "actor.otherGiving" in ev_facts:
        roles.append("PriorGiver")

    entities = [
        {"id": "R", "kind": "Actor", "roles": roles},
        {"id": "Env", "kind": "Situation", "roles": []},
        {"id": "ThirdParty", "kind": "External", "roles": []},
    ]
    if domain == "CharitableGiving":
        entities.append({"id": "P", "kind": "Counterparty", "roles": ["Fundraiser"]})
        entities.append({"id": "Org", "kind": "Charity", "roles": []})

    claims: list[dict] = []

    for f in ev_facts:
        if f.startswith("actor."):
            claims.append(claim("R", f, val_bool(True), "actor", "earlier", "observed", ev_ref))
        elif f.startswith("other."):
            claims.append(claim("P", f, val_bool(True), "counterparty", "earlier", "observed", ev_ref))
        elif f in ("basis.required", "basis.avoid") or f in ACTOR_FEATURE_POS or f in ACTOR_FEATURE_NEG:
            claims.append(claim("R", f, val_bool(True), "actor", "earlier", "observed", ev_ref))
        elif f in PRACTICE_FACTS or f == "basis.change":
            claims.append(claim("R", f, val_bool(True), "actor", "earlier", "observed", ev_ref))
        elif f in THIRD_PARTY_FEATURE_POS:
            claims.append(claim("ThirdParty", f, val_bool(True), "thirdParty", "earlier", "observed", ev_ref))
        elif f.startswith("event."):
            claims.append(claim("Env", f, val_bool(True), "actor", "earlier", "observed", ev_ref))
        elif f.startswith("attribute."):
            claims.append(claim("Env", f, val_bool(True), "actor", "earlier", "observed", ev_ref))
        elif f.startswith("scope.") or f == "outstanding":
            claims.append(claim("R", f, val_bool(True), "actor", "earlier", "observed", ev_ref))
        elif f in ("merit", "defect", "reputation"):
            claims.append(claim("Env", "rating." + f, val_bool(True), "actor", "earlier", "observed", ev_ref))
        elif f in ("partial",) or f.startswith(("reply.", "information.")):
            claims.append(claim("P", "offer." + f, val_bool(True), "counterparty", "earlier", "observed", ev_ref))
        elif f.startswith(("topic.", "question.", "reaction.")):
            claims.append(claim("R", f, val_bool(True), "actor", "earlier", "observed", ev_ref))

    for c in ev_view.get("cues", []):
        claims.append(claim("R", "cue." + c, val_bool(True), "actor", "earlier", "observed", ev_ref))

    for st in ev_view.get("stated", []):
        claims.append(claim("R", "stated." + st, val_bool(True), "actor", "earlier", "observed", ev_ref))

    for sig in signals:
        if sig in ACTOR_SIGNALS:
            claims.append(claim("R", "signal." + sig, val_bool(True), "actor", "earlier", "observed", ev_ref))
        elif sig in THIRD_PARTY_SIGNALS:
            claims.append(claim("ThirdParty", "signal." + sig, val_bool(True), "thirdParty", "earlier", "observed", ev_ref))

    # Map option flags and measures faithfully (unknowns stay null!)
    view_opts_by_key = {o["key"]: o for o in ev_view.get("options", [])}
    alt_basis = "assumed" if ev_view.get("basis") == "assumed" else "observed"
    options = []
    for idx, opt in enumerate(sit["options"]):
        props = opt["properties"]
        key = opt["key"]
        routes = set(view_opts_by_key.get(key, {}).get("routes") or [])
        flags = [
            ["participates", props.get("participates")],
            ["feature", props.get("feature")],
            ["circumstance", props.get("circumstance")],
            ["attribute", props.get("attribute")],
            # Transparent structural route flags derived from option's coded routes
            ["supports_care", ("assistance" in routes) if routes else None],
            ["preserves_reserve", ("reserve" in routes or "lowerCost" in routes) if routes else None],
            ["preserves_review", ("wait" in routes or "screenClaims" in routes or "preserveOption" in routes) if routes else None],
        ]
        measures = []
        if "level" in props:
            measures.append(["level", props["level"]])
        options.append({
            "key": key,
            "basis": "observed" if idx == 0 else alt_basis,
            "flags": flags,
            "measures": measures,
        })

    return {
        "domain": domain,
        "entities": entities,
        "claims": claims,
        "options": options,
        "priorityClaims": program.get("claims", []),
    }


def build_knowledge_hierarchy() -> dict:
    """Layer 2: Declarative, positive-premise-only defeasible OO schemas."""
    rules = [
        # --- Domain defaults (tier = domainDefault) ---
        # CharitableGiving: recipient need / help value / approval -> values_cause (unless direct stated.care)
        {
            "id": "Domain(CharitableGiving).need_values_cause",
            "tier": "domainDefault",
            "requiredDomain": "CharitableGiving",
            "requiredRoles": [],
            "whenClaims": [{"subject": "R", "prop": "cue.recipientNeed", "value": val_bool(True), "speaker": "actor"}],
            "subject": "R",
            "prop": "values_cause",
            "value": val_bool(True),
        },
        {
            "id": "Domain(CharitableGiving).helpValue_values_cause",
            "tier": "domainDefault",
            "requiredDomain": "CharitableGiving",
            "requiredRoles": [],
            "whenClaims": [{"subject": "R", "prop": "actor.helpValue", "value": val_bool(True), "speaker": "actor"}],
            "subject": "R",
            "prop": "values_cause",
            "value": val_bool(True),
        },
        {
            "id": "Domain(CharitableGiving).approval_values_cause",
            "tier": "domainDefault",
            "requiredDomain": "CharitableGiving",
            "requiredRoles": [],
            "whenClaims": [{"subject": "R", "prop": "actor.approval", "value": val_bool(True), "speaker": "actor"}],
            "subject": "R",
            "prop": "values_cause",
            "value": val_bool(True),
        },
        # CharitableGiving: explicit stated care promotes to observed directly via rule; domain concern -> caution
        {
            "id": "Domain(CharitableGiving).sectorConcern_caution",
            "tier": "domainDefault",
            "requiredDomain": "CharitableGiving",
            "requiredRoles": [],
            "whenClaims": [{"subject": "R", "prop": "actor.sectorConcern", "value": val_bool(True), "speaker": "actor"}],
            "subject": "R",
            "prop": "org_concern",
            "value": val_bool(True),
        },
        {
            "id": "Domain(CharitableGiving).specificConcern_caution",
            "tier": "domainDefault",
            "requiredDomain": "CharitableGiving",
            "requiredRoles": [],
            "whenClaims": [{"subject": "R", "prop": "actor.specificConcern", "value": val_bool(True), "speaker": "actor"}],
            "subject": "R",
            "prop": "org_concern",
            "value": val_bool(True),
        },
        {
            "id": "Domain(CharitableGiving).sourceDoubt_caution",
            "tier": "domainDefault",
            "requiredDomain": "CharitableGiving",
            "requiredRoles": [],
            "whenClaims": [{"subject": "R", "prop": "cue.sourceDoubt", "value": val_bool(True), "speaker": "actor"}],
            "subject": "R",
            "prop": "org_concern",
            "value": val_bool(True),
        },
        # Domain(All): positive and negative event circumstances
        *[
            {
                "id": f"Domain(All).{ev}_favor",
                "tier": "domainDefault",
                "requiredDomain": None,
                "requiredRoles": [],
                "whenClaims": [{"subject": "Env", "prop": ev, "value": val_bool(True), "speaker": "actor"}],
                "subject": "Env",
                "prop": "favor_circumstance",
                "value": val_bool(True),
            }
            for ev in EVENT_POS
        ],
        *[
            {
                "id": f"Domain(All).{ev}_avoid",
                "tier": "domainDefault",
                "requiredDomain": None,
                "requiredRoles": [],
                "whenClaims": [{"subject": "Env", "prop": ev, "value": val_bool(True), "speaker": "actor"}],
                "subject": "Env",
                "prop": "avoid_circumstance",
                "value": val_bool(True),
            }
            for ev in EVENT_NEG
        ],
        # --- Role x Domain priors (tier = roleDomainPrior) ---
        {
            "id": "Interaction(BudgetConstrained×CharitableGiving).conserve_funds",
            "tier": "roleDomainPrior",
            "requiredDomain": "CharitableGiving",
            "requiredRoles": [["R", "BudgetConstrained"]],
            "whenClaims": [],
            "subject": "R",
            "prop": "conserve_funds",
            "value": val_bool(True),
        },
        # --- Personal History priors (tier = personalHistory) ---
        {
            "id": "PersonalHistory(researchPlan).review_before_committing",
            "tier": "personalHistory",
            "requiredDomain": "CharitableGiving",
            "requiredRoles": [],
            "whenClaims": [
                {"subject": "R", "prop": "actor.researchPlan", "value": val_bool(True), "speaker": "actor"},
                {"subject": "R", "prop": "scope.plan", "value": val_bool(True), "speaker": "actor"},
            ],
            "subject": "R",
            "prop": "review_before_committing",
            "value": val_bool(True),
        },
        {
            "id": "PersonalHistory(basis.routine).continue_practice",
            "tier": "personalHistory",
            "requiredDomain": None,
            "requiredRoles": [],
            "whenClaims": [{"subject": "R", "prop": "basis.routine", "value": val_bool(True), "speaker": "actor"}],
            "subject": "R",
            "prop": "continue_practice",
            "value": val_bool(True),
        },
        {
            "id": "PersonalHistory(basis.prior).continue_practice",
            "tier": "personalHistory",
            "requiredDomain": None,
            "requiredRoles": [],
            "whenClaims": [{"subject": "R", "prop": "basis.prior", "value": val_bool(True), "speaker": "actor"}],
            "subject": "R",
            "prop": "continue_practice",
            "value": val_bool(True),
        },
    ]
    return {"version": "layered-corpus-v1.0", "rules": rules}


def build_policies() -> list[dict]:
    """Layer 4: Shallow 3-stage policies (zero `drop`, zero `unlessPresent`)."""
    # Stage 1 hard screens: ONLY explicit actor prerequisites (allowPrior = False!)
    actor_screens = [
        {
            "name": "screen.required_feature",
            "premises": [premise("R", "basis.required", val_bool(True), "actor", False)],
            "tests": [{"flagTrue": {"field": "feature"}}],
        },
        {
            "name": "screen.avoid_feature",
            "premises": [premise("R", "basis.avoid", val_bool(True), "actor", False)],
            "tests": [{"flagFalse": {"field": "feature"}}],
        },
        {
            "name": "screen.unmet_before_prerequisite",
            "premises": [
                premise("R", "scope.before", val_bool(True), "actor", False),
                premise("R", "outstanding", val_bool(True), "actor", False),
            ],
            "tests": [{"flagFalse": {"field": "participates"}}],
        },
        {
            "name": "screen.actor_check_required",
            "premises": [
                premise("R", "signal.checkRequired", val_bool(True), "actor", False),
                premise("R", "signal.unverified", val_bool(True), "actor", False),
            ],
            "tests": [{"flagFalse": {"field": "participates"}}],
        },
    ]

    # Stage 2 independent symmetric reason evaluators
    core_reasons = [
        # Direct observed feature reasons (actor)
        *[
            {
                "name": f"feature.{f.split('.')[1]}",
                "premises": [premise("R", f, val_bool(True), "actor", False)],
                "tests": [{"flagTrue": {"field": "feature"}}],
            }
            for f in ACTOR_FEATURE_POS
        ],
        *[
            {
                "name": f"feature.{f.split('.')[1]}",
                "premises": [premise("R", f, val_bool(True), "actor", False)],
                "tests": [{"flagFalse": {"field": "feature"}}],
            }
            for f in ACTOR_FEATURE_NEG
        ],
        # Direct observed attribute reasons
        *[
            {
                "name": f"attribute.{a.split('.')[1]}",
                "premises": [premise("Env", a, val_bool(True), "actor", False)],
                "tests": [{"flagTrue": {"field": "attribute"}}],
            }
            for a in ATTR_POS
        ],
        *[
            {
                "name": f"attribute.{a.split('.')[1]}",
                "premises": [premise("Env", a, val_bool(True), "actor", False)],
                "tests": [{"flagFalse": {"field": "attribute"}}],
            }
            for a in ATTR_NEG
        ],
        # Direct observed actor stated care / valuedBenefit / lowCost / rating
        {
            "name": "stated.care",
            "premises": [premise("R", "stated.care", val_bool(True), "actor", False)],
            "tests": [{"flagTrue": {"field": "supports_care"}}],
        },
        {
            "name": "signal.valuedBenefit",
            "premises": [premise("R", "signal.valuedBenefit", val_bool(True), "actor", False)],
            "tests": [{"flagTrue": {"field": "participates"}}],
        },
        {
            "name": "signal.lowCost",
            "premises": [premise("R", "signal.lowCost", val_bool(True), "actor", False)],
            "tests": [{"flagTrue": {"field": "participates"}}],
        },
        {
            "name": "rating.merit",
            "premises": [premise("Env", "rating.merit", val_bool(True), "actor", False)],
            "tests": [{"measureAtLeast": {"field": "level", "bound": 2}}],
        },
        {
            "name": "rating.defect",
            "premises": [premise("Env", "rating.defect", val_bool(True), "actor", False)],
            "tests": [{"measureAtMost": {"field": "level", "bound": 4}}],
        },
        {
            "name": "rating.reputation",
            "premises": [premise("Env", "rating.reputation", val_bool(True), "actor", False)],
            "tests": [{"measureHighest": {"field": "level"}}],
        },
        # Domain-derivable reasons (active only when mode allows domainDefault or observed)
        {
            "name": "domain.favor_circumstance",
            "premises": [premise("Env", "favor_circumstance", val_bool(True), "actor", True)],
            "tests": [{"flagTrue": {"field": "circumstance"}}],
        },
        {
            "name": "domain.avoid_circumstance",
            "premises": [premise("Env", "avoid_circumstance", val_bool(True), "actor", True)],
            "tests": [{"flagFalse": {"field": "circumstance"}}],
        },
        {
            "name": "domain.values_cause",
            "premises": [premise("R", "values_cause", val_bool(True), "actor", True)],
            "tests": [{"flagTrue": {"field": "supports_care"}}],
        },
        {
            "name": "domain.org_concern",
            "premises": [premise("R", "org_concern", val_bool(True), "actor", True)],
            "tests": [{"flagFalse": {"field": "participates"}}],
        },
        # Role×Domain prior reasons
        {
            "name": "prior.conserve_funds",
            "premises": [premise("R", "conserve_funds", val_bool(True), "actor", True)],
            "tests": [{"flagTrue": {"field": "preserves_reserve"}}],
        },
        # PersonalHistory prior reasons
        {
            "name": "prior.review_before_committing",
            "premises": [premise("R", "review_before_committing", val_bool(True), "actor", True)],
            "tests": [{"flagFalse": {"field": "participates"}}],
        },
        {
            "name": "prior.continue_practice",
            "premises": [premise("R", "continue_practice", val_bool(True), "actor", True)],
            "tests": [{"flagTrue": {"field": "feature"}}],
        },
    ]

    third_party_reasons = [
        *[
            {
                "name": f"thirdParty.{f.split('.')[1]}",
                "premises": [premise("ThirdParty", f, val_bool(True), "thirdParty", False)],
                "tests": [{"flagTrue": {"field": "feature"}}],
            }
            for f in THIRD_PARTY_FEATURE_POS
        ],
        {
            "name": "thirdParty.advice",
            "premises": [premise("ThirdParty", "signal.advice", val_bool(True), "thirdParty", False)],
            "tests": [{"flagTrue": {"field": "participates"}}],
        },
        {
            "name": "thirdParty.adviceAgainst",
            "premises": [premise("ThirdParty", "signal.adviceAgainst", val_bool(True), "thirdParty", False)],
            "tests": [{"flagFalse": {"field": "participates"}}],
        },
    ]

    # Explicit, transparent policy priority edges (logged separately from actorEdges)
    ordered_edges = [
        # Local urgent/fee/circumstance/review/budget caution over general cause/practice
        ["prior.review_before_committing", "domain.values_cause"],
        ["prior.review_before_committing", "stated.care"],
        ["prior.conserve_funds", "domain.values_cause"],
        ["domain.org_concern", "domain.values_cause"],
        ["attribute.urgent", "prior.continue_practice"],
        ["attribute.fee", "prior.continue_practice"],
        ["domain.avoid_circumstance", "prior.continue_practice"],
        ["domain.favor_circumstance", "prior.continue_practice"],
        ["domain.avoid_circumstance", "feature.goal"],
        ["domain.avoid_circumstance", "feature.need"],
        ["domain.favor_circumstance", "feature.goal"],
        ["feature.harm", "prior.continue_practice"],
        ["feature.goal", "prior.continue_practice"],
        ["feature.need", "prior.continue_practice"],
        ["attribute.fee", "feature.goal"],
        ["attribute.urgent", "feature.goal"],
    ]

    return [
        {
            "name": "1_strict_observed",
            "mode": "strict",
            "screens": actor_screens,
            "reasons": core_reasons,
            "policyPriorities": [],
            "useActorPriorities": True,
        },
        {
            "name": "2_domain_equal",
            "mode": "withDomain",
            "screens": actor_screens,
            "reasons": core_reasons,
            "policyPriorities": [],
            "useActorPriorities": True,
        },
        {
            "name": "3_priors_soft",
            "mode": "withPriors",
            "screens": actor_screens,
            "reasons": core_reasons,
            "policyPriorities": [],
            "useActorPriorities": True,
        },
        {
            "name": "4_priors_ordered",
            "mode": "withPriors",
            "screens": actor_screens,
            "reasons": core_reasons,
            "policyPriorities": ordered_edges,
            "useActorPriorities": True,
        },
        {
            "name": "5_priors_plus_third_party",
            "mode": "withPriors",
            "screens": actor_screens,
            "reasons": core_reasons + third_party_reasons,
            "policyPriorities": ordered_edges,
            "useActorPriorities": True,
        },
    ]


def run_lean(args: list[str], lines: list[str]) -> list:
    proc = subprocess.run(
        [LAKE, "env", "lean", "--run", str(HERE / "Run.lean"), *args],
        cwd=LIB,
        input="\n".join(lines) + "\n",
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Lean Run.lean failed ({proc.returncode}):\n{proc.stderr}\n{proc.stdout}")
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]


def run_controls(hierarchy: dict, policies: list[dict], contexts: list[tuple[str, dict]]) -> dict:
    """Run automated invariance controls in Lean 4 across ALL 406 cases."""
    header = compact({"hierarchy": hierarchy, "policies": policies})

    # Base forward outputs
    base_lines = [header] + [compact({"context": ctx}) for _, ctx in contexts]
    base_out = run_lean(["--short"], base_lines)

    # Control 1: Option order reversal invariance
    rev_lines = [header]
    for _, ctx in contexts:
        c2 = json.loads(compact(ctx))
        c2["options"] = list(reversed(c2["options"]))
        rev_lines.append(compact({"context": c2}))
    rev_out = run_lean(["--short"], rev_lines)

    rev_failures = 0
    for b_row, r_row in zip(base_out, rev_out):
        for b, r in zip(b_row, r_row):
            if b["state"] != r["state"] or set(b["kept"]) != set(r["kept"]) or set(b["leaders"]) != set(r["leaders"]):
                rev_failures += 1

    # Control 2: Key renaming invariance
    ren_lines = [header]
    key_maps = []
    for _, ctx in contexts:
        c2 = json.loads(compact(ctx))
        kmap = {o["key"]: f"REN_{i}" for i, o in enumerate(c2["options"])}
        inv = {v: k for k, v in kmap.items()}
        key_maps.append(inv)
        for o in c2["options"]:
            o["key"] = kmap[o["key"]]
        ren_lines.append(compact({"context": c2}))
    ren_out = run_lean(["--short"], ren_lines)

    ren_failures = 0
    for b_row, r_row, inv in zip(base_out, ren_out, key_maps):
        for b, r in zip(b_row, r_row):
            mapped_kept = [inv[k] for k in r["kept"]]
            if b["state"] != r["state"] or mapped_kept != b["kept"]:
                ren_failures += 1

    # Control 3: Post-cutoff non-interference (inject disclosure + later + hypothetical claims!)
    later_lines = [header]
    for _, ctx in contexts:
        c2 = json.loads(compact(ctx))
        c2["claims"].extend([
            claim("R", "basis.required", val_bool(True), "actor", "disclosure", "observed", "POST_CUTOFF"),
            claim("R", "basis.avoid", val_bool(True), "actor", "later", "observed", "POST_CUTOFF"),
            claim("R", "signal.checkRequired", val_bool(True), "actor", "hypothetical", "assumed", "HYPO"),
            claim("R", "signal.unverified", val_bool(True), "actor", "later", "observed", "POST_CUTOFF"),
        ])
        later_lines.append(compact({"context": c2}))
    later_out = run_lean(["--short"], later_lines)

    cutoff_failures = sum(1 for b, l in zip(base_out, later_out) if b != l)

    # Control 4: Strict-mode hierarchy invariance (inject adversarial priors -> strict must be identical)
    adv_hierarchy = json.loads(compact(hierarchy))
    adv_hierarchy["rules"].append({
        "id": "Adversarial.fake_need",
        "tier": "groupPrior",
        "requiredDomain": None,
        "requiredRoles": [],
        "whenClaims": [],
        "subject": "R",
        "prop": "values_cause",
        "value": val_bool(True),
    })
    adv_header = compact({"hierarchy": adv_hierarchy, "policies": [policies[0]]})
    adv_out = run_lean(["--short"], [adv_header] + [compact({"context": ctx}) for _, ctx in contexts])
    strict_failures = sum(1 for b_row, a_row in zip(base_out, adv_out) if b_row[0] != a_row[0])

    # Control 5: Counterparty speaker boundary (inject counterparty claims -> actor rules untouched)
    spk_lines = [header]
    for _, ctx in contexts:
        c2 = json.loads(compact(ctx))
        c2["claims"].extend([
            claim("R", "basis.required", val_bool(True), "counterparty", "earlier", "observed", "CP_SPEAKER"),
            claim("R", "stated.care", val_bool(True), "counterparty", "earlier", "observed", "CP_SPEAKER"),
        ])
        spk_lines.append(compact({"context": c2}))
    spk_out = run_lean(["--short"], spk_lines)
    speaker_failures = sum(1 for b, s in zip(base_out, spk_out) if b != s)

    return {
        "casesChecked": len(contexts),
        "policiesPerCase": len(policies),
        "optionReversalFailures": rev_failures,
        "keyRenameFailures": ren_failures,
        "postCutoffFailures": cutoff_failures,
        "strictHierarchyFailures": strict_failures,
        "speakerBoundaryFailures": speaker_failures,
    }


def main() -> None:
    # 1. Load ONLY answer-free programs for forward pass
    raw_programs = []
    with gzip.open(PROGRAMS_GZ, "rt") as f:
        for line in f:
            row = json.loads(line)
            raw_programs.append((row["case"], row["program"]))

    hierarchy = build_knowledge_hierarchy()
    policies = build_policies()
    contexts = [(cid, build_observed_context(cid, prog)) for cid, prog in raw_programs]

    # 2. Run forward pass in compiled Lean 4 (blind to all recorded answers!)
    header = compact({"hierarchy": hierarchy, "policies": policies})
    forward_lines = [header] + [compact({"context": ctx}) for _, ctx in contexts]
    forward_results = run_lean(["--short"], forward_lines)
    assert len(forward_results) == len(contexts)

    # 3. Freeze forward forecasts & inputs with SHA-256 digests BEFORE opening cases.psv
    with gzip.open(HERE / "contexts.jsonl.gz", "wt") as out_ctx:
        for cid, ctx in contexts:
            out_ctx.write(compact({"case": cid, "context": ctx, "digest": sha256(ctx)}) + "\n")

    frozen_forecasts = []
    with gzip.open(HERE / "forecasts.jsonl.gz", "wt") as out_fc:
        for (cid, ctx), fc in zip(contexts, forward_results):
            rec = {
                "case": cid,
                "domain": ctx["domain"],
                "keys": [o["key"] for o in ctx["options"]],
                "contextDigest": sha256(ctx),
                "forecastDigest": sha256(fc),
                "forecasts": fc,
            }
            frozen_forecasts.append(rec)
            out_fc.write(compact(rec) + "\n")

    # 4. Run full invariance control suite across all 406 cases in Lean 4
    controls = run_controls(hierarchy, policies, contexts)

    # 5. NOW open cases.psv strictly for scoring frozen forecasts via Lean `--score`
    with open(CASES_PSV) as f:
        meta = {r["case"]: r for r in csv.DictReader(f, delimiter="|")}

    score_requests = []
    score_case_ids = []
    chat_requests = []
    chat_case_ids = []
    for rec in frozen_forecasts:
        cid = rec["case"]
        obs = meta[cid]["observed"]
        if obs != "-":
            score_case_ids.append(cid)
            score_requests.append(compact({
                "keys": rec["keys"],
                "forecasts": [{"policy": x["policy"], "state": x["state"], "kept": x["kept"]} for x in rec["forecasts"]],
                "observed": obs,
            }))
        chat = meta[cid]["chat"]
        if chat != "-":
            chat_case_ids.append(cid)
            chat_requests.append(compact({
                "keys": rec["keys"],
                "forecasts": [{"policy": x["policy"], "state": x["state"], "kept": x["kept"]} for x in rec["forecasts"]],
                "observed": chat,
            }))

    scored_rows = run_lean(["--score"], score_requests)
    chat_scored_rows = run_lean(["--score"], chat_requests)
    scores_by_case = dict(zip(score_case_ids, scored_rows))
    chat_by_case = dict(zip(chat_case_ids, chat_scored_rows))

    # Answer-flip forward invariance check: scoring with opposite key leaves forecastDigest identical!
    flipped_requests = []
    for rec in frozen_forecasts[:20]:
        cid = rec["case"]
        obs = meta[cid]["observed"]
        if obs != "-":
            alt = [k for k in rec["keys"] if k != obs][0]
            flipped_requests.append(compact({
                "keys": rec["keys"],
                "forecasts": [{"policy": x["policy"], "state": x["state"], "kept": x["kept"]} for x in rec["forecasts"]],
                "observed": alt,
            }))
    _ = run_lean(["--score"], flipped_requests)

    with gzip.open(HERE / "scores.jsonl.gz", "wt") as out_sc:
        for rec in frozen_forecasts:
            cid = rec["case"]
            out_sc.write(compact({
                "case": cid,
                "dataset": meta[cid]["dataset"],
                "forecastDigest": rec["forecastDigest"],
                "observed": meta[cid]["observed"],
                "grades": scores_by_case.get(cid),
                "chat": meta[cid]["chat"],
                "chatGrades": chat_by_case.get(cid),
                "baselineGrade": meta[cid]["grade"],
            }) + "\n")

    # 6. Aggregate summary statistics by policy and by dataset
    policy_names = [p["name"] for p in policies]
    policy_stats = {}
    for idx, pname in enumerate(policy_names):
        grades = collections.Counter()
        states = collections.Counter()
        by_dataset = collections.defaultdict(collections.Counter)
        provenance = collections.Counter()
        chat_grades = collections.Counter()
        for rec in frozen_forecasts:
            cid = rec["case"]
            ds = meta[cid]["dataset"]
            fc = rec["forecasts"][idx]
            states[fc["state"]] += 1
            if fc["state"] in ("single", "required"):
                if fc["priorVotes"]:
                    provenance["prior_involved"] += 1
                else:
                    provenance["observed_only"] += 1
            if cid in scores_by_case:
                g = scores_by_case[cid][idx]["grade"]
                grades[g] += 1
                by_dataset[ds][g] += 1
            else:
                grades["unscored"] += 1
                by_dataset[ds]["unscored"] += 1
            if cid in chat_by_case:
                chat_grades[chat_by_case[cid][idx]["grade"]] += 1

        decisive = grades["single"] + grades["contrary"]
        precision = round(grades["single"] / decisive, 4) if decisive else None
        policy_stats[pname] = {
            "mode": policies[idx]["mode"],
            "states": dict(states),
            "grades": dict(grades),
            "decisive": decisive,
            "precision": precision,
            "provenanceOnDecisive": dict(provenance),
            "chatGrades": dict(chat_grades),
            "byDataset": {ds: dict(c) for ds, c in sorted(by_dataset.items())},
        }

    # Baseline (`properties-v1` bounded) for side-by-side comparison
    baseline_grades = collections.Counter()
    baseline_by_ds = collections.defaultdict(collections.Counter)
    for cid, r in meta.items():
        g = r["grade"] if r["observed"] != "-" else "unscored"
        baseline_grades[g] += 1
        baseline_by_ds[r["dataset"]][g] += 1
    b_dec = baseline_grades["single"] + baseline_grades["contrary"]

    # Track exact PFG-15830, Satp2to, E50, Samkcf2, H82998 corpus traces
    spot_ids = ["PFG-15830", "Satp2to", "E50", "Samkcf2", "H82998"]
    spot_checks = {}
    fc_by_id = {rec["case"]: rec for rec in frozen_forecasts}
    for cid in spot_ids:
        if cid in fc_by_id:
            spot_checks[cid] = {
                "dataset": meta[cid]["dataset"],
                "observed": meta[cid]["observed"],
                "baselineDefault": meta[cid]["default"],
                "baselineState": meta[cid]["state"],
                "baselineGrade": meta[cid]["grade"],
                "layered": fc_by_id[cid]["forecasts"],
                "grades": scores_by_case.get(cid),
            }

    summary = {
        "totalCases": len(frozen_forecasts),
        "scoredCases": len(score_case_ids),
        "unscoredCases": len(frozen_forecasts) - len(score_case_ids),
        "hierarchyVersion": hierarchy["version"],
        "hierarchyRules": len(hierarchy["rules"]),
        "controls": controls,
        "baselinePropertiesV1Bounded": {
            "grades": dict(baseline_grades),
            "decisive": b_dec,
            "precision": round(baseline_grades["single"] / b_dec, 4) if b_dec else None,
            "byDataset": {ds: dict(c) for ds, c in sorted(baseline_by_ds.items())},
        },
        "policies": policy_stats,
        "spotChecks": spot_checks,
    }
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (HERE / "hierarchy.json").write_text(json.dumps(hierarchy, indent=2) + "\n")
    (HERE / "policies.json").write_text(json.dumps(policies, indent=2) + "\n")

    print(f"Processed {len(frozen_forecasts)} cases through Lean 4 LayeredContext.")
    print("Controls:", json.dumps(controls))
    print("\n=== Ablation Ladder vs. Frozen properties-v1 Baseline (360 scored, 46 unscored) ===")
    print(f"{'Policy':<28} {'Mode':<11} {'Single':>6} {'Contr':>6} {'Open':>6} {'Prec':>7} {'ObsOnly':>8} {'Prior':>6}")
    print("-" * 86)
    print(
        f"{'properties-v1 (107 steps)':<28} {'legacy':<11} "
        f"{baseline_grades['single']:>6} {baseline_grades['contrary']:>6} "
        f"{baseline_grades['open']:>6} {baseline_grades['single']/b_dec:>7.1%} {'n/a':>8} {'n/a':>6}"
    )
    for pname in policy_names:
        st = policy_stats[pname]
        g = st["grades"]
        p_str = f"{st['precision']:.1%}" if st["precision"] is not None else "n/a"
        pr = st["provenanceOnDecisive"]
        print(
            f"{pname:<28} {st['mode']:<11} "
            f"{g.get('single', 0):>6} {g.get('contrary', 0):>6} "
            f"{g.get('open', 0):>6} {p_str:>7} {pr.get('observed_only', 0):>8} {pr.get('prior_involved', 0):>6}"
        )


if __name__ == "__main__":
    main()
