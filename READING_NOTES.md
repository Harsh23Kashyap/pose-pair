# Birdsnap reading notes

All eight pages / 525 physical extracted lines read to EOF, including references. No experiment has been run. Source PDF is retained locally, linked rather than redistributed.

The paper combines POOF-based one-vs-most SVMs (remove k most similar negative species) with calibrated visual scores and a shared-bandwidth balloon-kernel spatio-temporal prior from eBird sightings. It uses 500 species and 49,829 photos; Flickr accounts are grouped across train/test to reduce near-duplicate leakage. Test image/time/location triples are constructed by matching species to held-out eBird sightings; they are not necessarily EXIF metadata from the actual images. k=15 is selected using held-out performance; using the same test for model selection must not be repeated in a new study.

Equation3 relies on conditional independence of image and metadata given species, and divides by the training class prior. Equation5 shares bandwidth based on all observations, not per species; quarter-degree/six-day cubes, 500th-neighbor bandwidth and cutoff2h are explicit. Presence display median filtering/20%peak is separate from the classification prior. No modern ecological accuracy or production availability inferred.

Section8 ranks pairwise POOFs by held-out threshold accuracy, then greedily removes candidates whose mean ellipse Tanimoto overlap with a higher-ranked surviving candidate exceeds0.05. It displays three field marks. This is the prospective extension area, but ellipse construction and original POOF training details require reading reference3 before deciding a valid comparison. We must not label annotation geometry as measured discriminative POOF accuracy, or claim a new classifier reproduction without authentic features.

Reported paper values (not our results): one-vs-most+prior66.6%rank1/82.4%rank5; manualparts79.9%/95.1%. Better part localization remains a source-reported opportunity. Current author publication list ends2016; do not present Birdsnap as a recent2026paper. The old research domain now serves a commercial product; it is not evidence of preserved app functionality.
