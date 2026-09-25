"""Validate evaluation artifacts and preservation; never issue semantic acceptance."""
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit
import hashlib
import json
import sys

import mistune

from audit import audit
from reference_checks import run_checks

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(name):
    return json.loads((HERE / (name + ".json")).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    errors = []
    manifest = read("MANIFEST")
    schema = read("SCHEMA")
    inventory = json.loads((ROOT / "learning/reference/inventory/v0.6/PROBLEMS.json").read_text())
    problems = {x["id"]: x for x in inventory["problems"]}
    sources = json.loads((ROOT / "learning/reference/inventory/v0.6/SOURCES.json").read_text())
    units = {x["id"]: x for x in sources["reading_units"]}
    cards = read("PILOT-CARDS")["cards"]
    rows = read("PREPARATION")["rows"]

    def require(ok, message):
        if not ok:
            errors.append(message)

    for group in ("inputs", "artifacts", "preserved_files"):
        for record in manifest[group]:
            path = ROOT / record["path"]
            require(path.is_file() and sha(path) == record["sha256"], f"{group}: {record['path']}")
    require(read("AUDIT") == audit(), "Audit is not reproducible")
    require(read("REFERENCE-CHECKS") == run_checks(), "Reference check record differs from current execution")
    require(run_checks()["status"] == "passed", "Reference/control checks failed")
    require(len(rows) == 648 and {x["id"] for x in rows} == set(problems), "Preparation lost or duplicated inventory IDs")
    require(len(cards) == 10 and len({x["id"] for x in cards}) == 10, "Expected ten distinct cards")
    all_items = []
    for card in cards:
        require(set(schema["required_card_fields"]) <= card.keys(), f"Missing card fields: {card['id']}")
        require(card["id"] in problems, f"Unknown case: {card['id']}")
        require(card["question_origin"] in schema["question_origins"], f"Question origin: {card['id']}")
        require((card["question"] is None) == (card["question_origin"] == "no_source_question"), f"Question/null mismatch: {card['id']}")
        require(card["question"] != problems[card["id"]]["title"], f"Unreviewed title reused: {card['id']}")
        require(card["coverage_verdict"] == "unreviewed" and not card["full_record_admission"], f"Premature admission: {card['id']}")
        require(card["step_status"]["3_back_translation"] == "not_run", f"Unperformed translation claimed: {card['id']}")
        item_ids = {x["id"] for x in card["meaning_items"]}
        all_items.extend(item_ids)
        require(len(item_ids) == len(card["meaning_items"]) and len(item_ids) >= 4, f"Invalid item ledger: {card['id']}")
        for item in card["meaning_items"]:
            require(set(schema["required_item_fields"]) <= item.keys(), f"Missing item fields: {item['id']}")
            require(item["verdict"] == "unreviewed" and item["reader_anchor"] is None, f"Premature reader evidence: {item['id']}")
            require(item["origin"] in schema["origins"] and item["source_refs"], f"Missing origin/provenance: {item['id']}")
        for obligation in card["obligations"]:
            require(set(schema["required_obligation_fields"]) <= obligation.keys(), f"Missing obligation fields: {obligation['id']}")
            require(obligation["mode"] in schema["obligation_modes"], f"Unbounded obligation mode: {obligation['id']}")
            require(obligation["expected_origin"] in schema["origins"], f"Unknown expected origin: {obligation['id']}")
            require(obligation["expected_location"] == "judge_only", f"Oracle channel leak: {obligation['id']}")
            require(set(obligation["meaning_item_ids"]) <= item_ids, f"Unknown meaning dependencies: {obligation['id']}")
            require(obligation["status"] == "not_run", f"Unperformed DSL evaluation claimed: {obligation['id']}")
        for probe in card["probes"]:
            require(set(schema["required_probe_fields"]) <= probe.keys(), f"Missing probe contract: {probe['id']}")
            require(probe["origin"] == "authored_control" and probe["status"] == "not_run", f"Control misattribution: {probe['id']}")
        for sr in card["source_refs"]:
            require(sr["unit_id"] in units and units[sr["unit_id"]]["source_id"] == sr["source_id"], f"Source mismatch: {card['id']}")
    require(len(all_items) == len(set(all_items)) == 54, "Meaning item count or identity mismatch")
    cardids = {x["id"] for x in cards}
    for row in rows:
        require(row["eligibility"] == "not_admitted" and row["coverage_verdict"] == "unreviewed", f"Premature queue admission: {row['id']}")
        if row["id"] not in cardids:
            require(row["question"] is None and row["question_status"] == "needs_source_review", f"Unreviewed question released: {row['id']}")
        require(all(x["mode"] is None and x["status"] == "needs_source_review" for x in row["legacy_obligations"]), f"Automatic legacy admission: {row['id']}")
    require(sum(len(x["legacy_obligations"]) for x in rows) == 734, "Top-level or chapter-stage conclusions omitted")
    split = read("SPLIT")
    require({x["unit_id"] for x in split["units"]} == set(units) and len(split["units"]) == 76, "Source split lost units")
    require(split["clean_holdout_units"] == 0 and not any(x["clean_holdout"] for x in split["units"]), "Unjustified clean holdout claim")
    require(set(split["development_case_ids"]) == set(problems), "Existing cases reclassified as unseen")
    require(split["counts"] == dict(Counter(x["role"] for x in split["units"])), "Split count mismatch")
    comparison = read("COMPARISON")
    require(len(comparison["comparison_ids"]) == len(set(comparison["comparison_ids"])) == 20, "Comparison size/duplicates")
    require(set(comparison["comparison_ids"]) <= set(problems) and set(comparison["pilot_ids"]) == cardids, "Comparison case references")
    require(comparison["comparison_results"] is None and comparison["status"] == "specified_not_run", "Unperformed comparison claimed")
    require(schema["partial_is_pass"] is False, "Partial incorrectly passes")

    parse = mistune.create_markdown(renderer="ast", plugins=["table"])

    def walk(tokens):
        for token in tokens:
            yield token
            yield from walk(token.get("children", []))

    link_count = 0
    for rel in manifest["markdown_checked"]:
        path = ROOT / rel
        for token in walk(parse(path.read_text())):
            if token["type"] != "link":
                continue
            url = urlsplit(token["attrs"]["url"])
            if url.scheme or url.netloc:
                continue
            link_count += 1
            require((path.parent / unquote(url.path)).exists(), f"Broken link: {rel}: {url.path}")
    result = {
        "protocol_version": "1.0", "status": "passed" if not errors else "failed",
        "scope": "Artifact consistency, exact reference/checker controls, local links and preservation only.",
        "prepared_drafts": len(cards), "meaning_items": len(all_items), "preparation_records": len(rows),
        "independently_admitted": 0, "dsl_cases_evaluated": 0, "source_blind_translations": 0,
        "comparison_runs": 0, "preserved_files": len(manifest["preserved_files"]),
        "unchanged_notebooks": sum(x["path"].endswith(".ipynb") for x in manifest["preserved_files"]),
        "local_links_checked": link_count, "errors": errors,
    }
    (HERE / "CHECKS.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    outcome = verify()
    print(json.dumps(outcome, indent=2))
    sys.exit(outcome["status"] != "passed")
