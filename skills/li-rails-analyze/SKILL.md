---
name: li-rails-analyze
description: Analyze a LinkedIn activity or metrics export for a Rails profile, normalize comparable observations, and propose evidence-backed improvements, topics and measurable experiments for approval.
---

# Analyze activity and metrics

Read the shared [contract](../li-rails-start/references/workspace-contract.md), [approval protocol](../li-rails-start/references/approval-protocol.md), [helper interface](../li-rails-start/references/helper-interface.md), and [analytics format](../li-rails-start/references/analytics-format.md).

Accept an export, optional goal and comparison period. Inspect CSV/XLSX and activity archives with available readers. For archives, inspect names and read selected files without unsafe bulk extraction. If the host cannot read the format, request a readable version; do not claim ingestion or fabricate fields.

Identify actual sheets/headers, units, coverage, timezones, post identities and snapshot versus interval semantics. Preserve the original column mapping and definitions. Match known posts by stable ID or URL; keep uncertain matches separate. External historical posts remain imported activity evidence, not retroactively approved Rails posts.

Normalize to the documented dataset, then run `analytics-summary` as a consistency check. Do not sum overlapping snapshots, substitute zero for missing values or combine incompatible windows. Compare like periods and account for differing post ages. Ratios require known compatible numerators/denominators and a recorded formula; distinguish reported rates from calculated ones.

Return a report covering available data, limitations/sample sizes, useful and weak patterns, supported topic opportunities and concrete experiments. For an experiment specify hypothesis, change, metric, comparison/baseline and timeframe. Correlation or a small sample is not proof of a tactic's effect.

Stage the normalized dataset, report, import record, selected insights, ideas and experiments with explicit dependencies. Schedule/voice changes must be separate selected items showing their exact effects. Wait for approval before saving. Evidence of publication of an existing scheduled Rails post may be recorded only under its stored scheduling approval using `record-result`; do not set remote status with ordinary save operations.
