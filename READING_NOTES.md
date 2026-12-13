# Birdsnap reading notes

All eight pages / 525 physical extracted lines read to EOF, including references. No experiment has been run. Source PDF is retained locally, linked rather than redistributed.

The paper combines POOF-based one-vs-most SVMs (remove k most similar negative species) with calibrated visual scores and a shared-bandwidth balloon-kernel spatio-temporal prior from eBird sightings. It uses 500 species and 49,829 photos; Flickr accounts are grouped across train/test to reduce near-duplicate leakage. Test image/time/location triples are constructed by matching species to held-out eBird sightings; they are not necessarily EXIF metadata from the actual images. k=15 is selected using held-out performance; using the same test for model selection must not be repeated in a new study.

Equation3 relies on conditional independence of image and metadata given species, and divides by the training class prior. Equation5 shares bandwidth based on all observations, not per species; quarter-degree/six-day cubes, 500th-neighbor bandwidth and cutoff2h are explicit. Presence display median filtering/20%peak is separate from the classification prior. No modern ecological accuracy or production availability inferred.

Section8 ranks pairwise POOFs by held-out threshold accuracy, then greedily removes candidates whose mean ellipse Tanimoto overlap with a higher-ranked surviving candidate exceeds0.05. It displays three field marks. This is the prospective extension area, but ellipse construction and original POOF training details require reading reference3 before deciding a valid comparison. We must not label annotation geometry as measured discriminative POOF accuracy, or claim a new classifier reproduction without authentic features.

Reported paper values (not our results): one-vs-most+prior66.6%rank1/82.4%rank5; manualparts79.9%/95.1%. Better part localization remains a source-reported opportunity. Current author publication list ends2016; do not present Birdsnap as a recent2026paper. The old research domain now serves a commercial product; it is not evidence of preserved app functionality.

## Supporting method review — incomplete full coverage

The clean author copy resolves most prose extraction, but figure labels remain partially corrupted. Algorithm sections3.1–3.4 and conclusions have been read. Pages1 and6 visually inspected; coverage ledger retains unread/truncated figure ranges.

POOF support is learned from linear-SVM grid weights, not an arbitrary ellipse connecting landmarks. Images align two chosen parts64pixels apart, with128×64crop and8/16pixel tiles. The highlighted ellipse fits high-weight grid cells. Therefore landmark geometry alone cannot reproduce field-mark discrimination.

A separate exemplar objective H fits a similarity transformation after normalizing both part constellations to unit mean pairwise squared distance. Its weighted contribution is combined with feature-exemplar F and other-feature distance G, each scaled by inverse standard deviation. Testing only H must be called a pose-alignment extension, not the full F+G+H selection reproduction.

Real annotation inspection:49,829records,500species,2443officialtestpaths,17parts. Missing coordinates use literalnull, not zero. Many left/right parts are absent; evenbeak is missing1747records. These are actual annotation availability counts, not model errors. First naive float(null) inspection failed; no study outcomes were scored. Correct schema check is saved.

Prospective direction: assess whether robust similarity alignment improves clean-part correspondence error under explicitly authored mislocalization of real annotated pairs, versus ordinary fitting and a fixed strong robust control. Include unmodified pairs and abstention/coverage, preserve real nonrigid pose differences, prohibit claiming recognition accuracy or human learning benefits. Data cohort, thresholds and independent checker must be frozen before any scoring. No experiment selected finally or run yet.
