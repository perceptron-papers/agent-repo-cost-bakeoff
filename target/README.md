# ledgerlite (target repo)

A small invoicing-math library. It is the target repo for the
agent-repo-cost-bakeoff harness: it ships with four seeded bugs, and the
harness applies candidate patches to disposable copies of it.

Seeded bugs, one per issue area:

| Area | Function | Bug |
| --- | --- | --- |
| round | `round_half_up` | Uses built-in `round()` (banker's rounding); halves go to even. |
| split | `split_evenly` | Every part is `total // n`; remainder cents vanish. |
| parse | `parse_price` | Thousands separators are not stripped; prices of $1,000+ raise. |
| schedule | `add_business_days` | Adds calendar days, then pushes a weekend landing to Monday; spans crossing a weekend undercount. |

Layout:

- `ledgerlite/`: the package.
- `tabular_src/tabular/`: the vendored dependency (see `requirements.txt`).
  The harness installs it into each attempt's workdir; the package does not
  import without that step.
- `tests_visible/`: the tests an attempt runs while working, one file per area.
- `tests_heldout/`: the scoring tests, one file per area. An attempt never
  runs these; the harness runs them after the attempt to score it.
