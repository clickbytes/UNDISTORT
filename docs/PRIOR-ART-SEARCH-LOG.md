# Prior-art search log, 2026-12-28

Exact queries and screening notes of the three delegated readers, copied from their reports. The lead did not rerun them. The overlap matrix and decisions are in [PRIOR-ART.md](PRIOR-ART.md).

## Reader A: progenitor and descendant prediction

Date of all searches: 2026-12-28. Tool: WebSearch (W-e = extended mode, W-s = standard). Each query returned about 8–10 links with a generated summary; about 230 result entries were screened by title/summary, with overlap between queries. Summaries were used only to find candidates, never as evidence.

| # | Mode | Query |
|---|---|---|
| 1 | W-e | galaxy descendant prediction single snapshot stellar mass conditional distribution merger trees machine learning |
| 2 | W-e | galaxy progenitor descendant matching probabilistic number density evolution Illustris Torrey Wellons 2017 median scatter |
| 3 | W-e | predicting z=0 galaxy properties from high-redshift properties machine learning IllustrisTNG EAGLE descendants |
| 4 | W-e | arXiv 2604.22200 Takeuchi galaxy evolution 2026 |
| 5 | W-s | arXiv 2409.16548 Behera 2025 galaxy |
| 6 | W-e | correlation between galaxy stellar mass at z=2 and z=0 rank-order memory loss IllustrisTNG EAGLE star formation rate autocorrelation across cosmic time |
| 7 | W-e | Terrazas OR Matthee "main sequence" scatter timescales EAGLE how long galaxies remember their star formation rate; Iyer 2020 power spectral density star formation histories simulations correlation timescale |
| 8 | W-e | "descendants" of high-redshift galaxies machine learning predict z=0 stellar mass from observable properties single epoch simulation 2025 |
| 9 | W-e | "what will high-redshift galaxies become" probabilistic descendant mass prediction JWST random forest IllustrisTNG progenitors 2025 2026 |
| 10 | W-e | forecasting future galaxy evolution from current properties neural network predict future star formation quenching from single snapshot features IllustrisTNG will quench |
| 11 | W-e | predictability timescale of galaxy properties: how long is stellar mass rank preserved, Spearman correlation decay lookback time galaxies simulations "memory" |
| 12 | W-e | Takeuchi 2026 Universe 12 259 galaxy evolution MDPI |
| 13 | W-s | UniverseMachine Behroozi 2019 arXiv 1806.07893 progenitor descendant galaxy stellar mass histories |
| 14 | W-e | arXiv 2026 generative model forward-in-time galaxy evolution transition probability p(galaxy state at later snapshot \| current state) flow matching neural network TNG SIMBA EAGLE transfer |
| 15 | W-e | Markov model galaxy evolution snapshot-to-snapshot prediction neural ODE stochastic differential equation emulator baryonic properties future evolution simulation galaxies |
| 16 | W-s | Clauwens 2016 EAGLE large difference in progenitor masses of active and passive galaxies cumulative number density; Jaacks 2016 connecting progenitors descendants number density test simulations Mundy 2015 major merger number density selection |
| 17 | W-e | arXiv 2025 2026 machine learning predict galaxy z=0 stellar mass from z=2 baryonic properties random forest progenitor descendant IllustrisTNG "descendant" prediction accuracy vs redshift |
| 18 | W-e | descendants of z~2 massive quiescent / compact galaxies machine learning classification fate merged survived IllustrisTNG predict which will merge from current properties |
| 19 | W-s | Iyer 2020 diversity and variability of star formation histories in models of galaxy evolution power spectral density autocorrelation timescale EAGLE TNG SIMBA arXiv 2007.07916 |
| 20 | W-e | rank ordering of stellar mass not preserved: correlation coefficient between progenitor mass and descendant mass as function of time, EAGLE SIMBA TNG comparison number density tracking 2024 2025 2026 |
| 21 | W-e | "On matching galaxy number densities to reconstruct galaxy evolutionary tracks" 2025 arXiv |
| 22 | W-s | "Improving the descendant relationship of cluster galaxies at z < 1" arXiv 2024 |
| 23 | W-e | "predictability horizon" OR "forecast horizon" galaxy evolution simulations how far in advance can galaxy properties be predicted mutual information decays with time 2026 |
| 24 | W-e | normalizing flow OR simulation-based inference descendant galaxy distribution from high-redshift observables calibrated posterior z=0 mass FLAMINGO COLIBRE CAMELS progenitor 2026 machine learning "descendants" |
| 25 | W-s | "Non-Markovian Search for Cosmic Homeostasis" finite memory detection galaxy evolution IllustrisTNG conditional mutual information author |

**Citation directions.** Forward: OpenAlex `cites:` with publication year > 2023 for Wellons & Torrey 2017 (5 of 30 citing works), Torrey+2017 (5 of 35), Torrey+2015 (15 of 97), Behroozi+2013 (26 of 171), Clauwens+2016 (8 of 27); 59 titles screened. OpenAlex coverage may be incomplete; ADS citation lists were not used. Backward: reference lists of the papers read in full or in extract. Metadata: arXiv abs pages and Crossref.

**Included:** work that links galaxies across epochs, predicts a later (or earlier) galaxy property from a given epoch, emulates growth on merger trees, or measures how much memory galaxy properties keep.

**Excluded:** z=0-only property mappings (e.g. Khanom, Keller & Saavedra 2026, arXiv:2504.09744, baryon fraction at z=0, checked from PDF front matter); present-day quenching classifiers; image-based merger classifiers; past-history inference from present light (ERGO-ML, SED-fitting inverse problems); halo-only or cluster-only progenitor work; cosmological-parameter inference; descriptive tracing of particular objects without a predictive rule.

**Not reviewed (outside this scope or not reached):** the chaos / shadow-simulation literature that would set an irreducible forecast floor; Jaacks+2016, Mundy+2015, Leja+2013 (known only through citations in the papers read); ASTRID-specific descendant studies (none surfaced).

## Reader B: predictability limits, descriptors, forecast skill

**Tools.** WebSearch (US-only; `std` = standard, `ext` = extended mode); WebFetch on arXiv abs/pdf/html; Crossref API (`api.crossref.org/works/<DOI>`) for bibliographic metadata; local `pdftotext` on PDFs that WebFetch saved but could not parse.

**Volume.** About 9-10 links per query, about 400 titles/snippets screened, not deduplicated.

| # | mode | exact query |
|--|--|--|
|1|ext|galaxy evolution forecast skill lead time predictability horizon simulations descendant properties|
|2|ext|galaxy formation stochasticity predictability limits paired simulations chaos butterfly effect feedback numerical noise|
|3|ext|invariant galaxy evolutionary tracks gas regulator dynamical time synchronization depletion time sSFR universal track|
|4|ext|mutual information predictive information galaxy star formation history future properties lead time information-theoretic|
|5|ext|feature acquisition value of information galaxy surveys predictive sufficiency which observations most informative about galaxy future|
|6|std|Keller Wadsley Wang Kruijssen 2019 chaos and variance in galaxy formation arXiv 1803.05445|
|7|std|Borrow Schaller Bahé Schaye 2023 impact of stochastic modeling on the predictive power of galaxy formation simulations|
|8|ext|Tacchella 2020 stochastic modelling of star-formation histories PSD variability timescales; Iyer 2020 diversity and variability of star formation histories in galaxy simulations PSD|
|9|std|Kelson 2014 decoding the star-forming main sequence central limit theorem stochastic star formation histories long-term correlations|
|10|std|Matthee Schaye 2019 origin of scatter in the star-forming main sequence EAGLE long timescale fluctuations halo formation time|
|11|ext|predicting future of galaxies machine learning descendant properties from progenitor snapshot probabilistic forecast IllustrisTNG EAGLE SIMBA cross-simulation transfer|
|12|std|arXiv 2026 Variability in cosmological hydrodynamical simulations stochastic processes numerical effects reproducibility limits predictability 2606.18082|
|13|ext|how long do galaxies remember their past: autocorrelation of star formation rate rank persistence descendant predictability cosmological simulation 2025 2026|
|14|ext|galaxy memory timescale main sequence offset persistence "information loss" simulations forecasting stellar mass quenching lead time skill score CRPS|
|15|ext|normalizing flow galaxy merger tree probabilistic prediction of z=0 properties from high-redshift progenitor CAMELS|
|16|std|Lilly Carollo Pipino Renzini Peng 2013 gas regulation of galaxies arXiv 1303.5059; Peng Maiolino 2014 gas equilibrium dynamical time evolution arXiv 1406.0852|
|17|ext|depletion time over dynamical time universal galaxy evolution track test across cosmological simulations IllustrisTNG EAGLE SIMBA gas fraction scaling relations comparison 2025|
|18|std|Wellons Torrey 2017 improved probabilistic approach for linking progenitor and descendant galaxy populations using comoving number density arXiv 1606.07815|
|19|ext|generative model predict future galaxy evolution from current state diffusion flow matching "forward in time" galaxy simulation probabilistic 2025 2026|
|20|std|Untangling similarities and differences in star formation histories across cosmological simulations 2610.17359|
|21|std|Garcia Torrey 2024 does the fundamental metallicity relation evolve with redshift Illustris IllustrisTNG EAGLE weak strong FMR gas fraction metallicity scatter simulations|
|22|ext|gas regulator equilibrium model tested against hydrodynamical simulations predict individual galaxy evolution from gas fraction and depletion time accuracy EAGLE IllustrisTNG SIMBA bathtub validity|
|23|std|Tacconi 2020 evolution of molecular gas depletion time gas fraction scaling relations review; Tacconi 2018 PHIBSS unified scaling relations arXiv|
|24|ext|universal equation symbolic regression transfers across CAMELS simulations galaxy properties dimensionless robust IllustrisTNG SIMBA ASTRID domain shift galaxy evolution prediction|
|25|std|Buizza Leutbecher 2015 the forecast skill horizon Quarterly Journal Royal Meteorological Society CRPS climatology ensemble|
|26|std|DelSole Tippett 2007 predictability: recent insights from information theory Reviews of Geophysics relative entropy mutual information lead time|
|27|ext|"universal evolutionary track" galaxies gas fraction depletion time sSFR dynamical time collapse across redshift galaxies follow a single track 2024 2025 2026|
|28|ext|chemical clocks galaxy evolution [alpha/Fe] N/O C/N metallicity as age indicator star formation timescale cross-simulation test predict future star formation|
|29|ext|quenching prediction from progenitor properties lead time AUC how early can we predict which galaxies will quench machine learning IllustrisTNG EAGLE 2023 2024 2025|
|30|ext|genetically modified galaxies stochasticity Davies Pontzen Crain 2021 2022 EAGLE random seeds variance quenching; numerical noise butterfly effect 2024 2025 FIRE COLIBRE realisations|
|31|std|Peng Maiolino 2014 "From haloes to Galaxies - I" gas regulator equilibrium timescale arXiv 1402.5964 MNRAS 443 3643|
|32|std|Chittenden Tojeiro neural network predicts galaxy star formation history time series from halo properties probabilistic IllustrisTNG EAGLE cross-simulation 2023 2025|
|33|ext|"how predictable" galaxy descendants: is the fate of a high-redshift galaxy determined by its observable properties? simulations scatter in descendant stellar mass grows with time interval 2025 2026|
|34|std|arXiv 2026 COLIBRE descendants of massive quiescent galaxies fate fractions host halo mass 2608.23558|
|35|ext|predictability of galaxy evolution information theory entropy rate star formation history forecasting "forecast horizon" astrophysics|
|36|std|Torrey Vogelsberger 2018 similar star formation rate and metallicity variability timescales halo dynamical time IllustrisTNG fundamental metallicity relation|
|37|ext|train on IllustrisTNG test on SIMBA predict future star formation rate or quenching from present-day gas properties cross-simulation generalization progenitor features|
|38|ext|Semenov Kravtsov Gnedin depletion time dynamical time universality; specific star formation rate times dynamical time invariant; "tdep/tdyn" universal across redshift and simulations galaxy-integrated|
|39|std|Gneiting Raftery 2007 strictly proper scoring rules prediction and estimation JASA CRPS; DOI 10.1198/016214506000001437|
|40|std|[alpha/Fe] formation timescale relation in cosmological simulations EAGLE IllustrisTNG differences yields SNIa delay-time distribution stellar ages chemical clock reliability Segers 2016|
|41|std|ERGO-ML Eisert conditional invertible neural network infer galaxy assembly history TNG EAGLE SIMBA cross-simulation transfer calibration 2023 2024|
|42|ext|predict z=0 stellar mass or quiescence from z=2 observable galaxy properties machine learning EAGLE descendants R2 as function of redshift gas mass metallicity 2024 2025|
|43|std|active feature acquisition astronomy spectroscopic follow-up value of information which measurement next galaxy property inference 2025 2026|

**Included** if the work (i) conditions a later or earlier galaxy property on information from one epoch, (ii) measures a variance floor, memory timescale or information horizon, (iii) proposes or tests a regulator or shared-track descriptor across time or models, or (iv) gives forecast-skill or horizon methodology.
**Excluded** (examples): cosmological sufficient statistics for galaxy clustering (query 5: not about individual evolution); image generators conditioned on redshift (no forward dynamics); z=0 quenching classifiers (no lead time); SED-fitting and photometric ML (inference, not forecasting); supernova follow-up active learning (different object).

## Reader C: observation effects, cross-suite transfer, data

Date: 2026-12-28. Tool: WebSearch (US). About 269 result links screened by title and snippet, duplicates included. 26 works were opened at abstract level or deeper. This is not a systematic review, and ADS was not queried directly.

Queries (exact):
1. observational information loss descendant prediction mock photometry spectroscopy aperture
2. cross simulation generalization galaxy evolution uncertainty calibration domain shift
3. machine learning predict z=0 descendant properties of high-redshift galaxies from observable properties IllustrisTNG merger trees
4. de Santi Villaescusa-Navarro robust field-level likelihood-free inference with galaxies train on one simulation suite test on others Astrid SIMBA IllustrisTNG Swift-EAGLE
5. Echeverri-Rojas cosmology from one galaxy robustness across simulations galaxy properties CAMELS machine learning
6. will this galaxy quench? forecasting future quiescence from present observable mock spectra simulation classifier degradation signal-to-noise photometry
7. galaxy pre-merger identification predicts time to coalescence mock survey images observational realism depth PSF degrade deep learning IllustrisTNG Ferreira Bickley
8. Wellons Torrey 2017 probabilistic approach linking progenitor and descendant galaxy populations comoving number density scatter Illustris
9. deep learning forecast galaxy future star formation or mass growth from mock JWST images at high redshift descendant prediction 2025 2026
10. how predictable is a galaxy's future: information in present-day observables about later evolution, mutual information simulation descendants scatter arXiv 2025 2026
11. Genel 2019 butterfly effect cosmological simulations galaxy properties intrinsic scatter identical initial conditions
12. Eisert Pillepich ERGO-ML infer galaxy past assembly from mock HSC images observational realism out-of-domain test TNG EAGLE SIMBA
13. SIMBA IllustrisTNG domain shift galaxy property inference from mock photometry trained on one simulation tested on another coverage calibration SBI SED stellar mass star formation history CAMELS photometry Lovell
14. CAMELS simulations baryon mass resolution 1.27×10^7 M_sun/h dark matter particle 6.49×10^7 (25 Mpc/h)^3 "CV" same initial conditions IllustrisTNG SIMBA
15. DeepMerge Ćiprijanović classifying merging galaxies future mergers within 0.5 Gyr noise added Illustris domain adaptation image perturbations
16. Euclid OR Rubin mock predict which galaxies will merge quench in next Gyr machine learning observational effects degrade forecast accuracy signal-to-noise resolution simulation "will quench"
17. Rodriguez-Gomez 2019 optical morphologies of galaxies in IllustrisTNG comparison to Pan-STARRS observations mock synthetic images
18. Angeloudi Falcón-Barroso 2024 constraints on in-situ and ex-situ stellar masses in nearby galaxies machine learning cross-simulation training observational degradation MaNGA mocks TNG EAGLE
19. generative model forecasting galaxy evolution trajectories from a single snapshot "descendant" probabilistic neural network simulations observables 2025 2026 arXiv astro-ph.GA time machine
20. "descendant" prediction observational errors stellar mass emission-time information forecast z=0 quiescent fraction from z~2 observables simulation UniverseMachine mock public progenitor descendant catalogue download
21. EAGLE public database galaxy catalogues merger trees registration required McAlpine 2016 "DescendantID" access conditions
22. TNG CAMELS Santa Cruz SAM public merger trees CAMELS-SAM SC-SAM galprop halo catalog download ConsistentTrees LH CV (100 Mpc/h) seeds
23. SIMBA simulation public data release download merger trees caesar progen no registration simba.roe.ac.uk
24. iMaNGA mock MaNGA TNG50 point spread function noise fibre bundle dust SKIRT inclination Nanni 2023 II III star formation history recovery catalogue 1000 galaxies
25. SIMBA public data release snapshots caesar catalogs download simba.roe.ac.uk/simulations Davé 2019
26. deep learning time until galaxy merger coalescence regression from mock images including noise Pearson 2024 Koppula 2021 "before or after a galaxy merger" performance with observational realism
27. UniverseMachine SFH catalogs descendant ID sfh_catalog format "DescID" mock lightcones public download Behroozi 2019 data release progenitor

Pages retrieved (WebFetch or curl):
- camels.readthedocs.io: index, news, SAM, and the rst sources of description, suites_sets, citation, parameters, organization, snapshots, subfind, SubLink, data_access, codes, contact, agents, publications, goals, team
- camels-sam.readthedocs.io: index, simulations, dataproducts
- users.flatironinstitute.org/~camels: directory listings, `Parameters/*` seed tables, `ICs/2LPT.param`, Swift-EAGLE `ics.conf`, `Utils/times*.txt`
- arXiv abstracts or HTML, ar5iv, one OUP article
- tng-project.org specifications and API pages; peterbehroozi.com/data.html
- 2LPTic `main.c` (manodeep mirror); the CAMELS GitHub `LICENSE`

Failed: arXiv PDFs of 2010.00619, 2304.02096 and 2203.11575 (over the size limit); arXiv/ar5iv HTML of 2203.11575 (404 or empty); preprints.org 202512.1566 (bot block); astro.dur.ac.uk EAGLE page (403); simba.roe.ac.uk (timeout); halos.as.arizona.edu (DNS error).

Method deviation: besides WebSearch and WebFetch, I used `curl` for exact documentation text and listings, and HTTP range reads with `h5py` on a few public HDF5 files. Full reads of 14-16 MB tree files were the largest completed; one run that had started on a 78 MB tree was stopped. Total bytes were not metered. No personal information was sent. Scripts are in `the session scratch directory
