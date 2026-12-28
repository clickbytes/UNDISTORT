# Prior-art gate — preliminary survey (2026-12-28)

The author wants discovery potential, not repetition. Novelty is **unknown**. This initial scan used public search results and abstracts, with one review's introductory extract; it is not a systematic review of full papers, supplements, code, citations, or recent conference work. No absence-of-prior-art claim is made. Expand using NASA ADS, arXiv, references and forward citations, logging dates, queries, selection, reading depth, exact methods and comparisons.

| Record | Already established / proposed in literature | Proposed discriminating scope, not established novelty |
|---|---|---|
| S-0001 Genel et al. 2019 | Matched shadow simulations quantify sensitivity to initial perturbations and property-dependent divergence. | Operational forecast skill conditional on actual emission data, horizon and baseline; compare to shadow scatter without treating it as observed bound. |
| S-0002 Behera et al. 2025 | Stochastic corrections to predicted formation histories and galaxy observables. | Retrospective forecast from a single emission-time information set with no future halo trajectory, and blind cross-model scoring. |
| S-0003 Takeuchi 2026 preprint | Population state-space transport and merger jumps. | Individual probabilistic descendant/fate forecast, testing loss from measured observation channels. |
| S-0004 Takeuchi et al. 2026 | Inverse history reconstruction, observational null directions, representation and model discrepancy. | Quantify impact of those losses on later-state proper scores, not just historical inverse resolution. |
| S-0005 UniverseMachine | Galaxy-halo assembly and population/mock predictions. | Fair forecast comparator using only emission-time inputs. |
| S-0006 Speagle et al. | Common main-sequence tracks and formation-time scatter. | Test incremental transfer beyond these relations, not rediscover a shared timeline. |
| S-0007 Lilly et al. | Gas-regulator and metallicity relationships. | Compare dimensionless predictive candidate descriptors with regulator baseline. |
| S-0008 CAMELS | Varied cosmology and feedback, cross-model differences. | Blind and calibrated per-target forecast transfer; no claim that this generalization question is new. |
| S-0009 iMaNGA; S-0011 GalaxyGenius | Realistic synthetic observation tools (instrument and radiation). | Reuse for counterfactual observation-channel ablation on matched descendant targets. |
| S-0010 Kewley & Ellison | Aperture and metallicity-calibration systematics. | Measure effect on *later* prediction rather than re-estimating established bias. |

## Search log (seed queries)

Public web search, 2026-12-28, abstract/extract level; English queries:

- galaxy evolution forecast prediction descendants simulation galaxy properties predictability horizon stochastic shadow simulations Genel galaxy formation
- galaxy evolution forecasting future galaxy properties observation cross simulation uncertainty galaxy evolution inverse problem Takeuchi transport manifolds 2026
- galaxy evolution predictive information forecast descendant properties redshift observing mock galaxy forecast predictability individual galaxies horizon information theory
- galaxy formation histories Behera semi stochastic corrections galaxy arxiv 2025 prediction
- Integrated Galactic Archaeology An Inverse-Problem Framework for Galaxy Evolution
- CAMELS galaxy properties cross simulation generalization galaxy forecasting IllustrisTNG UniverseMachine merger histories synthetic survey SKIRT
- Speagle 2014 highly consistent framework evolution star forming main sequence arxiv
- galaxy evolution gas regulator Lilly 2013 arxiv star formation metallicity
- Behroozi UniverseMachine empirical model galaxy evolution halo assembly arxiv 2019
- Kewley Ellison metallicity calibrations aperture effects SDSS 2008 arxiv
- galaxy mock observations SKIRT iMaNGA IllustrisTNG mock galaxies radiative transfer arXiv

No complete systematic screening count has been collected. Source limits and locators are in sources/ and references.bib.

## Full-text pass, 2026-12-28

The scan above was abstract level. This pass was made by delegated readers with separate questions; the lead did not re-read the papers, so treat quoted numbers as leads to check against the journals before citing them. A second delegated check on 2026-12-28 re-read sources for S-0012 to S-0021 (depth in each record). It compared published PDFs for Torrey et al. 2015 and 2017, only the journal abstracts for Wellons & Torrey 2017 and Gao et al. 2025, and no other journal version. ADS citation lists were not used (forward citations came from OpenAlex and are incomplete). "Not found" describes these searches only.

### Overlap matrix

`E` is information available at the emission epoch. Sample selection by survival to z=0 counts as future information.

| Work (record, read) | Predicts | Inputs at prediction | Future information used | Lead times | Descendant identity | Observation model | Selection | Baselines | Score / calibration | Held-out validation | Data, code | Difference from Q-0002 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Wellons & Torrey 2017 (S-0012, full) | population property distributions of linked progenitors (descendants said to follow) | mass rank, epochs | tree-based fits taken from Torrey et al. 2017 | z 0 to 3 | Illustris merger trees | none (also applied to mock data built from observed relations) | log M about 9 to 12 | constant and evolving fixed-bin number density | K-S distance, recovery fraction; no coverage | same simulation as the fits | code public | population level, no proper score, no transfer |
| Torrey et al. 2017 (S-0013, full) | descendant and progenitor number density, survival fraction | mass rank, epoch | fit on trees | forward to z=0, backward to z 3 | Illustris merger trees | none | M* > 1e8 | none scored | none; fitted median and sigma | in sample; journal compares median tracks with two dark-matter-only models | code public | **mass+epoch probabilistic baseline with merger fate**; no other features |
| Torrey et al. 2015 §5.2 (S-0014, extract) | per-galaxy linking error | M*, sigma, size, SFR, colour | regression on tracked histories | z 0 to 3 | SubLink, Illustris | none | MW-mass example | mass only | 1-sigma scatter | no split stated | not seen | added value of single-epoch features already measured (about 20 per cent); mostly backward |
| Gao et al. 2025 (S-0015, full arXiv) | z=0 descendant M* (point), and percentiles by mass and environment | M*, environment | tree labels only | from z about 3, 2, 1, 0.3 | EAGLE, Magneticum trees | none | M* > 1e9 | mass only, constant number density | RMSE, 20th to 80th percentile scatter; no coverage | split within each run | EAGLE public, Magneticum partly | no proper score, transfer or merger-fate target; scatter gain 20 and 35 per cent in arXiv v1 but 30 and 60 in the journal abstract |
| Takeuchi & Kano 2026 (S-0003, full) | transition kernel on mass and sSFR | M*, sSFR | training trees | one step, 1.93 Gyr | SubLink with merger channels, TNG100 | mock noise | M* > 1e9 | static population | divergence, count error; bootstrap, no coverage | 70/30 by root tree | not stated | closest kernel precedent; one lead, one run, weak baseline |
| McGibbon & Khochfar 2022 (S-0016, full) | z=0 properties (point) | halo properties, z=0 included in the full model | sample selected at z=0 | single-snapshot inputs from z 7.6 (Fig. 7) | TNG100 main branch | none | mass at z=0 | z=0 halo model, mass history | MSE | spatial split | code on request | halo inputs, survivors only |
| Behera et al. 2025 (S-0002, extract) | SF and metallicity histories | whole halo history | yes | not a forecast | TNG | none | TNG100/300 | uncorrected network | scatter matching | 75/25 | Zenodo | opposite information set |
| Genel et al. 2019 (S-0001, full) | shadow-run divergence | full state at perturbation | none | z 5 to 0 | matched particles | none | resolved galaxies | none | pairwise log scatter | resolution convergence | not seen | a variance floor, not forecast skill |
| Keller 2019, Borrow 2023 (S-0018, S-0019, full) | clone-run variance | full initial state | none | Keller 3 Gyr and to z about 2; Borrow to z=0 | matched | none | few galaxies (Keller), a 25 Mpc volume (Borrow) | Poisson (Keller) | ratios, clone scatter | two codes (Keller), one (Borrow) | partly public | same as above |
| Matthee & Schaye 2019 (S-0020, full) | persistence of main-sequence offset | late state, looking back | yes | about 10 Gyr | EAGLE | none | centrals | no-memory draws | fractions | one model | not seen | shows long memory exists; retrospective |
| de Graaff et al. 2025 (S-0021, extract) | pre-, post- or non-merger | mock JWST images | none | 0.1 to 0.8 Gyr | TNG100 | PSF, noise, backgrounds | M* > 1e9 major mergers | random classifier, two set-ups | precision, recall; precision by image S/N | one simulation | not seen | classification of one event, short lead, no paired degradation or transfer |
| iMaNGA I, GalaxyGenius (S-0009, S-0011, extract) | same-epoch recovery or mock images | mock cubes, images | n/a | none | n/a | instrument and dust modelling | user choice | intrinsic values | residuals | two test galaxies or none | code public | reusable forward models, no forecast |
| Buizza & Leutbecher 2015 (S-0017, full, weather) | skill horizon definition | initial analysis | none | 32 days | n/a | n/a | n/a | climatology | CRPS with significance | out of sample | n/a | horizon construction to borrow, not invent |

### Decisions

| Direction | Decision | Why |
|---|---|---|
| Forecast horizon (Q-0002) | **EXTEND** | Probabilistic mass+epoch forecasts and the added value of single-epoch features exist. Median number-density tracks have been compared across models (S-0013, journal), and a non-peer-reviewed preprint states a "horizon" of predictive information (below). Not found: proper scores and calibration of per-galaxy descendant distributions against lead time, a horizon against stated baselines, scored train-on-one-suite transfer, degradation effects. |
| Dimensionless descriptors (Q-0003) | **TEST** | No cross-suite forecasting test found. Indirect evidence warns against transfer. A "universal track" is a hypothesis, not a premise. |
| Stochastic branch limits (Q-0006) | **REUSE** | Shadow and clone runs already give within-code floors (S-0001, S-0019). Quote them with code, resolution and quantity; they are not physical limits. |
| Chemical clocks (Q-0007) | **TEST**, low prior | No forecasting test found; yields and delay times differ between suites. |
| Observational degradation of forecasts (Q-0004) | **EXTEND** | Merger-forecast precision has been reported by image signal-to-noise (S-0021). Not found: factor-by-factor paired degradation of continuous descendant distributions over Gyr leads. |
| External-survey check of present-epoch distributions (Q-0008) | **TEST**, narrow | A realism diagnostic in a limited mass range with an explicit survey forward model; it cannot validate the forecasts. CAMELS volumes are small and relations are not directly comparable. |

Protocol consequences: the Torrey-type mass-only forecast is the baseline to beat; a gain from extra features is expected and is not by itself a discovery; report censored horizons; keep mergers and unresolved chains as outcomes. Take Torrey fits from the journal tables or the authors' code, not arXiv v1 (S-0013, S-0014).

### Search record

Reader A: 25 web queries (about 230 entries screened by title or summary) plus OpenAlex forward citations for Wellons & Torrey 2017, Torrey et al. 2017, Torrey et al. 2015, Behroozi et al. 2013 and Clauwens et al. 2016 (59 titles). Included work linking galaxies across epochs or measuring memory; excluded z=0 property mappings, present-day classifiers and past-history inference. Reader B: 43 queries (about 400 entries), including predictability, regulator and forecast-skill literature; excluded cosmological clustering statistics, redshift-conditioned image generators and SED-fitting inference. Reader C: 27 queries (about 269 links screened, 26 works opened) on observation effects, cross-suite transfer and data eligibility. All exact queries are in the [search log](PRIOR-ART-SEARCH-LOG.md). A non-peer-reviewed preprint (Atalebe, [10.20944/preprints202512.1566.v1](https://doi.org/10.20944/preprints202512.1566.v1), posted 2025-12-18) was not read in full. 2026-12-28, second delegated check: its abstract was read through Crossref, plus a search tool's summary of some methods text. preprints.org refused the PDF (403); one web search and one Zenodo title search showed no other copy. The abstract estimates conditional mutual information between an age-metallicity disorder proxy and a later main-sequence relaxation score for 88 merged TNG100-1 subhalos, reports it at 2 Gyr and not at 4 Gyr, and calls this "a horizon of ~2 Gyr" for that pair. It is not, on the abstract, a scored forecast of descendant property distributions. Do not claim priority for the term.

## Before claiming or fitting

For each closely related work read full methods, test datasets and exact input availability at forecast time. Log whether target, start/target epoch, genealogy, baselines, noise/selection, proper score/calibration, and held-out family match. Mark overlap as known/equivalent, extension, unresolved, or unrelated. Check for existing predictability and information-horizon metrics outside astronomy (forecast skill, proper scoring, predictive information, partial identification). If an equivalent benchmark answers our question, reproduce only a small sanity check or directly reuse it and focus on its documented limitations. If the distinction is only new code or presentation, label engineering. Do not equate an unretrieved paper with novelty. Escalate scope decisions to the author.

Discovery ladder: synthetic sanity < model-conditional computation < within-model replication < blind cross-model evidence < independent real population compatibility. None alone observes the same distant galaxy today; manuscript claims must stop at their evidence level.
