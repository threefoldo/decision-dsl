#!/usr/bin/env python3
"""Python bridge to the compiled Lean 4 `survey-reversal-v1` native verifier."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
from typing import Any

HERE = Path(__file__).resolve().parent
LIB_DIR = HERE.parents[1]
NATIVE_BIN = LIB_DIR / ".lake/build/bin/survey-reversal-v1"
KB_PATH = HERE / "world_kb.json"
DERIVED_RULES_PATH = HERE / "derived_rules.json"


def find_lake() -> str:
    lake = shutil.which("lake") or str(Path.home() / ".elan/bin/lake")
    if not Path(lake).is_file():
        raise RuntimeError(f"Lean lake binary not found at {lake}")
    return lake


def ensure_binary() -> Path:
    if NATIVE_BIN.is_file():
        return NATIVE_BIN
    lake = find_lake()
    proc = subprocess.run(
        [lake, "build", "survey-reversal-v1"],
        cwd=LIB_DIR,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"lake build survey-reversal-v1 failed:\n{proc.stdout}\n{proc.stderr}")
    return NATIVE_BIN


def _call_lean(flag: str, payload: Any | None = None) -> dict[str, Any] | list[Any]:
    bin_path = ensure_binary()
    stdin_text = "" if payload is None else json.dumps(payload, ensure_ascii=False)
    proc = subprocess.run(
        [str(bin_path), flag],
        cwd=LIB_DIR,
        input=stdin_text,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"survey-reversal-v1 {flag} failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
    return json.loads(proc.stdout)


def get_core_rules() -> list[dict[str, Any]]:
    res = _call_lean("--core-rules")
    assert isinstance(res, list)
    return res


def verify_kb(kb: list[dict[str, Any]]) -> dict[str, Any]:
    res = _call_lean("--verify-kb", kb)
    assert isinstance(res, dict)
    return res


def verify_derived_rule(rule: dict[str, Any]) -> dict[str, Any]:
    res = _call_lean("--verify-derived-rule", rule)
    assert isinstance(res, dict)
    return res


def eval_case(
    world_kb: list[dict[str, Any]],
    case_data: dict[str, Any],
    derived_rules: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    req = {
        "worldKB": world_kb,
        "derivedRules": derived_rules or [],
        "caseData": case_data,
    }
    res = _call_lean("--eval", req)
    assert isinstance(res, dict)
    return res


def load_kb(path: Path = KB_PATH) -> list[dict[str, Any]]:
    return json.loads(path.read_text())


def save_kb(kb: list[dict[str, Any]], path: Path = KB_PATH) -> None:
    check = verify_kb(kb)
    if not check.get("ok"):
        raise ValueError(f"Refusing to save invalid KB: {check}")
    path.write_text(json.dumps(kb, indent=2) + "\n")


def load_derived_rules(path: Path = DERIVED_RULES_PATH) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    return json.loads(path.read_text())


def save_derived_rules(entries: list[dict[str, Any]], path: Path = DERIVED_RULES_PATH) -> None:
    path.write_text(json.dumps(entries, indent=2) + "\n")
