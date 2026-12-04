---
name: uk-energy-data
description: Reference for GB/UK energy datasets and APIs (NESO demand, Elexon BMRS/Insights, Carbon Intensity, Sheffield Solar PV_Live, Octopus Agile prices, Open-Meteo weather) plus GB-specific time-series gotchas. Use when fetching or joining UK electricity, price, carbon or weather data.
---
Starting points only. Endpoints change: before building a fetcher, open the docs link (or ask
the `researcher` subagent) and confirm the current URL, params, limits and licence.

| Source | What | Access | Docs |
|---|---|---|---|
| NESO Data Portal | Historic national demand (ND, TSD), embedded wind/solar, interconnectors, day-ahead demand forecasts, carbon intensity | Free, no key. CKAN API: `https://api.neso.energy/api/3/action/datastore_search?resource_id=<id>` or `datastore_search_sql`; CSV downloads per year | neso.energy/data-portal |
| Elexon Insights Solution (replaced legacy BMRS in 2024) | Generation by fuel type, system prices, imbalance, balancing mechanism | Free, no key. Base `https://data.elexon.co.uk/bmrs/api/v1` | developer.data.elexon.co.uk |
| Carbon Intensity API (NESO + partners) | National/regional carbon intensity and generation mix, half-hourly, incl. forecasts | Free, no key. Base `https://api.carbonintensity.org.uk` | carbon-intensity.github.io/api-definitions |
| Sheffield Solar PV_Live | GB solar PV outturn estimates, national / GSP / PES region, half-hourly | Free. Base `https://api.pvlive.uk/pvlive/api/v4/`; python package `pvlive-api` | solar.sheffield.ac.uk/pvlive |
| Octopus Energy | Agile / Tracker half-hourly unit rates by region (tariff code suffix A-P) | Product/rate endpoints need no key. Base `https://api.octopus.energy/v1/products/` | developer.octopus.energy |
| Open-Meteo | Historical (ERA5-based) and forecast weather: temperature, wind, cloud cover, irradiance | Free for non-commercial use, no key. Archive: `https://archive-api.open-meteo.com/v1/archive` | open-meteo.com/en/docs |

## Fetcher pattern
- One module per source in `src/<package>/sources/<name>.py` with a `fetch(start, end) -> DataFrame`
  that pages through date ranges, retries with backoff, and caches raw responses to
  `data/raw/<source>/` (parquet). Re-runs read the cache instead of hitting the API.
- Test the parser on a tiny saved JSON/CSV fixture in `tests/fixtures/`, not against the live API.
- Record source, licence and attribution in `docs/DATA.md` (Elexon data needs a "Contains BMRS
  data © Elexon Limited" style attribution; check each source's terms).

## GB time-series gotchas
- **Settlement periods**: 48 half-hours per day, numbered 1-48 from 00:00 local time. Clock-change
  days have 46 (March) or 50 (October). Convert (date, period) to a UTC timestamp explicitly;
  never assume 48.
- **Timezones**: store and join in UTC; convert to Europe/London only for display and for
  calendar features (hour of day, weekday, holidays).
- **Units**: demand and generation are usually MW averaged over the half-hour; energy per period
  is MW x 0.5 = MWh. Prices in £/MWh vs p/kWh (Octopus) differ by a factor of 10.
- **Demand definitions**: ND (national demand) excludes station load, pumping and exports; TSD
  includes them. Embedded solar/wind is behind the meter and *reduces* metered demand - model it
  explicitly for summer middays.
- **Holidays and events**: use England & Wales bank holidays; big TV events (football) cause
  half-time demand spikes ("TV pickup").
