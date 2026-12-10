"""Summarize already-mapped exports conservatively; never infer column definitions."""
import math
from collections import defaultdict
from statistics import mean, median

from . import RailsError
from .schema import instant


def summarize(dataset):
    """Dataset shape is documented in analytics-format.md; input parsing belongs to the host."""
    required = {"schema_version", "column_mapping", "metric_definitions", "rows"}
    if not isinstance(dataset, dict) or set(dataset) != required or dataset["schema_version"] != 1:
        raise RailsError("Invalid normalized analytics dataset")
    if not isinstance(dataset["column_mapping"], dict) or not isinstance(dataset["metric_definitions"], dict) or not isinstance(dataset["rows"], list):
        raise RailsError("Analytics mapping/definitions must be objects and rows an array")
    groups = defaultdict(list)
    definitions = dataset["metric_definitions"]
    if any(not isinstance(value, str) or not value.strip() for value in definitions.values()):
        raise RailsError("Every metric definition must be a nonempty description with units")
    for row in dataset["rows"]:
        fields = {"post_key", "published_at", "observed_at", "window_kind", "period_start", "period_end", "metrics"}
        if not isinstance(row, dict) or set(row) != fields or not isinstance(row["post_key"], str) or not row["post_key"]:
            raise RailsError("Malformed normalized analytics row")
        instant(row["observed_at"])
        if row["published_at"] is not None:
            instant(row["published_at"])
        if row["window_kind"] not in ("snapshot", "interval"):
            raise RailsError("window_kind must be snapshot or interval")
        if not isinstance(row["metrics"], dict) or set(row["metrics"]) - set(definitions):
            raise RailsError("Every metric must have an explicit definition")
        for value in row["metrics"].values():
            if value is not None and (type(value) not in (int, float) or not math.isfinite(value) or value < 0):
                raise RailsError("Metrics must be finite nonnegative numbers or null")
        if row["window_kind"] == "interval":
            from datetime import date
            try:
                start, end = date.fromisoformat(row["period_start"]), date.fromisoformat(row["period_end"])
            except (ValueError, TypeError):
                raise RailsError("Interval rows require ISO period dates")
            if end < start:
                raise RailsError("Analytics period is reversed")
        elif row["period_start"] is not None or row["period_end"] is not None:
            raise RailsError("Cumulative snapshots use null period boundaries")
        key = (row["post_key"], row["window_kind"], row["period_start"], row["period_end"])
        groups[key].append(row)
    retained, warnings = [], []
    for key, rows in groups.items():
        rows.sort(key=lambda r: instant(r["observed_at"]))
        latest = rows[-1]
        if any(r["metrics"] != latest["metrics"] for r in rows if instant(r["observed_at"]) == instant(latest["observed_at"])):
            raise RailsError("Conflicting observations at the same timestamp require user resolution")
        retained.append(latest)
    for i, row in enumerate(retained):
        for other in retained[i + 1:]:
            if row["post_key"] == other["post_key"] and row["window_kind"] == other["window_kind"] == "interval":
                if max(row["period_start"], other["period_start"]) <= min(row["period_end"], other["period_end"]):
                    warnings.append(f"Overlapping intervals for {row['post_key']}; no cross-window totals calculated")
    cohorts = defaultdict(list)
    for row in retained:
        cohorts[(row["window_kind"], row["period_start"], row["period_end"])].append(row)
    summaries = []
    for key, rows in cohorts.items():
        stats = {}
        for metric in definitions:
            values = [r["metrics"].get(metric) for r in rows if r["metrics"].get(metric) is not None]
            stats[metric] = {"n": len(values), "missing": len(rows) - len(values),
                "mean": mean(values) if values else None, "median": median(values) if values else None}
        summaries.append({"window_kind": key[0], "period_start": key[1], "period_end": key[2],
                          "posts": len(rows), "metrics": stats})
    if any(r["window_kind"] == "snapshot" for r in retained):
        warnings.append("Snapshot post ages and observation dates can differ; do not infer timing effects from these aggregates")
    if len({r["post_key"] for r in retained}) < 10:
        warnings.append("Small sample: findings are exploratory, with no causal or statistical significance claim")
    return {"input_rows": len(dataset["rows"]), "retained_rows": len(retained),
            "deduplicated_rows": len(dataset["rows"]) - len(retained),
            "cohorts": summaries, "warnings": list(dict.fromkeys(warnings)), "rows": retained}
