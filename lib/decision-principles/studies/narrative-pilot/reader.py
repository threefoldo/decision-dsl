"""Compare a separately completed source check without modifying either reading."""
import argparse
import csv
from pathlib import Path
import re

from audit import HERE, check, locations, read

FIELDS = ("first","second","completed","accessOne","accessTwo","evidence","purpose",
          "cues","stated","oneRoutes","twoRoutes")


def codebook():
    text = (HERE.parents[1]/"DecisionPrinciples/Evidence.lean").read_text()
    def names(kind):
        section = text.split(f"inductive {kind} where",1)[1].split("deriving",1)[0]
        return set(re.findall(r"\| (\w+)",section))
    return dict(cues=names("Cue"), stated=names("End"), oneRoutes=names("Route"), twoRoutes=names("Route"))


def validate(rows, sample):
    with (HERE/"reader-form.psv").open() as f:
        expected = [r["key"] for r in csv.DictReader(f,delimiter="|")]
    check(sorted(r["key"] for r in rows) == sorted(expected), "Missing, extra or repeated key")
    allowed = codebook()
    for row in rows:
        k = row["key"]
        check(set(row) == {"key",*FIELDS} and all(row.values()), k+" incomplete reading")
        if all(row[n]=="-" for n in FIELDS):
            continue
        n = int(sample[k]["lines"])
        refs = {name:locations(row[name],n) for name in FIELDS[:7]}
        check(len(refs["first"]) == len(refs["second"]) == 1 and refs["first"] <= refs["second"]
              and len(refs["completed"]) <= 1, k+" action references")
        check(set(refs["purpose"]) <= set(refs["evidence"]) and (refs["purpose"] or row["stated"]=="-")
              and (refs["evidence"] or row["cues"]=="-"), k+" evidence")
        for name, choices in allowed.items():
            codes = row[name].split(",")
            if row[name] == "-" or (name.endswith("Routes") and row[name] == "?"):
                continue
            check(len(set(codes)) == len(codes) and set(codes) <= choices, k+" "+name)


def compare(rows):
    sample = read("sample")
    validate(rows,sample)
    cases, choices, factors = map(read,["cases","choices","factors"])
    for row in rows:
        k = row["key"]
        if row["first"] == "-":
            yield k, ["pair"]
            continue
        failed = [name for name in ("first","second") if row[name] != cases[k][name]]
        if row["completed"] != choices[k]["line"]:
            failed.append("completed")
        if all(row[n]!="-" for n in ("accessOne","accessTwo")) != (cases[k]["access"]=="confirmed"):
            failed.append("access")
        failed.extend(n for n in FIELDS[5:] if set(row[n].split(",")) != set(factors[k][n].split(",")))
        yield k,failed


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reading",type=Path)
    args = p.parse_args()
    with args.reading.open() as f:
        rows = csv.DictReader(f,delimiter="|")
        check(rows.fieldnames == ["key",*FIELDS], "Unexpected columns")
        feedback = list(compare(list(rows)))
    for k,issues in feedback:
        print(k, ", ".join(issues) or "No field differences")
