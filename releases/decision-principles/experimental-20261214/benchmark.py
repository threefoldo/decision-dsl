"""Check full replay and restart on repeated coded menus with distinct source IDs."""
import argparse
import json
from pathlib import Path
import resource
import sys
import tempfile
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"pages"))
import batch_runs
import case_runs


def benchmark(n, size, cache):
    cohort = [r["request"] for r in case_runs.cases(include_new=True)]
    if len(cohort) != 122:
        raise ValueError("Changed baseline cohort")
    expected = case_runs.run(cohort)

    def source(i):
        return cohort[i % len(cohort)]["factors"]["source"]+"-repeat-"+str(i)

    def requests():
        for i in range(n):
            row = cohort[i % len(cohort)]
            yield dict(row, factors=dict(row["factors"],source=source(i)))

    for repeat in (0,1):
        count = 0
        calls = 0
        original = batch_runs.invoke

        def counting(*args):
            nonlocal calls
            calls += 1
            return original(*args)

        start = time.perf_counter()
        with patch.object(batch_runs,"invoke",counting):
            for i,row in enumerate(batch_runs.run(requests(),size=size,cache=cache)):
                reference = dict(expected[i % len(cohort)],source=source(i))
                if row["line"] != i+1 or row.get("result") != reference:
                    raise ValueError(f"Different result at {i+1}")
                count += 1
        elapsed = time.perf_counter()-start
        if count != n or calls != (0 if repeat else (n+size-1)//size):
            raise ValueError("Unexpected number of results or evaluations")
        print(json.dumps(dict(engine=batch_runs.fingerprint(),repeat=repeat,verified=count,calls=calls,
                              seconds=round(elapsed,3),chunk=size,
                              pythonPeakMiB=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),
                              childPeakMiB=round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024,1),
                              cacheMiB=round(sum(p.stat().st_size for p in cache.iterdir())/1024**2,1))), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rows",type=int,default=145200)
    p.add_argument("--size",type=int,default=2440)
    args = p.parse_args()
    if args.rows < 1 or args.size < 1:
        p.error("Positive row and batch sizes required")
    with tempfile.TemporaryDirectory() as name:
        benchmark(args.rows,args.size,Path(name))
