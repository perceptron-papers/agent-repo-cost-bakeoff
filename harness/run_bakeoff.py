#!/usr/bin/env python3
"""Run the agent-repo-cost-bakeoff.

For each cache arm (cold, warm) and each candidate patch in
patches/manifest.json, one attempt:

  setup     copy the target repo into a fresh workdir; install the vendored
            dependency (cold: copy source + byte-compile; warm: restore the
            byte-compiled snapshot from the harness cache)
  idle      a realistic gap between setup and execution. The gap is
            simulated: the harness records IDLE_SIMULATED_S seconds of idle
            for billing models but only actually sleeps IDLE_ACTUAL_S, so a
            full run takes seconds, not an afternoon. Both numbers are in
            every record.
  execute   apply the patch, run the attempt's visible tests, then run the
            held-out tests (scoring only; the attempt never sees them)
  teardown  delete the workdir

Costs are measured local compute seconds. USD figures apply a stated
rate-card rate to billed seconds under two idle treatments and are labeled
modeled wherever they appear. The headline metric is cost per correct patch:
total cost of every attempt in the arm, failures included, divided by the
number of patches that pass the held-out suite.

Writes artifacts/attempts.jsonl, artifacts/attempts.csv, artifacts/summary.json.
Exits nonzero if any attempt's outcome disagrees with the manifest's
pre-registered expectation.
"""

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "target"
PATCHES = ROOT / "patches"
ARTIFACTS = ROOT / "artifacts"
CACHE_DIR = ARTIFACTS / "dep-cache"
WORK_ROOT = ARTIFACTS / "work"

IDLE_SIMULATED_S = 300.0  # a 5-minute agent think/queue gap, accounted not slept
IDLE_ACTUAL_S = 0.2
RATE_USD_PER_MIN = 0.002  # rate-card model rate: $0.002 per billed VM minute
ARMS = ("cold", "warm")


def timed(fn):
    start = time.perf_counter()
    result = fn()
    return result, time.perf_counter() - start


def run_cmd(argv, cwd, timeout=120):
    proc = subprocess.run(
        argv, cwd=cwd, capture_output=True, text=True, timeout=timeout
    )
    return proc.returncode == 0


def copy_target(workdir):
    for name in ("ledgerlite", "tests_visible", "tests_heldout"):
        shutil.copytree(TARGET / name, workdir / name)
    for name in ("requirements.txt", "README.md"):
        shutil.copy2(TARGET / name, workdir / name)


def install_cold(workdir):
    shutil.copytree(TARGET / "tabular_src" / "tabular", workdir / "tabular")
    ok = run_cmd(
        [sys.executable, "-m", "compileall", "-q", str(workdir / "tabular")],
        cwd=workdir,
    )
    if not ok:
        raise RuntimeError("cold install: compileall failed")


def install_warm(workdir):
    shutil.copytree(CACHE_DIR / "tabular", workdir / "tabular")


def build_cache():
    """Byte-compile the dependency once; the warm arm restores this snapshot.

    The build is a real cost of the warm strategy, so it is timed and
    recorded as its own ledger record in the warm arm.
    """
    if CACHE_DIR.exists():
        shutil.rmtree(CACHE_DIR)
    CACHE_DIR.mkdir(parents=True)
    shutil.copytree(TARGET / "tabular_src" / "tabular", CACHE_DIR / "tabular")
    ok = run_cmd(
        [sys.executable, "-m", "compileall", "-q", str(CACHE_DIR / "tabular")],
        cwd=CACHE_DIR,
    )
    if not ok:
        raise RuntimeError("cache build: compileall failed")


def run_tests(workdir, suite, area):
    return run_cmd(
        [sys.executable, "-m", "unittest", "discover", "-s", suite,
         "-p", f"test_{area}.py"],
        cwd=workdir,
    )


def do_attempt(arm, patch_entry):
    workdir = Path(tempfile.mkdtemp(prefix="attempt-", dir=WORK_ROOT))
    try:
        def setup():
            copy_target(workdir)
            (install_cold if arm == "cold" else install_warm)(workdir)
        _, setup_s = timed(setup)

        idle_start = time.perf_counter()
        time.sleep(IDLE_ACTUAL_S)
        idle_actual_s = time.perf_counter() - idle_start

        def execute():
            applied = run_cmd(
                ["patch", "-p1", "--no-backup-if-mismatch", "-s",
                 "-i", str(PATCHES / patch_entry["file"])],
                cwd=workdir,
            )
            if not applied:
                raise RuntimeError(f"patch did not apply: {patch_entry['file']}")
            visible = run_tests(workdir, "tests_visible", patch_entry["area"])
            heldout = run_tests(workdir, "tests_heldout", patch_entry["area"])
            return visible, heldout
        (visible_pass, heldout_pass), exec_s = timed(execute)
    finally:
        _, teardown_s = timed(lambda: shutil.rmtree(workdir, ignore_errors=True))

    compute_s = setup_s + exec_s + teardown_s
    return {
        "kind": "attempt",
        "arm": arm,
        "patch": patch_entry["file"],
        "area": patch_entry["area"],
        "patch_kind": patch_entry["kind"],
        "setup_s": round(setup_s, 4),
        "execution_s": round(exec_s, 4),
        "idle_actual_s": round(idle_actual_s, 4),
        "idle_simulated_s": IDLE_SIMULATED_S,
        "teardown_s": round(teardown_s, 4),
        "compute_s": round(compute_s, 4),
        "billed_pause_s": round(compute_s, 4),
        "billed_wall_s": round(compute_s + IDLE_SIMULATED_S, 4),
        "visible_pass": visible_pass,
        "heldout_pass": heldout_pass,
        "correct": heldout_pass,
    }


def summarize(records):
    summary = {"rate_usd_per_min_modeled": RATE_USD_PER_MIN, "arms": {}}
    for arm in ARMS:
        arm_records = [r for r in records if r["arm"] == arm]
        attempts = [r for r in arm_records if r["kind"] == "attempt"]
        compute_total = sum(r["compute_s"] for r in arm_records)
        billed_pause = sum(r["billed_pause_s"] for r in arm_records)
        billed_wall = sum(r["billed_wall_s"] for r in arm_records)
        correct = sum(1 for r in attempts if r["correct"])
        visible_passes = sum(1 for r in attempts if r["visible_pass"])
        def per_correct(seconds):
            return round(seconds / correct, 4) if correct else None
        def usd(seconds):
            return round(seconds / 60.0 * RATE_USD_PER_MIN, 6)
        summary["arms"][arm] = {
            "attempts": len(attempts),
            "visible_passes": visible_passes,
            "correct_patches": correct,
            "total_compute_s": round(compute_total, 4),
            "cost_per_correct_compute_s": per_correct(compute_total),
            "cost_per_visible_pass_compute_s": (
                round(compute_total / visible_passes, 4) if visible_passes else None
            ),
            "modeled_usd_per_correct_idle_paused": (
                round(usd(billed_pause) / correct, 6) if correct else None
            ),
            "modeled_usd_per_correct_idle_billed": (
                round(usd(billed_wall) / correct, 6) if correct else None
            ),
        }
    return summary


def main():
    ARTIFACTS.mkdir(exist_ok=True)
    WORK_ROOT.mkdir(exist_ok=True)
    manifest = json.loads((PATCHES / "manifest.json").read_text())
    records = []

    for arm in ARMS:
        if arm == "warm":
            _, cache_s = timed(build_cache)
            records.append({
                "kind": "cache_build", "arm": "warm", "patch": "(dependency cache)",
                "area": "-", "patch_kind": "infrastructure",
                "setup_s": round(cache_s, 4), "execution_s": 0.0,
                "idle_actual_s": 0.0, "idle_simulated_s": 0.0, "teardown_s": 0.0,
                "compute_s": round(cache_s, 4), "billed_pause_s": round(cache_s, 4),
                "billed_wall_s": round(cache_s, 4),
                "visible_pass": None, "heldout_pass": None, "correct": False,
            })
        for entry in manifest["patches"]:
            record = do_attempt(arm, entry)
            expected_v = entry["expected_visible"] == "pass"
            expected_h = entry["expected_heldout"] == "pass"
            if record["visible_pass"] != expected_v or record["heldout_pass"] != expected_h:
                raise SystemExit(
                    f"outcome disagrees with manifest for {arm}/{entry['file']}: "
                    f"visible={record['visible_pass']} heldout={record['heldout_pass']}, "
                    f"expected visible={expected_v} heldout={expected_h}"
                )
            records.append(record)

    with open(ARTIFACTS / "attempts.jsonl", "w") as fh:
        for record in records:
            fh.write(json.dumps(record, sort_keys=True) + "\n")
    with open(ARTIFACTS / "attempts.csv", "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)
    summary = summarize(records)
    (ARTIFACTS / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
