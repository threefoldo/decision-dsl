"""Package source annotations and audit a release. No graph construction or inference."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

if __package__:
    from .corpus import originals
    from .record import (
        SCHEMA,
        fields,
        fingerprint,
        occurrences,
        read,
        require,
        require_reviewed,
        sha,
        validate,
    )
else:
    from corpus import originals
    from record import (
        SCHEMA,
        fields,
        fingerprint,
        occurrences,
        read,
        require,
        require_reviewed,
        sha,
        validate,
    )

HERE = Path(__file__).resolve().parent
VERSION = HERE / "v1"
# Read only the old source inventories and recorded reader disagreements.
PILOT = HERE.parents[1] / "lib/decision-principles/studies/narrative-graph-v2-1"


def pack(frame, draft, text):
    """Compute digests at the source. Never fill in, discard or reinterpret a claim."""
    fields(frame, "episode source actor reporter window menu")
    fields(draft, "claims")
    require(isinstance(draft["claims"], list), "expected a list of claims")
    claims = []
    for c in draft["claims"]:
        fields(c, "time field subject values span")
        span = c["span"]
        require(
            isinstance(span, list)
            and len(span) == 2
            and all(type(x) is int for x in span)
            and 0 <= span[0] < span[1] <= len(text),
            "span outside original",
        )
        claims.append(dict(c, sha256=sha(text[span[0] : span[1]])))
    row = dict(frame, schema=SCHEMA, sourceSha256=sha(text), claims=claims)
    validate(row)
    return row


def check_text(row, text):
    validate(row)
    require(sha(text) == row["sourceSha256"], "original text changed")
    for claim in row["claims"]:
        a, b = claim["span"]
        require(
            b <= len(text) and sha(text[a:b]) == claim["sha256"], "claim span does not match the original"
        )


def audit(rows, register, texts=None, complete=False):
    ids = [r["episode"] for r in rows]
    require(len(set(ids)) == len(ids), "duplicate episode in input")
    if complete:
        require(set(ids) == set(register["records"]), "release roster changed")
    for row in rows:
        if texts is not None:
            check_text(row, texts[row["source"]])
        require_reviewed(row, register)
    return dict(
        release=register["version"],
        episodes=len(rows),
        sources=len({r["source"] for r in rows}),
        claims=sum(len(r["claims"]) for r in rows),
        events=sum(len(occurrences(r)) for r in rows),
        originalsChecked=texts is not None,
    )


def historical_rows(name):
    with (PILOT / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="|"))


def queue():
    """Discrepancies need source review. A model majority cannot decide them."""
    result = {}
    for form, group in read(PILOT / "reading_checks.json").items():
        counts, access = Counter(), set()
        extra = 0
        for audit in group.values():
            for key, row in audit["episodes"].items():
                if "failure" in row:
                    counts["invalid"] += 1
                    continue
                if row["missingEvents"] or row["unexpectedEvents"]:
                    counts["eventMismatch"] += 1
                elif row["added"] or row["omitted"]:
                    counts["otherFactMismatch"] += 1
                else:
                    counts["alignedOnComparedFields"] += 1
                if any(x[0] in ("blocked", "feasible") for x in row["added"]):
                    access.add(key)
                    extra += 1
        result[form] = dict(
            readings=sum(counts.values()),
            categories=counts,
            addedAccessReadings=extra,
            accessReview=sorted(access),
        )
    return result


def source_job(key):
    """A maintenance packet, never a prompt for an independent source extraction."""
    matches = [r for r in historical_rows("stories.psv") if r["episode"] == key]
    require(len(matches) == 1, "unknown primary episode")
    pins = [r for f in ("events.psv", "support.psv") for r in historical_rows(f) if r["episode"] == key]
    findings = {}
    for form, group in read(PILOT / "reading_checks.json").items():
        findings[form] = {}
        for model, audit in group.items():
            x = audit["episodes"][key]
            names = ("failure", "added", "omitted", "missingEvents", "unexpectedEvents")
            findings[form][model] = {k: x[k] for k in names if k in x}
    return dict(
        job="audit source coding",
        reference=matches[0],
        ranges=pins,
        disagreements=findings,
        output="a regression test or a separate candidate for source review",
        fixed=["actor", "window", "menu", "inventory", "source version"],
    )


def raw(args, keys):
    if args.text:
        require(len(keys) == 1, "--text applies to one original only")
        return {next(iter(keys)): args.text.read_bytes().decode("utf-8")}
    if args.corpus:
        texts = dict(originals(args.corpus, keys))
        require(set(texts) == keys, "missing original in corpus")
        return texts
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--queue", action="store_true")
    mode.add_argument("--source-job")
    mode.add_argument("--pack", type=Path, metavar="DRAFT")
    mode.add_argument("--inspect", type=Path, metavar="CANDIDATE")
    mode.add_argument("--check", type=Path, metavar="RECORD")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--text", type=Path)
    source.add_argument("--corpus", type=Path)
    p.add_argument("--frame", type=Path)
    p.add_argument("--version", type=Path, default=VERSION, help="directory with review.json and records/")
    args = p.parse_args()
    try:
        require(bool(args.pack) == bool(args.frame), "use --pack and --frame together")
        if args.queue or args.source_job:
            require(not (args.corpus or args.text), "maintenance packets use saved discrepancies")
            result = queue() if args.queue else source_job(args.source_job)
        elif args.pack or args.inspect:
            row = read(args.frame or args.inspect)
            texts = raw(args, {row["source"]})
            require(texts is not None, "raw text required for a new extraction")
            text = texts[row["source"]]
            if args.pack:
                result = pack(row, read(args.pack), text)
            else:
                check_text(row, text)
                result = dict(
                    episode=row["episode"],
                    recordSha256=fingerprint(row),
                    events=occurrences(row),
                    status="awaiting source review",
                )
        else:
            paths = [args.check] if args.check else sorted((args.version / "records").glob("*.json"))
            rows = list(map(read, paths))
            require(rows, "empty source release")
            result = audit(
                rows,
                read(args.version / "review.json"),
                raw(args, {r["source"] for r in rows}),
                complete=not args.check,
            )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (KeyError, ValueError, TypeError, OSError) as error:
        p.error(str(error))


if __name__ == "__main__":
    main()
