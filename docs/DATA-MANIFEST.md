# Data manifest and eligibility

Facts below were established on 2026-12-28 from the public CAMELS documentation, the server listings and file contents. Statements marked (reader) come from a delegated reader's checks and were not repeated by the lead. Checksums of every fetched file are in [data/inputs.tsv](../data/inputs.tsv); files live in `data/external/` and are not redistributed.

## Source and terms

- Server: `https://users.flatironinstitute.org/~camels/` (no login). Documentation: https://camels.readthedocs.io/
- No data licence or terms-of-use statement was found. The documentation asks: "Please consider citing the relevant papers if you use CAMELS data." Not found is not the same as unrestricted; raw files are not committed.

## Used (development)

| Item | Value |
|---|---|
| Suites | IllustrisTNG (training, testing), SIMBA and Astrid (zero-fit transfer) |
| Set | CV: cosmic variance, fiducial physics, L25n256 (25 Mpc/h box, 256^3 dark matter and 256^3 gas elements) |
| Files | `SubLink_gal/<suite>/CV/CV_i/tree_extended.hdf5` (baryon-linked trees with catalogue fields); locally `tree_columns.hdf5`, the columns the analysis reads, copied unchanged |
| Volumes | TNG 27, Astrid 27, SIMBA 22 (CV_4, 6, 10, 18, 23 are not published) |
| Cosmology | h=0.6711, Omega_m=0.3, Omega_Lambda=0.7, sigma_8=0.8 |
| Initial gas element mass | 1.27e7 Msun/h, about 1.9e7 Msun (reader) |
| Snapshot numbering | TNG and SIMBA trees index 34 snapshots as 0 to 33; Astrid uses 0 to 90. [snapshots.json](../analysis/snapshots.json) maps both to catalogue numbers and redshifts. The mapping was verified against catalogue masses at files 044 and 060 of CV_0 for all three suites ([result](../analysis/results/mapping.json)). |
| Units | masses 1e10 Msun/h; SFR Msun/yr; half-mass radius ckpc/h; positions ckpc/h |
| Selection | stellar mass at least 1e9 Msun at the source snapshot (about 50 initial gas elements); centrals and satellites; no cut on later survival |
| Fields | listed in `FIELDS` in [camels.py](../analysis/camels.py) |

### Model inputs and targets

All inputs come from the source-snapshot row of one subhalo. `m(x)` below is `x * 1e10 / h` in Msun; logarithms are base 10.

| Name | Definition | Floor | Sets |
|---|---|---|---|
| `logM` | m(`SubhaloMassType[4]`), bound stellar mass | 1e6 Msun | all |
| `logSFR` | `SubhaloSFR`, instantaneous, Msun/yr | 1e-3 | O1, common |
| `logZgas`, `logZstar` | `SubhaloGasMetallicity`, `SubhaloStarMetallicity`, metal mass fraction | see `camels.py` | O1, common |
| `logR` | stellar half-mass radius, physical kpc: ckpc/h / (1+z) / h | 0.01 kpc | O1, common |
| `logSig` | `SubhaloVelDisp`, km/s | 1 | O1, common |
| `g_r`, `U_V` | differences of `SubhaloStellarPhotometrics` (order U B V K g r i z) | none | O1 (TNG only) |
| `logMgas` | m(`SubhaloMassInRadType[0]`), gas within twice the stellar half-mass radius | 1e6 Msun | O1, common |
| `central` | 1 if the subhalo is the first subhalo of its FOF group; a simulation label, not an observable | none | O1, common |
| privileged extras | host M200, dark-matter and total gas mass, Vmax, black-hole mass and rate, wind mass, neighbours within 2000 ckpc/h | per field | O0 (TNG) |
| target | log10 m(`SubhaloMassType[4]`) of the descendant at the target snapshot | zero mass counts as unresolved | |
| secondary target | log10(1 + SFR) of the descendant | | |

Cosmic age is computed for flat matter plus Lambda with radiation neglected. SIMBA and ASTRID trees hold placeholder magnitudes and zero wind mass, so models using them are reported for TNG only.

Known defects: CAMELS states that SIMBA `SubhaloStellarPhotometrics` and `WindMass` are meaningless. A CAMELS notice of July 2025 reports a fixed FOF/Subfind bug in SIMBA CV and 1P. The SIMBA tree files are dated 2023-05 (reader), but their particle-type masses match the catalogues now on the server row by row at files 044 and 060 of CV_0 (`python analysis/check_mapping.py`, [result](../analysis/results/mapping.json)). Other fields and volumes were not compared.

The full TNG CV_0 tree (`sha256 a9023ce3...6f71`, also registered) is the file ASAP pinned. Column files cut from it locally and read remotely are byte-identical, which checks the range-read route on that one volume.

## Independence audit

- **Phases follow the integer seed**, across suites, sets and box sizes (reader: documentation for CV across suites, seed tables on the server, and a low-wavenumber halo correlation test). L25 CV seeds are i+1 except CV_2, CV_8 and CV_17. Splits are therefore by box index for every suite at once.
- **Prior use:** ASAP at `8380e405` inspected TNG CV 0-5 and 9-14, Astrid CV 3-26 and SIMBA CV 11-17 and 19-21 (from its hash manifests). Every CV phase has been seen in some suite. Nothing here is a fresh confirmation.
- **Physics:** the three suites are separate codes and subgrid models on shared phases. Agreement between them is not independent observation of nature.

## Sealed (not fetched; `analysis/fetch.py` refuses them by name)

| Set | Independence from the development phases | Limit |
|---|---|---|
| TNG L50n512 CV_2, CV_8, CV_17 | independent seeds (3, 9, 18181818) | TNG only; each 8 times the L25 volume |
| Other TNG L50n512 CV | **share phases with L25 CV** | not eligible as confirmation |
| SIMBA and Astrid LH near fiducial | independent seeds | physics parameters differ from fiducial |
| SB sets | independent seeds | mostly far from fiducial |

Exposure: a delegated reader range-read present-day FOF halo masses and positions of TNG L50 CV_0 to CV_2 for the phase test. No descendant label or galaxy stellar mass from any L50, LH or SB volume has been read.

No untouched cross-suite, fiducial-physics, independent-phase confirmatory set exists in the public data.

## Not available

- Swift-EAGLE and CROCODILE: no public hydrodynamic merger trees (reader).
- IllustrisTNG full runs need registration and an API key; EAGLE needs an account. Neither was used.
- Histories of isotope abundances, chemical ages and gas inflow rates are not in these catalogues.
- Mock images or spectra matched to the trees were not used; PSF and jitter effects cannot be tested from catalogues.
