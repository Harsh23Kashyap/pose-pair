# Pose Pair results

This is a bounded extension of the exemplar pose-comparison step described in Berg and Belhumeur (ICCV2013), applied to actual Birdsnap landmark annotations. It is not a reproduction of the complete image classifier or the full F+G+H exemplar objective.

The frozen cohort includes2,188 same-species test/exemplar pairs across499species.255of2,443officialtestqueries were excluded by the predefined availability rule. Two common parts per pair were withheld from fitting. Target fit-coordinate errors were authored, not observed detector mistakes. No thresholds or hyperparameters were retuned after scoring.

| Authored corrupted fit points | Ordinary mean heldout MSE | Huber | Trimmed candidate |
|---|---:|---:|---:|
| 0 | 0.02141234 | 0.02250952 | 0.02713095 |
| 1 | 0.02972276 | 0.02445216 | 0.02594738 |
| 2 | 0.03721364 | 0.02741282 | 0.02763285 |

Units are squared target-bounding-box diagonals. Lower is better. All2,188pairs are available in every method/condition. Do not interpret these values as recognition accuracy.

**The primary candidate-minus-Huber mean difference is +0.00022003**, with species-cluster95%interval[-0.00130406,+0.00197293]. This provides no evidence of a mean advantage over the strong robust control. The candidate wins on1,267individualpairs and loses on921, but win count is not the registered primary endpoint. Its better median does not replace the unfavorable mean. Under2authorederrors it improves mean versusOrdinary by0.00958079; on clean pairs it worsens mean versusOrdinary by0.00571862.

The independent scalar normal-equation checker imported no execution code. It reconstructed19,692method-conditionrecords and independently enumerated247,029two-point hypotheses. Coefficient/prediction tolerance1e-8relative; all checks passed. A full fresh execution produced2,189complete files byte-identical to the first run (2,188case files plusCOMPLETE). No runtime benchmark was performed.

The application should support reviewing why a method helps or harms a particular pair, not auto-certify a robust winner. Same-species example matching, nonrigid natural pose variation, available-part filtering and artificial error magnitudes limit transfer. No photographs, POOF features, classifier output, ecological priors or human-user outcomes were evaluated. Broader claims require new prospective studies.
