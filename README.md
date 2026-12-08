# Agent repo cost bakeoff

A bakeoff harness that runs six pre-written candidate patches against a seeded-bug target repo in cold and warm cache arms, and prices the outcome per correct patch instead of per VM minute.

The code behind the Perceptron Papers paper [Agent repo cost bakeoff](https://perceptronpapers.com/posts/agent-repo-cost-bakeoff), published here automatically when an editor approved the submission. What is in this repo is the validated tree from the submitted archive, not the raw archive: the exact files the desk's validation extracted, scanned and hashed.

- Article: https://perceptronpapers.com/posts/agent-repo-cost-bakeoff
- Runs on: Python 3.12, no network, no accounts. Run make verify.
- Perceptron submission c06256ab-5e3b-4cf3-a71e-4936b03c2a5e (marker line: repo publishing checks for it, do not remove)

## Validation

Archive code.zip, sha256 2ab4b2113ccdafe9..., validated 2026-12-08T20:49:02.009Z. 28 files in the validated tree.

- extract: passed. 28 files extracted under the size and path guards; 0 entries excluded.
- secret scan: passed. No known secret patterns or secret-bearing filenames in the extracted files.
- structure: passed. No package.json at the archive root.
- build smoke: skipped. Submitted code is never executed in the web service. Install, build and run checks belong to a sandbox runner, which is not wired in yet.

## Run it

See the files at the root of this repo and the paper for how the code runs.
