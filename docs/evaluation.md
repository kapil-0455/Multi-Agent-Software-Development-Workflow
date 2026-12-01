# Evaluation

The PDF defines these as research targets, not achieved results:

| Metric | Target | Meaning |
| --- | ---: | --- |
| Plan success rate | 79% | Plans usable without major architectural rework |
| Plan implementation accuracy | 85% | Planned tasks correctly implemented |
| Merge rate | 59% | Implementations accepted and merged |

The `benchmark/metrics` module computes these measures from reviewed workflow rows. A zero denominator returns `null` rather than a misleading 0%. This repository includes one sample story; meaningful benchmark claims require a larger, reviewed dataset and repeated trials. The MVP does not report the target values as measured results.
