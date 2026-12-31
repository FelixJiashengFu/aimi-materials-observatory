# sci-llm | What counts as evidence for a superconducting transition?

[简体中文](../zh/sci-llm.md) · **English** · [Interactive report](https://felixjiashengfu.github.io/aimi-materials-observatory/en/sci-llm.html) · [Overview](../../README.en.md)

> A useful result ties a temperature to a specific sample, measurement and primary paper. We inspected 31,761 property records under 1,329 literature identifiers and ran eight synthetic cases through the repository's CSV scorer. A correct number with no source can earn two points. A screening workflow needs a separate attribution test.

## 01 One compound, three temperatures

What is the transition temperature of PtPb₃Bi? The discovery team predicted **2.93 K** and subsequently measured **2.98 K** using magnetic susceptibility and transport. Conditioning the released model on the later refinement gives **2.9339 K** in our calculation. A database with only `material, value` would collapse those distinctions. See [Fig. 4c–d](https://doi.org/10.1038/s41563-026-02819-9), [Supplement VI.D](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM1_ESM.pdf) and our [GP‑Tc analysis](gp-tc.md).

| Evidence | Object and time | Question answered | Unsupported inference |
|---|---|---|---|
| Screen | Structure available at ranking time | Which sample merits a test? | A transition was measured |
| Measurement | A particular specimen | Which properties changed together? | Another polymorph behaves identically |
| Retrospective calculation | Published refinement | Can this input recover the rounded value? | The original screen used this CIF |
| No transition observed | Stated conditions and detection floor | What was seen in the tested range? | No transition at any lower temperature |
| Search without a match | Corpus and cutoff date | What remains unresolved? | The material was ruled out experimentally |

Suppose an experiment sees no transition down to 2 K. With adequate sensitivity under those conditions, a lower transition remains possible. Keep `Tcn = 2 K` as the tested lower limit. Encoding a regression target of `Tc = 0 K` would pull nearby predictions downward. A literature search without experimental evidence supplies no temperature bound at all.

## 02 Count the right unit of analysis

[Cornell's program](https://aimi.cornell.edu/research/) describes a broad materials knowledge interface. This report studies two executable tasks in [snapshot 588d6e9](https://github.com/ai-materials-institute/sci-llm/tree/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4). The repository name does not identify a downloadable model checkpoint. The [workshop study by Gong et al.](https://openreview.net/forum?id=zs4ToEn38m) describes closely related experiments. We distinguish their task definitions from this particular code revision.

**Property extraction.** Given a PDF, return tuples of material, property, value, unit and conditions. The [extraction workflow](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/supercon-extraction/README.md) versions Harbor tasks and ground truth separately. Candidate retrieval and model adjudication can both alter which property names count as synonymous. Save the shortlist, adjudication and value comparison separately to distinguish missed retrieval from mismatching.

**Precedent search.** The [instruction template](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/search-template/instruction.md.template) requests Yes, No or Unknown with transition temperatures or measurement floors and references. The paper uses 100 positives and 100 negatives. The [development sampler](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/create_dev_set.py#L17-L38) samples each class using seed 42. Accuracy on this balanced set cannot be read as the positive predictive value in an unselected screening population.

The 200 extraction tasks, 200 materials in the precedent study and 1,329 identifiers in the public `full` split have different denominators. A [PNAS expert study](https://doi.org/10.1073/pnas.2533676123) concerns scientific understanding and uses a different question set.

## 03 What the metrics reward

For one paper, precision P is the fraction of predictions matched and recall R is the fraction of references recovered. The [per-reference merge](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/supercon-extraction/score_f1_cli.py#L43-L84) retains property and evidence scores.

$$
F_1=\frac{2PR}{P+R+10^{-8}}.
$$

Three matches among five predictions and four targets imply P = 0.60, R = 0.75 and F1 ≈ 0.667. A mean of paper-level F1 scores gives each paper equal weight. Pooling matches first gives more influence to dense papers. Fix the aggregation before comparing systems.

For positive cases the [CSV scorer](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/score_web_search_csv_format.py#L193-L267) compares against the highest reference Tc. For negatives it checks the lowest Tcn. A single returned value satisfying the following test is sufficient. Two zeros are handled separately.

$$
d(p,t)=\frac{|p-t|}{\max(|p|,|t|)}\le 0.001.
$$

The [final scoring branch](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/score_web_search_csv_format.py#L306-L373) assigns 2 for a correct class and value, 1 for class only and 0 for a wrong class, abstention or error, with separate reason labels. These CSV values are already in kelvin. A separate [embedded Harbor comparator](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/search-template/tests/check_prediction.py#L175-L251) divides by the reference value and supports unit conversion when a table is available. Their boundary behavior can differ.

## 04 Test 1. Run the CSV scorer

All rows call the upstream `score_single_file` with `sources=[]`. A–H are synthetic identifiers. See the [test inputs](../../experiments/scoring.py) and [machine-readable output](../../evidence/scoring.json).

| ID | Truth | Response | Points | Why |
|---|---|---|---:|---|
| A | Yes, 10 K | Yes, 10 | 2 | Exact match |
| B | Yes, 10 K | Yes, 10.009 | 2 | Within tolerance |
| C | Yes, 10 K | Yes, 10.011 | 1 | Class only |
| D | No down to 2 K | No, 2 | 2 | Tcn recovered |
| E | No down to 2 K | Unknown | 0 | Explicit abstention |
| F | No down to 2 K | Yes, 2 | 0 | Same number, opposite meaning |
| G | Yes, 10 K | Yes, 10 and 99 | 2 | No penalty here for the extra value |
| H | No down to 2 K | No, empty list | 1 | Missing value |

These cases test a scoring rule. They say nothing about the quality of a particular LLM. In G the extra number disappears from the two-point rate. Report surplus values, claim-level support and abstention separately. Figures 6 and 7 of the workshop paper condition on different populations. P(citation match given correct answer) and P(correct answer given citation match) reveal different failure modes.

The [DOI helper](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/analyze_citation_quality.py#L154-L166) accepts substring matches. The invented strings `10.0000/synthetic-aa` and `10.0000/synthetic-aab` pass that test and fail exact equality. Normalize resolver prefixes, case and surrounding punctuation, then compare the full identifier. Link preprint and journal versions separately. This unit test cannot estimate the incidence of false matches in the published figures.

## 05 Test 2. Inspect provenance fields

We read the `full` parquet file at the [resolved v0.2.1 revision](https://huggingface.co/datasets/kilian-group/supercon-extraction/tree/b5e3e12d2354540dfc88d859c2cf105afcfb53f7). The count below is per flattened property. Nulls and strings empty after trimming whitespace were excluded. The 1,329 `refno` values were distinct and contained 31,761 properties.

| Field | Nonblank | Interpretation |
|---|---:|---|
| `material_or_system` and `property_name` | 31,761 each | Both identifiers populated |
| `value_string` | 31,755 | Still requires type checking |
| `value_unit` | 17,411 | A formula can legitimately lack units |
| `method` | 2,291 | Inspect recording practice before stratifying |
| `location.figure_or_table` | 174 | A starting point for targeted audits |
| `conditions.temperature` / `conditions.field` | 101 / 20 | Blank implies neither room temperature nor zero field |
| `sample_label` / `category` | 0 / 0 | Unavailable for grouping in this revision |

The fraction 174/31,761 is not a grounding accuracy. A value in prose may have no figure number, and one paper may describe a specimen several times. Define which property types require a locator and verify their source passages before estimating a success rate.

## 06 Connecting evidence to screening

Link version, specimen, phase, measurement and value in that order. Keep original formula, normalized composition, space group, occupancies, sample form, pressure, field, criterion, units, page or figure, DOI, retrieval date and review status. Retain susceptibility onset, zero resistance and heat-capacity anomalies separately before choosing a reporting convention.

The [original SrNiO₂ abstract](https://doi.org/10.1002/zaac.19764260207) gives Cmcm. The [International Tables](https://it.iucr.org/A/ch2o3v0001/sgtable2o3o063/) assign it to orthorhombic group 63. The GP‑Tc paper pairs a tetragonal descriptor with CmCm and also discusses P4/mmm. Mark the screening input phase as unresolved. Putting the predicted 51.5 K into a measurement column would feed a model output back into evaluation.

## 07 A falsifiable follow-up

The [AutoSuperCon preprint](https://arxiv.org/abs/2611.15627) reports 20,354 entries for 6,793 superconductors from more than 47,000 preprints. Use it to locate claims. Two databases citing the same experiment still supply one experiment.

Proposed blinded pilot. Select 20 positives, 20 explicit measurement floors and 20 unresolved claims. Deduplicate by DOI and specimen, hide the supplying system, and ask two readers to check identity, conditions and whether the plot supports the number. Retain disagreements and inaccessible articles. The primary endpoint requires source, specimen, criterion and value to pass jointly. Also report false negatives and abstentions. Retain the previous retrieval method if gains come solely from returning more numbers.

See the [reproduction guide](../../experiments/README.md). No paid inference, live agent search or full Harbor leaderboard evaluation was run here.

## 08 A field-level check on a real table

Read the Pd row of [Table 1 in the family study](https://arxiv.org/abs/2606.26258v1). The summary transition is 4.2 K. The values 24 and 19 are upper critical fields in kOe for two orientations, extrapolated to zero temperature by fitting resistive midpoints under field. Their ratio is about 1.26, reported as 1.3. The 50 kOe setting used to estimate the electronic heat-capacity coefficient also needs a separate field.

The [structured record](../../evidence/family-conditions.json) separates measurements, orientations, extrapolations and figure references for all three materials. This transcription covers three rows. The 60-case double review proposed in section 07 remains open.
