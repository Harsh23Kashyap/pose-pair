# Pose Pair — prospective protocol

Frozen before any method fitting or endpoint inspection. Source: Birdsnap (CVPR2014) plus Berg and Belhumeur, How Do You Tell a Blackbird from a Crow? (ICCV2013), especially exemplar objective H in Section3.4. This extends the pose-comparison step; it does not reproduce POOF training, the complete F+G+H selector, or a classifier.

## Question

When a few fitted part coordinates are misplaced, does exhaustive trimmed similarity fitting improve prediction of withheld clean part correspondences against ordinary fitting and fixed Huber IRLS? Natural nonrigid pose differences remain in every pair. Both improvements and losses must be reported. No assumption that the candidate wins.

## Inputs and cohort

Use the pinned HuggingFaceM4/Birdsnap annotation archive9c23c22400cac4de68ad9c7ce3c743a501c4ed09, SHA0274ecaa3630c3ff0cac3d304befa1d25f54b5e11ba5f6a8b814502ec68395ef. All2443officialtestpaths are queried in sorted order. For each query, select one non-test exemplar of the same species by ascending SHA256('pose-pair-v1|'+querypath+'|'+exemplarpath), accepting the first with at least10common available parts and positive bounding boxes. No fitting residual participates in selection. Keep explicit exclusion records if none exists. This is same-species alignment, not species-pair recognition; individual image reuse across exemplars is possible and recorded.

Select two withheld parts by SHA256('holdout|'+querypath+'|'+part). These never enter fitting, normalization or any method selection. Remaining common parts are fit points. Normalize each image's coordinates by its own known bounding-box diagonal, centered at its bounding-box center. This is an explicit predictive variant of source H's unit-pairwise-distance normalization. It avoids hidden heldout coordinates in normalization; the free similarity transform still includes scale and translation. No reflection allowed. No use of absent points, imputation, images, POOF scores or per-species optimization.

For each pair, use three matched conditions: unchanged coordinates; one corrupted target fit point; two corrupted target fit points. Corruption order and direction come from SHA256('corrupt|'+querypath+'|'+part). Translate a selected target fit point by exactly0.5target-boxdiagonal in one of eight equally-spaced directions. Both corrupted conditions use the same prefix of this order. Source coordinates stay clean. These are authored annotation-error stresses, not observed detector errors. Holdout target points remain unmodified. No part or case chosen by observed outcome.

## Fixed methods

1. Ordinary: least-squares rotation+scale+translation on all observed fit correspondences; source-H-style pose fit. Closed-form complex coefficient.
2. Huber: initialize Ordinary;20IRLSupdates, weights=min(1,0.1/max(residual,1e-15)) in normalized target units. Fixed cutoff and iterations, no tuning.
3. Trimmed candidate: enumerate all nondegenerate two-point hypotheses. Retain h=ceil(0.75*n) smallest squared residuals, ties by part name. Choose minimum sum over retained residuals, ties by lexicographic hypothesis part IDs. Refit on retained points and recompute retained set for exactly3updates. Record final retained set and all coefficients. No access to corruption labels or heldout coordinates. Exhaustive hypotheses, not random RANSAC and not a new robust-estimation algorithm.

Degenerate fits use an explicit unavailable state; do not silently invent identity. Every method shares the same fit points and perturbation. Report availability and exclusions. Do not score unavailable methods as zero error. If paired availability differs, report counts and restrict paired contrast transparently.

## Endpoints and uncertainty

Primary: candidate minus Huber mean squared prediction error on the two clean heldout parts under two-corrupted-point condition. Lower is better. Report paired mean over eligible queries, wins/ties/losses (tolerance1e-12), and species-cluster bootstrap95%percentile interval with2000replicates and fixed seed171213. A cluster resample keeps all query records for each selected species; denominator is total sampled queries. Also report all3conditions, candidate vs Ordinary, clean-condition regression, median and95thpercentile errors. Do not substitute a favorable secondary endpoint for the primary.

Independent validation must reconstruct normalized inputs, corruptions, Ordinary coefficients and every saved prediction/error without importing execution code, check finite coefficients/weights/retained sets, and verify candidate exhaustive-hypothesis minimum with an independent residual enumeration. Frozen preflight uses only hand-authored geometry (never cohort records) for exact transforms, gross outliers and degeneracy. Fresh reproduction must match all complete saved result files byte-for-byte. No endpoint summaries until terminal output and independent checker pass. Preserve failures and amendments.

## Application and claims

Build a paired-annotation review desk: two recorded part constellations, visible fit/withheld/corrupted roles, method comparison, animated transformation stages, per-part residuals, cohort chart, local review notes and source-bound export. No bird photographs republished or invented. Clear labels: actual annotation geometry; authored errors; recorded fitting; no live image identification. Keep parameter/scope limits in the opening, deeper derivation behind disclosures. This does not establish better visual examples, species identification, human learning, practical latency, or whole-paper reproduction. No outreach sent.
