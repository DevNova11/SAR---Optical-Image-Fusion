# The test run

The 7 test sites were scored once, on 1 and 2 December 2026, with the 14 jobs fixed in
[`../docs/final_protocol.md`](../docs/final_protocol.md). They must not be scored again: a second look would make them
a second validation set. The verdicts are in [`../docs/claims.md`](../docs/claims.md), section P.

| Files | Contents |
|---|---|
| `eval_P5_*`, `classifier_benchmark_P5_*`, `change_benchmark_P5_*`, `stress_P5_*` | the scores as the jobs wrote them |
| `stats_*` | intervals and verdicts computed from them, without running a model |
| `stats_*_nodubai`, `*_nobailadila`, `*_nooverlaps` | the same without the test sites that overlap a validation site: the first, the second, both |
| `test_meta.json` | size, dates and classes of the test sites (added on 5 December, no model run) |
