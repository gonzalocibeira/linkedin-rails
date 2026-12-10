# Activity and metrics normalization

Use host tools to read the actual CSV/XLSX/archive. Inspect sheet names, header rows, source definitions, locale/number formats, coverage and timezone before mapping. Do not infer an absent field or claim the helper is a native Excel/PDF reader. If tools cannot read a supplied file, request a readable export.

Save normalized datasets only through approved artifact operations. A dataset has exactly `schema_version` = 1, `column_mapping` (normalized field to original sheet/header/locator descriptions), `metric_definitions` (metric name to its meaning/unit), and `rows`.

Each row has exactly:

| Field | Meaning |
| --- | --- |
| `post_key` | Stable source ID or normalized LinkedIn URL. Keep uncertain identities separate; do not fuzzy-merge unrelated posts. |
| `published_at` | UTC instant or null when unavailable. |
| `observed_at` | Actual export/as-of UTC instant, resolved from metadata or user confirmation. |
| `window_kind` | `snapshot` (cumulative as of observation) or `interval` (specific reporting period). |
| `period_start`, `period_end` | Inclusive ISO dates for interval rows; both null for cumulative snapshots. |
| `metrics` | Object of explicitly defined metric names to finite nonnegative numbers or null. Missing is not zero. Preserve percentages in a named consistent unit and record it in the definition. |

Keep original rows/text/format/source locators in the accompanying report or retained source, not invented normalized fields. A separate report may map imported post text/format to source keys for topic analysis. Imported external posts do not receive fabricated Rails approval records.

When activity text is available, propose a derived post-text/format index linked from the analysis report. It supports later semantic deduplication even when the user chooses not to copy the raw export. Preserve only the approved relevant material and provenance, and include the companion artifact in the import's review item.

Example:

```json
{
  "schema_version": 1,
  "column_mapping": {"post_key": "Activity!A: Post URL", "impressions": "Activity!C: Impressions"},
  "metric_definitions": {"impressions": "Reported cumulative impressions; count"},
  "rows": [
    {"post_key": "urn:li:activity:fictional-1", "published_at": "2026-11-01T12:00:00Z", "observed_at": "2026-12-01T12:00:00Z", "window_kind": "snapshot", "period_start": null, "period_end": null, "metrics": {"impressions": 250}}
  ]
}
```

## Deduplication and comparisons

Group by post/window kind/period. Keep the latest observation for duplicate cumulative snapshots or repeated identical intervals. Conflicting values at the same observed instant need resolution. The helper does not sum intervals with different boundaries; it flags overlaps and reports separate cohorts. Preserve the dataset's source definitions; incompatible metrics from different exports need separate datasets/cohorts.

Missing metrics remain null/absent, never zero-filled. Cohort summaries disclose per-metric n/missing count, mean and median. Snapshot ages/observation dates can differ. The helper flags small samples under ten posts as exploratory; this is a disclosure heuristic, not a significance test or proof that ten posts is sufficient.

Calculate a ratio only when numerator/denominator definitions and coverage match and denominator is nonzero. Document the exact formula. Keep reported engagement rates separate from calculated rates; do not assume a platform's engagement definition equals a convenient sum. Never divide impressions from one window by reactions from another.

## Report and master updates

The report includes inputs/source locators, column mapping, periods/timezones, metric definitions, excluded/uncertain matches, deduplication, sample sizes, post-age caveats, cohort findings, alternatives and limitations. Distinguish observation, hypothesis and recommendation.

Provide topic opportunities with evidence and measurable experiment proposals: hypothesis, change, metric, baseline/comparison, timeframe and affected posts. Choose comparisons aligned with the approved goal, rather than optimizing an available count simply because it is easy to measure.

Stage the normalized dataset/report/import record together; selected insights/experiments/ideas depend on that import. Actual publication evidence can reconcile an already scheduled Rails post under its stored schedule approval through record-result, without falsely treating the passage of time as proof.
