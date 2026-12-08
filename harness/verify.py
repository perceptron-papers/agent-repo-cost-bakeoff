#!/usr/bin/env python3
"""Verify the bakeoff's accounting.

Reads artifacts/attempts.jsonl and artifacts/summary.json and asserts:

  1. Completeness: every candidate patch was attempted exactly once per arm,
     and the warm arm carries exactly one dependency cache-build record.
  2. Internal consistency: every attempt's compute time is the sum of its
     setup, execution, and teardown; billed figures follow the two stated
     idle treatments; no timing is negative or missing.
  3. Outcomes match the manifest's pre-registered expectations, and the
     correct-patch count per arm equals the held-out pass count.
  4. The headline figures in summary.json recompute exactly from the ledger,
     with failed attempts' costs included in every numerator.
  5. Discriminating power: at least one patch per arm passes the visible
     suite and fails the held-out suite. Without that, the held-out suite
     would prove nothing.
  6. Independent recheck: on a fresh copy of the target repo, one correct
     patch passes the held-out suite and one plausible-but-wrong patch
     fails it. The ledger is checked against reality, not just itself.

Exits nonzero on the first failed assertion.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "target"
PATCHES = ROOT / "patches"
ARTIFACTS = ROOT / "artifacts"
TOL = 0.02  # seconds; timings were rounded to 4dp per component

failures = []


def check(label, condition):
    print(("PASS " if condition else "FAIL ") + label)
    if not condition:
        failures.append(label)


def main():
    manifest = json.loads((PATCHES / "manifest.json").read_text())
    records = [json.loads(line) for line in
               (ARTIFACTS / "attempts.jsonl").read_text().splitlines() if line.strip()]
    summary = json.loads((ARTIFACTS / "summary.json").read_text())
    attempts = [r for r in records if r["kind"] == "attempt"]

    # 1. Completeness
    for arm in ("cold", "warm"):
        arm_patches = sorted(r["patch"] for r in attempts if r["arm"] == arm)
        check(f"{arm}: every patch attempted exactly once",
              arm_patches == sorted(p["file"] for p in manifest["patches"]))
    cache_builds = [r for r in records if r["kind"] == "cache_build"]
    check("exactly one cache-build record, in the warm arm",
          len(cache_builds) == 1 and cache_builds[0]["arm"] == "warm")

    # 2. Internal consistency
    required = ("setup_s", "execution_s", "idle_actual_s", "idle_simulated_s",
                "teardown_s", "compute_s", "billed_pause_s", "billed_wall_s")
    consistent = True
    for r in attempts:
        if any(not isinstance(r.get(k), (int, float)) or r[k] < 0 for k in required):
            consistent = False
        if abs(r["compute_s"] - (r["setup_s"] + r["execution_s"] + r["teardown_s"])) > TOL:
            consistent = False
        if abs(r["billed_pause_s"] - r["compute_s"]) > TOL:
            consistent = False
        if abs(r["billed_wall_s"] - (r["compute_s"] + r["idle_simulated_s"])) > TOL:
            consistent = False
    check("every attempt: components sum to compute; billed figures follow the idle treatments",
          consistent)

    # 3. Outcomes vs manifest, correct counts
    expected = {p["file"]: p for p in manifest["patches"]}
    outcomes_ok = all(
        r["visible_pass"] == (expected[r["patch"]]["expected_visible"] == "pass")
        and r["heldout_pass"] == (expected[r["patch"]]["expected_heldout"] == "pass")
        and r["correct"] == r["heldout_pass"]
        for r in attempts
    )
    check("every outcome matches the manifest's pre-registered expectation", outcomes_ok)
    expected_correct = sum(1 for p in manifest["patches"]
                           if p["expected_heldout"] == "pass")
    for arm in ("cold", "warm"):
        correct = sum(1 for r in attempts if r["arm"] == arm and r["correct"])
        check(f"{arm}: correct-patch count is {expected_correct}", correct == expected_correct)

    # 4. Headline figures recompute from the ledger
    figures_ok = True
    for arm in ("cold", "warm"):
        arm_records = [r for r in records if r["arm"] == arm]
        total = sum(r["compute_s"] for r in arm_records)
        correct = sum(1 for r in arm_records
                      if r["kind"] == "attempt" and r["correct"])
        s = summary["arms"][arm]
        if abs(s["total_compute_s"] - total) > TOL * len(arm_records):
            figures_ok = False
        if abs(s["cost_per_correct_compute_s"] - total / correct) > 0.01:
            figures_ok = False
    check("summary figures recompute from the ledger, failures included", figures_ok)

    # 5. Discriminating power
    for arm in ("cold", "warm"):
        check(f"{arm}: at least one patch passes visible and fails held out",
              any(r["arm"] == arm and r["visible_pass"] and not r["heldout_pass"]
                  for r in attempts))

    # 6. Independent recheck on a fresh copy
    def recheck(patch_file, area):
        workdir = Path(tempfile.mkdtemp(prefix="recheck-"))
        try:
            for name in ("ledgerlite", "tests_visible", "tests_heldout"):
                shutil.copytree(TARGET / name, workdir / name)
            shutil.copytree(TARGET / "tabular_src" / "tabular", workdir / "tabular")
            subprocess.run([sys.executable, "-m", "compileall", "-q",
                            str(workdir / "tabular")],
                           cwd=workdir, capture_output=True, timeout=120)
            applied = subprocess.run(
                ["patch", "-p1", "--no-backup-if-mismatch", "-s",
                 "-i", str(PATCHES / patch_file)],
                cwd=workdir, capture_output=True, timeout=60)
            if applied.returncode != 0:
                return None
            proc = subprocess.run(
                [sys.executable, "-m", "unittest", "discover",
                 "-s", "tests_heldout", "-p", f"test_{area}.py"],
                cwd=workdir, capture_output=True, timeout=120)
            return proc.returncode == 0
        finally:
            shutil.rmtree(workdir, ignore_errors=True)

    check("recheck: patch-split-correct passes held out on a fresh copy",
          recheck("patch-split-correct.diff", "split") is True)
    check("recheck: patch-parse-plausible fails held out on a fresh copy",
          recheck("patch-parse-plausible.diff", "parse") is False)

    if failures:
        print(f"\n{len(failures)} assertion(s) failed")
        sys.exit(1)
    print("\nAll accounting assertions passed.")


if __name__ == "__main__":
    main()
