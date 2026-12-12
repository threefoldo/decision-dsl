"""Check an explicit trait-to-choice hypothesis on the existing CaSiNo dialogue split."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
SOURCE = "4f2c4560a0070906ed018c3f0766e35f8f8f31b36274ebf35b608621915744ab"


def observations(records):
    for record in records:
        info = record["participant_info"]
        ranks = [actor["value2issue"] for actor in info.values()]
        a, b = ranks
        if a["High"] != b["Low"] or b["High"] != a["Low"]:
            continue
        offer = next((t for t in record["chat_logs"] if t["text"] == "Submit-Deal"), None)
        if offer is None:
            continue
        score = Fraction(str(info[offer["id"]]["personality"]["big-five"]["agreeableness"]))
        payload = offer["task_data"]
        own, other = payload["issue2youget"], payload["issue2theyget"]
        if any(int(own[k])+int(other[k]) != 3 or min(int(own[k]),int(other[k])) < 0 for k in a.values()):
            continue
        partner_extra = int(other[a["Medium"]]) > int(own[a["Medium"]])
        yield record["dialogue_id"], score, "give" if partner_extra else "keep"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("casino", type=Path)
    args = parser.parse_args()
    data = args.casino.read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCE:
        raise ValueError("Unexpected CaSiNo release")
    run = subprocess.run(["lake","env","lean","--run","studies/foundations/TraitBridge.lean"],
                         cwd=HERE.parents[1],check=True,capture_output=True,text=True)
    decisions = {Fraction(int(k),2): v for k,v in (l.split() for l in run.stdout.splitlines())}
    observations_by_id = list(observations(json.loads(data)))
    dev = Counter(actual for i, _, actual in observations_by_id if i < 150)
    baseline = max(dev, key=dev.get)
    groups, performance = {}, Counter()
    for i, score, actual in observations_by_id:
        if i < 150:
            continue
        prediction = decisions[score]
        groups.setdefault(prediction, Counter())[actual] += 1
        performance["baseline correct"] += actual == baseline
        if prediction == "tie":
            performance["trait abstained"] += 1
        else:
            performance["trait correct" if prediction == actual else "trait wrong"] += 1
            performance["baseline correct on decisive trait rows"] += actual == baseline
    print(json.dumps(dict(development=dev, baseline=baseline, check_by_prediction=groups, check=performance),indent=2))


if __name__ == "__main__":
    main()
