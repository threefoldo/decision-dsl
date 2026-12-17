# Experimental DecisionDSL engine · 14 December 2026 UTC

This [source snapshot](experimental-20261214.tar.gz) preserves the working Lean engine used in the [three-source pilot](../../../lib/decision-principles/studies/narrative-pilot/README.md). It leaves the [1.7.0 release](../decision-principles-1.7.0.tar.gz) intact. The package still declares 1.7.0. Identify this experiment by its [archive checksum](experimental-20261214.tar.gz.sha256) or [38 source hashes](sources.sha256).

The archive contains the pinned Lake configuration, shared Lean sources, CaseTrace, the JSONL adapters and the two Standards drivers. It excludes study data, raw narratives, model weights and build products. The example obtains an existing structured request from the checkout before switching to the extracted engine.

```sh
engine=releases/decision-principles/experimental-20261214
python3 "$engine/snapshot.py"
(cd "$engine" && sha256sum --check experimental-20261214.tar.gz.sha256)
dest="$(mktemp -d)"
tar -xzf "$engine/experimental-20261214.tar.gz" -C "$dest"
python3 pages/case_runs.py 78836 --input > "$dest/request.jsonl"
(cd "$dest/lib/decision-principles" && lake build)
(cd "$dest" && python3 pages/batch_runs.py < request.jsonl)
```

## Resuming coded runs

Use Python 3.10 or later with the pinned Lean toolchain. The [batch runner](../../../pages/batch_runs.py) takes one structured request per line. Default full mode uses the ordinary CaseTrace request with two options and an optional third test. For the two-action goal comparison, use `--mode forward` with factors alone or `--mode score` with factors and a separately supplied observed key. These two modes reject interaction and pressure inputs because the narrower comparison does not test them.

```sh
work="$(mktemp -d)"
python3 pages/case_runs.py --input > "$work/requests.jsonl"
python3 pages/batch_runs.py --size 50 --cache "$work/cache" < "$work/requests.jsonl" > "$work/results.jsonl"
python3 pages/test_batch_runs.py
```

Rerun the same command after an interruption and replace the output file. The runner emits all results in input order, including those read from complete matching checkpoints. Line numbers start at one and repeated source IDs are allowed. Each line contains either a result or an error. Rejected input gives exit code 2 after processing the rest. A failed build, unexpected Lean failure or changed output order stops the run. Fix rejected inputs and rerun. Keep local checkpoints with the study data. They contain outputs and source identifiers.

Checkpoints are optional. A changed request, mode, Lean source, adapter or pinned build configuration changes the lookup key. Each completed chunk is written atomically. An unreadable checksum forces recomputation. Repeated invalid enum values can require extra Lean starts. Use the ordinary uncached study replay for independent verification.

## Load test

The [local measurement](benchmark.jsonl) cycles through 122 existing coded requests with distinct source locators. The runner checks each result against the original driver. On this machine 145,200 rows in 60 batches of up to 2,440 took 141.4 seconds with empty checkpoints and 8.0 seconds on restart. A [second full run](benchmark-repeat.jsonl) took 143.6 seconds and 9.4 seconds respectively. Each cache occupied 488.5 MiB. Peak process usage was about 186 MiB for Python and 784–786 MiB for child processes. The second pass invoked no case evaluations. Both passes check the library build.

This measures small structured cases on a built engine. It excludes source review, translation, larger menus, the separate Standards driver and site generation. Sparse interaction features can raise the cost of exploring possible completions. The [benchmark](benchmark.py) uses the original checkout for the 122 inputs and the Linux memory reporting convention.

```sh
python3 releases/decision-principles/experimental-20261214/benchmark.py
```
