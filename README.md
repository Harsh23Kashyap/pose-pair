# Pose Pair

[Interactive review desk](https://harsh23kashyap.github.io/pose-pair/) · [Results](RESULTS.md) · [Prospective protocol](PROTOCOL.md)

A bounded study of exemplar pose alignment inspired by Peter Belhumeur’s work with Thomas Berg. The desk compares recorded fits of real Birdsnap part annotations, under predefined coordinate-error stresses. It does not identify birds from photographs.

The trimmed candidate helped against ordinary fitting under authored errors, but did not beat the fixed Huber control on mean held-out error. Its clean-case mean error was worse. The registered primary difference is +0.00022003, with a species-cluster 95% interval from −0.00130406 to +0.00197293. Lower error is better.

## What was run

- 2,188 same-species test/exemplar pairs across 499 species. The study excluded 255 official test queries by a predefined part-availability rule.
- Two parts withheld from every fit; three matched coordinate-error conditions and three fixed methods.
- Independent scalar normal-equation reconstruction of 19,692 method and condition records and 247,029 two-point hypotheses.
- Fresh execution with 2,189 complete output files byte-identical to the first run.

Errors are authored shifts, not observed detector mistakes. These results do not establish classifier accuracy, better field-mark explanations, human learning benefits or production speed. No photographs, trained POOF features or ecological priors were used.

## Reproduce

Use Python 3.12 or later. The scripts use the standard library. Run from this directory:

```sh
python3 analysis/preflight.py
python3 analysis/check_study.py
python3 analysis/run_study.py --out results/fresh
python3 analysis/check_study.py --out results/fresh
python3 verify_release.py
python3 -m http.server 4585 --directory website
```

The runner refuses existing output directories. `analysis/prepare_cases.py` documents selection from the pinned original annotation archive, which is not redistributed. The committed input projections are sufficient for fitting and validation. `EVIDENCE_SEAL.json` protects scientific inputs, methods and first results. `EXECUTION_FREEZE.json` records the pre-execution code. `REPRODUCTION.json` records the complete fresh comparison.

## Application

Choose a species and recorded pair, compare the three methods, inspect individual parts, step through the alignment, add browser-local notes and export the exact input and results. The diagram stacks vertically on phones. The site uses no third-party scripts, fonts or analytics. Data is compressed and loaded by bundle. It performs no live image inference or method fitting.

`UI_REVIEW.md` separates native browser coverage from the complete data-projection checks and lists assistive-technology gaps. Publication is verified against the actual Pages artifact and served bytes before the campaign marks it complete.
