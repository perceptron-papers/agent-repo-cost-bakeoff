.PHONY: verify run clean

# Full check from a fresh state: run the whole bakeoff, then audit its books.
verify:
	python3 harness/run_bakeoff.py
	python3 harness/verify.py

run:
	python3 harness/run_bakeoff.py

clean:
	rm -rf artifacts/work artifacts/dep-cache artifacts/attempts.jsonl artifacts/attempts.csv artifacts/summary.json
