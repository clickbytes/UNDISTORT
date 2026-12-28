# Descendant forecast exchange format (draft 0.1)

A proposal for how a downstream consumer such as DFID could receive a forecast. It is a data format, not an image generator: it carries no spatial detail. The [example](examples/descendant_forecast_example.json) is one simulated galaxy from a held-out volume, written by `python analysis/example_output.py`.

| Field | Content | Rule |
|---|---|---|
| `format`, `status` | schema name and what the file is not | a consumer must show `status` |
| `object` | identifier of the source | simulation volume and tree root for simulated objects |
| `cosmology` | h, Omega_m, Omega_Lambda | required to interpret any epoch |
| `emission_epoch` | redshift and cosmic age | the state observed, not the state today |
| `measurements` | values with units | exactly what the model was given |
| `measurement_model` | how the measurements were produced | a forecast trained for one model is not valid for another |
| `validity_range` | per-input range of the training sample | outside it, the forecast abstains |
| `forecasts.<horizon>.target_epoch` | cosmic age of the target and the lead | "today" means `z0` of the stated cosmology |
| `forecasts.<horizon>.abstain`, `abstention_reason` | refusal and why | a consumer must not draw a forecast that abstains |
| `fate_probability` | continuing, merged, unresolved | sums to one |
| `log10_descendant_stellar_mass_msun` | quantiles, overall and per fate | given that the descendant is identified; "merged" means the remnant, not the original galaxy. A per-fate distribution with fewer than 20 effective training objects is not reported |
| `calibration` | sample, size, coverage of 50 and 90 per cent intervals, mean CRPS | measured on development data only |
| `not_provided` | what the file must not be used to show | |

The range check is a crude validity test: an object inside every one-dimensional range can still lie far from all training galaxies.
