#!/usr/bin/env python3
"""Verify unchanged source samples and replay them without contacting an LLM."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import nbformat
from nbclient import NotebookClient
from jupyter_client.kernelspec import KernelSpecManager


def main():
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "extraction-manifest.json").read_text())
    for entry in manifest["files"]:
        path = root / entry["path"]
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != entry["sha256"]:
            raise SystemExit(f"Extracted source changed: {entry['path']}")
    print(f"PASS: {len(manifest['files'])} extraction hashes", flush=True)

    for command in ("racket", "raco"):
        if not shutil.which(command):
            raise SystemExit(f"Missing {command}; install Racket (verified with 9.2).")
    if "racket" not in KernelSpecManager().find_kernel_specs():
        raise SystemExit("Missing Racket kernel; run raco iracket install.")

    # Copy only manifest-listed files: no dependence on the parent research repo.
    with tempfile.TemporaryDirectory(prefix="decision-dsl-demo-") as temporary:
        work = Path(temporary)
        for entry in manifest["files"]:
            destination = work / entry["path"]
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / entry["path"], destination)

        env = dict(os.environ, SOLVEIT_OFFLINE="1")
        subprocess.run(
            [sys.executable, "framework/orchestrator/gate_eval.py", "--selftest"],
            cwd=work, env=env, check=True,
        )
        subprocess.run(
            ["raco", "test", "learning/notebooks/decision-dsl/solveit.rkt"],
            cwd=work, env=env, check=True,
        )

        for entry in manifest["files"]:
            if not entry["path"].endswith(".ipynb"):
                continue
            path = work / entry["path"]
            notebook = nbformat.read(path, as_version=4)
            nbformat.validate(notebook)
            for cell in notebook.cells:
                if cell.cell_type == "code":
                    cell.outputs = []
                    cell.execution_count = None
            NotebookClient(
                notebook, kernel_name="racket", timeout=120, allow_errors=False,
                resources={"metadata": {"path": str(path.parent)}},
            ).execute(env=env)
            if path.name.startswith("1235_"):
                # The editable override must still reject the recorded losses.
                last_code = [c for c in notebook.cells if c.cell_type == "code"][-1]
                output = "".join(o.get("text", "") for o in last_code.outputs)
                if "rejected" not in output:
                    raise SystemExit("Expected case 1235 override to remain rejected.")
            print(f"PASS: fresh offline execution of {path.name}", flush=True)
    print("PASS: extraction verification complete; original files unchanged.")


if __name__ == "__main__":
    main()
