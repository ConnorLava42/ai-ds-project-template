# Glossary

> One name per thing. Code, docs, figures and the README use these terms and nothing else, so
> agents and readers don't have to guess whether "load" and "demand" are the same. `/kickoff`
> adds project terms; a seeded GB-energy set is below. Delete what the project doesn't use.
> (Shared-vocabulary idea from Matt Pocock's domain-modeling skill, github.com/mattpocock/skills.)

## This project
| Term | Code name | Meaning | Unit |
|---|---|---|---|
| Target | `target` | <!-- what is forecast/estimated --> | |
| Forecast horizon | | <!-- e.g. day-ahead: issued 09:00 for the next local day --> | |

## Modelling
| Term | Meaning |
|---|---|
| Baseline | The simple method every model must beat; here seasonal-naive (same half-hour last week) unless SPEC says otherwise. |
| Skill score | `1 - model_error / baseline_error`. 0 = no better than baseline; 0.2 = 20% lower error. |
| Held-out / test window | The final period, never used for fitting or tuning. |
| Leakage | Any information from the test window (or the future relative to the forecast time) reaching the model. |
| Judge | `scripts/evaluate.py` + `src/*/evaluation.py`: the fixed scoring code (rolling day-ahead over the last 28 days), frozen during `/hillclimb`. |
| Candidate | `experiments/candidate.py`: the model under test. |

## GB electricity
| Term | Meaning | Unit |
|---|---|---|
| Settlement period (SP) | Half-hour trading interval, numbered 1-48 from local midnight; 46 or 50 on clock-change days. | - |
| National demand (ND) | Demand met by transmission-connected generation; excludes station load, pumping and exports. | MW (half-hour average) |
| Transmission system demand (TSD) | ND plus station load, pumped storage pumping and interconnector exports. | MW |
| Embedded generation | Wind and solar connected to distribution networks, invisible to the transmission system; it lowers ND. | MW |
| Energy per period | Power x duration: MW x 0.5 h. | MWh |
| Carbon intensity | CO2 emitted per unit of electricity consumed. | gCO2/kWh |
| Wholesale price | GB prices are usually £/MWh; retail tariffs (e.g. Octopus Agile) use p/kWh (x10 to convert). | £/MWh, p/kWh |
| GSP | Grid Supply Point: where the transmission network feeds a distribution network; used for regional data. | - |
| Balancing Mechanism (BM) | NESO's real-time market for adjusting generation and demand; source of curtailment payments. | - |
| Time zone | Store and join in UTC; use Europe/London only for display and calendar features. | - |
