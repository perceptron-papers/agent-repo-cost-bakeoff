# Results: agent-repo-cost-bakeoff

Run ID: local-2026-12-07-01
Date: 2026-12-07
Environment: local VM, 4 CPUs, Python 3.12.3, `patch(1)`, no network, no external services.

## Local fixture (measured)

The harness ran 12 attempts: six candidate patches in each of two cache
arms, against fresh copies of the target repo. Every attempt's outcome
matched the expectation pre-registered in `patches/manifest.json`, and
`make verify` passed all 12 of its accounting assertions, including a fresh
copy of the whole project copied to a clean directory and verified there.

### Attempts

Times are seconds of local compute. Idle is excluded from compute and
accounted separately (300.0s simulated per attempt, 0.2s actually slept).

| Arm | Patch | Setup | Exec | Teardown | Compute | Visible | Held out |
| --- | --- | ---: | ---: | ---: | ---: | :---: | :---: |
| cold | patch-round-correct | 0.103 | 0.401 | 0.004 | 0.507 | pass | **pass** |
| cold | patch-round-plausible | 0.179 | 0.409 | 0.002 | 0.589 | pass | fail |
| cold | patch-split-correct | 0.117 | 0.383 | 0.002 | 0.501 | pass | **pass** |
| cold | patch-split-plausible | 0.102 | 0.402 | 0.002 | 0.507 | pass | fail |
| cold | patch-schedule-correct | 0.119 | 0.464 | 0.002 | 0.585 | pass | **pass** |
| cold | patch-parse-plausible | 0.213 | 0.475 | 0.002 | 0.690 | pass | fail |
| warm | (dependency cache build) | 0.144 | 0.000 | 0.000 | 0.144 | n/a | n/a |
| warm | patch-round-correct | 0.007 | 0.354 | 0.002 | 0.362 | pass | **pass** |
| warm | patch-round-plausible | 0.004 | 0.398 | 0.004 | 0.406 | pass | fail |
| warm | patch-split-correct | 0.011 | 0.306 | 0.001 | 0.319 | pass | **pass** |
| warm | patch-split-plausible | 0.061 | 0.317 | 0.002 | 0.380 | pass | fail |
| warm | patch-schedule-correct | 0.005 | 0.212 | 0.002 | 0.219 | pass | **pass** |
| warm | patch-parse-plausible | 0.005 | 0.367 | 0.002 | 0.374 | pass | fail |

Why the three plausible patches fail held out (pre-registered, confirmed):

- `patch-round-plausible` uses `floor(x + 0.5)`, which rounds negative
  halves toward zero: -2.5 becomes -2, held out requires -3.
- `patch-split-plausible` rounds the exact share for every part, so
  `split_evenly(100, 3)` returns parts summing to 99. The visible suite
  never checks the sum; the held-out suite does.
- `patch-parse-plausible` converts through binary float, so $0.29 becomes
  28 cents and $19.99 becomes 1998. No correct candidate for the parse
  issue exists in the set.

### Cost per correct patch (local compute seconds, measured)

Correctness denominator: 3 held-out passes per arm, out of 6 attempts.
Failed attempts' costs are included in every numerator.

| Arm | Total compute (s) | Correct | Cost per correct patch | Cost per visible pass (for contrast) |
| --- | ---: | ---: | ---: | ---: |
| cold | 3.380 | 3 | **1.127s** | 0.563s |
| warm | 2.205 | 3 | **0.735s** | 0.367s |

The warm total includes the 0.144s dependency cache build. The visible
suites pass 6 of 6 patches in both arms, so pricing by the visible view
understates the cost of a correct patch by exactly 2x in both arms.

### Failures during the recorded run

None. Every attempt applied cleanly, every outcome matched the manifest,
and the verifier's independent recheck on a fresh copy reproduced one
held-out pass (patch-split-correct) and one held-out failure
(patch-parse-plausible).

## Hosted observed

Not observed. No hosted run has been made: no sandbox or VM provider ran
these attempts, and no provider bill exists. The hosted adapter, when it
runs, must use the same patches, the same held-out suites, and the same
accounting, and must report the provider's actual idle treatment from its
own billing records.

## Operator reported

None. No operator figures were used anywhere in this record.

## Rate-card model (modeled, not measured)

Applying a stated rate-card rate of **$0.002 per billed VM minute** to the
billed seconds from the local run:

| Arm | Idle paused: USD per correct patch | Idle billed: USD per correct patch |
| --- | ---: | ---: |
| cold | $0.000038 | $0.020038 |
| warm | $0.000024 | $0.020024 |

Under idle-paused billing, the warm cache saves about a third, matching
the compute figures. Under idle-billed pricing, the six 300-second idle
gaps contribute 1,800 of the roughly 1,803 billed seconds per arm, the
cache's saving rounds to nothing, and a correct patch costs $0.0200
modeled in both arms. Which idle treatment a provider applies moves the
price of a correct patch by three orders of magnitude; the cache, and the
patch execution itself, are rounding errors next to it.
