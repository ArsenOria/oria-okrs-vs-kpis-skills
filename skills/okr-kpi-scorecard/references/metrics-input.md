# OKR and KPI input format

Supply a UTF-8 JSON object with `as_of`, `objective`, `key_results` and `kpis`. `objective` has `id`, `title`, `start` and `end`. Dates use `YYYY-MM-DD`. The start and end dates are inclusive. Use unique IDs with 1–48 ASCII letters, digits, hyphens or underscores, starting with a letter or digit.

## Key results

Each key result has `id`, `metric`, `unit`, `direction` (`increase` or `decrease`), `baseline`, `target`, `baseline_source`, `target_source`, `max_age_days` and `observed`. Record the desired outcome and its measurable change separately from tasks. Coincident or direction-incompatible baseline and target values leave progress unavailable. Progress is `(reading − baseline) / (target − baseline) × 100`. The output retains observed progress below 0% or above 100%. The display rounds to one decimal place, with halves away from zero. The status uses the unrounded comparison. A displayed 100.0% can still be Target pending if the exact reading falls short of its target.

## KPIs

Each KPI has `id`, `metric`, `unit`, `guardrail`, `max_age_days` and `observed`. The guardrail has `min`, `max` and `source`. Supply at least one bound. Bounds are inclusive and a minimum greater than its maximum is invalid for evaluation. This format distinguishes a specific objective-period change from an ongoing guardrail. Teams can set targets for KPIs too. Use separate records if the same measure serves both purposes.

## Observations

For either record type, `observed` is null or an object with `value`, `date` and `source`. The reading fields, baseline, target, guardrail bounds and source locators accept null when their values are unknown. Non-null sources use nonempty one-line locators from the supplied data. Every numeric value uses a finite JSON number with at most 100 decimal digits and exponent between −100 and 100. `max_age_days` is a nonnegative integer. A source-backed reading is fresh if its date is no later than `as_of` and at most `max_age_days` earlier. Key-result readings must also fall in the objective period. Missing fields are kept as evidence gaps. The audit preserves supplied candidate readings, including stale observations. Check the original records before external sharing.

[Google's OKR Playbook](https://www.whatmatters.com/resources/google-okr-playbook) · [GOV.UK performance metrics](https://www.gov.uk/service-manual/measuring-success/how-to-set-performance-metrics-for-your-service)
