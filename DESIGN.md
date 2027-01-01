# AgentWeather: design decisions

Location: Karachi (lat 24.8607, lon 67.0011). All timestamps stored in UTC.
Deadline: 11 Jan 2027.

## 1. Data sources

| Metric | Live source | Backfill source | Notes |
|---|---|---|---|
| AQI (US 0-500) | Open-Meteo Air Quality (`us_aqi`) | Same (confirmed back to at least Nov 2022) | Supervisor requires the US AQI scale |
| PM2.5, PM10 | Open-Meteo AQ + OpenWeather Air Pollution | Open-Meteo AQ; OpenWeather history (hourly, from Nov 2020, chunked requests) | Kept as separate columns per source |
| Temperature (C) | Open-Meteo | Open-Meteo Historical Forecast API | |
| Precipitation (mm) | Open-Meteo | Open-Meteo Historical Forecast API | Summed within the hour, never averaged |
| Rain probability (%) | Open-Meteo | Open-Meteo Historical Forecast API | Only available from about May 2024 |
| Humidity (%) | Open-Meteo | Open-Meteo Historical Forecast API | |
| UV index | Open-Meteo | Open-Meteo Historical Forecast API | Archive endpoint returns null; HF API has it from 2021 |
| Wind speed / direction | Open-Meteo | Open-Meteo Historical Forecast API | km/h and degrees |
| OpenWeather weather | Live logging only | None (history is paid) | Cross-check, not a training feature |
| AQICN | Not used | Not used | No live Karachi station (see issues) |

## 2. Issues found and fixes (for the report)

1. **AQICN has no live Karachi data.** The city feed returns the Karachi US Consulate station with a last update of 2025-03-04. The geo feed falls back to a station in Ahmedabad, India. A bounding-box search over Karachi returned 0 stations, while a control box over Ahmedabad returned 9, so the request itself works. Fix: AQICN excluded, documented.
2. **Open-Meteo archive endpoint returns null for UV and rain probability.** Fix: use the Historical Forecast API, which has both. Archive and Historical Forecast matched exactly on temperature, humidity, precipitation and wind in every period tested.
3. **Live endpoint and Historical Forecast match** for recent past hours (mean abs diff 0.0 on five variables), so live and backfilled features are consistent. Future hours from the live endpoint are real forecasts and must never be stored as observations.
4. **OpenWeather weather history needs a paid plan.** Fix: OpenWeather weather is logged live only.
5. **Unit mismatch:** OpenWeather wind is m/s with `units=metric`, Open-Meteo is km/h. Convert before comparing.
6. **OpenWeather omits the `rain` field when dry.** Rule: missing rain = 0.0 (not an imputed gap).
7. **Wind direction is circular** (359 and 1 degrees are neighbours). Use sin/cos components for features, interpolation and modelling.
8. **Source disagreement on particulates.** Over 312 hours: PM2.5 means agree (28.4 vs 27.7 ug/m3) but hourly correlation is only 0.40; PM10 differs in level (62.0 vs 36.8) with correlation 0.28. No timestamp offset (best lag no better than lag 0). An earlier 48-hour comparison showed a misleading negative correlation, a small-sample artifact. No ground-truth station exists for Karachi, so both are modelled estimates.
9. Open-Meteo Historical Forecast API has no rain probability for 2024-12-03 19:00 → 2024-12-06 14:00 UTC (68 h). Exceeds the 24 h imputation limit, so excluded from training for that target. Other variables unaffected

## 3. Decisions

| Decision | Choice | Reason |
|---|---|---|
| Fusion strategy | Open-Meteo is primary for all six metrics. OpenWeather pollutants are kept as **separate columns** | Averaging would blend quantities that disagree; a priority fallback would make the series jump. Satisfies "keep both as separate features" |
| AQI target | Open-Meteo `us_aqi` | Supervisor requirement; available live and historical, no self-computation needed |
| Time grain | Hourly, UTC, top of the hour | One row per hour; Karachi is UTC+5 for display only |
| Alignment rules | Sum precipitation, circular mean for wind direction, mean for the rest | Different variables aggregate differently |
| Forecast horizon | One value per metric at t+24h | Targets made by shifting 24h. To confirm with supervisors |
| Rain target | Open-Meteo `precipitation_probability` at t+24h. Extra column `rained` (precip > 0.1 mm) for evaluation | Supervisor guidance; the event column lets us check the probability against reality |
| Backfill window | 2024-05-01 to yesterday | Limited by rain probability availability; includes 2 monsoon seasons |
| Live overwrite | Each hourly run overwrites the last 6 hours | Absorbs small revisions to recent hours |

### Imputation (documented rule)
- Gap of 1-3 hours: interpolate (log scale for PM2.5). Wind direction via sin/cos.
- Gap of 4-24 hours: same hour yesterday (or the Open-Meteo value if available).
- Gap over 24 hours: dropped from training.
- Live runs may only use past values (forward-fill or same hour yesterday), never interpolation that needs future points.
- Every imputed value sets an `is_imputed` flag. **Imputed target values are never used for training.**
- Validation: hide known values, impute them, and measure the error; also check that imputation does not flatten high-AQI peaks.
- Expected reality: Open-Meteo data has almost no gaps, so imputation matters mainly for API outages and OpenWeather columns.

## 4. Open items to verify

- [✓] Does the Historical Forecast API return yesterday and today, or does it lag? If it lags, the hourly job reads `past_days` from the regular forecast endpoint (proven identical). -> HF API is fresh but includes future hours; pipeline filters to hours before the current UTC hour.
- [ ] Which EPA breakpoint table does Open-Meteo use for `us_aqi` (the PM2.5 breakpoints changed in 2024)? State it in the report.
- [ ] Is OpenWeather history going to be backfilled for model features? If not, store it as raw observations only and say so.
- [ ] Confirm the forecast horizon interpretation (single value at +24h vs a 24-hour curve) with supervisors.
- [ ] Attribution: the dashboard must show "Weather data by Open-Meteo.com" (CC BY 4.0).

## 5. Layout in Hopsworks

| Feature group | Contents |
|---|---|
| `raw_observations` | One row per UTC hour; Open-Meteo and OpenWeather columns prefixed by source |
| `features` | Time features, rolling means, rates of change, wind sin/cos, `is_imputed` flags, t+24h targets (empty for the newest 24 hours) |
| `forecasts` | Forecast ledger: time, metric, forecast, model version |
| `agent_call_log`, `failure_log`, `drift_log` | As specified in the brief |

Feature groups use stream=True: direct Delta writes from outside the cluster fail, so writes go through the message queue (~2 min per write).

## 6. Report notes

- Dataset approach: Open-Meteo as primary, as above.
- Live logs will cover only the period between hourly-job start and submission; drift and agent behaviour evidence will therefore be limited, and the report will say so.
