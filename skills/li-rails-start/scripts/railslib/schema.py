"""The v1 shapes, defaults, and cross-record invariants."""
import copy
import re
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from . import RailsError


def nullable(spec):
    return ("nullable", spec)


def array(spec):
    return ("array", spec)


def enum(*values):
    return ("enum", values)


TEXT = nullable(str)
STRINGS = array(str)
REF = {"source_id": str, "locator": TEXT}
REFS = array(REF)
FORMATS = enum("text", "image", "multi_image", "gif", "document")
SHARING = enum("public", "context_only", "ask")
PLANNED = {"slot_id": TEXT, "local_datetime": str, "timezone": str}
REMOTE = {"publish_at_utc": TEXT, "published_at_utc": TEXT, "post_url": TEXT,
          "confirmed_at": str, "evidence_ref": str}
RULE = {"id": str, "instruction": str,
        "scope": {"kind": enum("global", "pillar", "format", "post"), "ref": TEXT},
        "source_refs": REFS}
SOURCE = {"id": str, "kind": enum("profile_export", "cv", "analytics_export",
          "activity_export", "agent_export", "user_input", "writing_sample", "web", "asset"),
          "label": str, "origin": str, "captured_at": str, "as_of": TEXT,
          "period_start": TEXT, "period_end": TEXT, "sha256": TEXT, "sharing": SHARING}
FACT = {"id": str, "kind": str, "text": str, "event_date": TEXT, "source_refs": REFS,
        "evidence_status": enum("supplied", "corroborated", "needs_confirmation"), "sharing": SHARING}
IDEA = {"id": str, "title": str, "angle": str, "pillar_id": TEXT, "audience_id": TEXT,
        "fact_ids": STRINGS, "source_refs": REFS, "suggested_format": nullable(FORMATS),
        "timeliness": TEXT, "expires_on": TEXT,
        "status": enum("backlog", "selected", "used", "archived"), "post_ids": STRINGS}
POST = {"id": str, "path": str,
        "status": enum("draft", "ready", "scheduled", "published", "archived"),
        "idea_ids": STRINGS, "planned_for": nullable(PLANNED),
        "ready_approval_id": TEXT, "remote": nullable(REMOTE)}
APPROVAL = {"id": str, "proposal_id": str, "scope": enum("save", "editorial", "schedule"),
            "item_ids": STRINGS, "bundle_sha256": str,
            "material_hashes": ("mapping", str), "approved_at": str, "user_instruction": str}
CHANGE = {"revision": int, "at": str, "proposal_id": str, "summary": str,
          "section_keys": STRINGS, "item_ids": STRINGS}

SECTIONS = {
    "meta": {"schema_version": int, "workspace_id": str, "username": str,
             "revision": int, "created_at": str, "updated_at": str},
    "profile": {"display_name": str, "linkedin_url": TEXT, "headline": TEXT,
                "location": TEXT, "about": TEXT,
                "career": array({"id": str, "title": str, "organization": str,
                    "period": TEXT, "description": TEXT, "source_refs": REFS}),
                "education": array({"id": str, "qualification": str, "institution": str,
                    "period": TEXT, "source_refs": REFS}),
                "skills": STRINGS, "source_refs": REFS},
    "strategy": {"positioning": TEXT,
        "goals": array({"id": str, "description": str, "priority": enum("primary", "secondary"),
                        "success_measure": TEXT, "horizon": TEXT}),
        "audiences": array({"id": str, "description": str, "needs": STRINGS, "language": TEXT}),
        "pillars": array({"id": str, "name": str, "perspective": TEXT,
                          "audience_ids": STRINGS, "fact_ids": STRINGS})},
    "voice": {**{key: TEXT for key in ("language", "locale", "register", "technical_depth",
        "rhythm", "humor", "length_guidance", "formatting", "emoji_policy", "hashtag_policy", "cta_policy")},
        "sample_source_ids": STRINGS, "rules": array(RULE)},
    "visuals": {"preferred_formats": array(FORMATS), "styles": STRINGS,
                "palette": STRINGS, "typography": STRINGS,
                "reference_asset_paths": STRINGS, "rules": array(RULE)},
    "sharing": {"default_visibility": SHARING, "excluded_topics": STRINGS,
                "private_entities": STRINGS, "redaction_rules": STRINGS, "retain_original_exports": bool},
    "sources": array(SOURCE),
    "knowledge": {"facts": array(FACT),
        "stories": array({"id": str, "summary": str, "fact_ids": STRINGS, "possible_angles": STRINGS}),
        "unknowns": STRINGS},
    "schedule": {"configured": bool, "timezone": TEXT, "week_start": enum("monday"),
        "slots": array({"id": str, "weekday": int, "local_time": str, "category": str,
                        "preferred_pillar_ids": STRINGS, "preferred_format": nullable(FORMATS), "brief": TEXT}),
        "date_overrides": array({"id": str, "slot_id": str, "local_date": str,
            "action": enum("skip", "replace"), "replacement_time": TEXT, "brief": TEXT})},
    "ideas": array(IDEA), "posts": array(POST),
    "research": {
        "runs": array({"id": str, "report_path": str, "source_ids": STRINGS, "completed_at": str}),
        "findings": array({"id": str, "text": str, "source_refs": REFS, "pillar_ids": STRINGS,
            "checked_at": str, "confidence": enum("high", "medium", "low"),
            "status": enum("active", "superseded"), "supersedes_id": TEXT})},
    "analytics": {
        "imports": array({"id": str, "source_ids": STRINGS, "normalized_path": str,
            "report_path": str, "period_start": TEXT, "period_end": TEXT,
            "imported_at": str, "row_count": int, "available_metrics": STRINGS,
            "metric_definitions": ("mapping", str)}),
        "insights": array({"id": str, "finding": str, "import_ids": STRINGS, "post_ids": STRINGS,
            "sample_size": int, "recommendation": str, "limitations": STRINGS})},
    "experiments": array({"id": str, "hypothesis": str, "change": str, "metric": str,
        "baseline": TEXT, "start_on": TEXT, "end_on": TEXT, "post_ids": STRINGS,
        "status": enum("proposed", "active", "completed", "cancelled"), "result": TEXT}),
    "approvals": array(APPROVAL), "changes": array(CHANGE),
}

POST_META = {"schema_version": int, "post_id": str, "content_revision": int,
    "internal_title": str, "language": str, "pillar_id": TEXT, "audience_id": TEXT,
    "idea_ids": STRINGS, "fact_ids": STRINGS, "source_refs": REFS, "format": FORMATS,
    "asset_requirement": enum("none", "optional", "required"),
    "visibility": enum("anyone", "connections"), "locked_text": STRINGS}
ASSET = {"asset_id": str, "path": str, "sha256": str,
    "media_type": enum("image/png", "image/jpeg", "image/gif", "application/pdf"),
    "byte_size": int, "width": nullable(int), "height": nullable(int),
    "page_count": nullable(int), "duration_ms": nullable(int),
    "alt_text": TEXT, "document_title": TEXT, "quality_checks": STRINGS}
POST_NOTES = {"fact_checks": STRINGS, "unresolved_questions": STRINGS, "source_notes": STRINGS,
              "visual_checks": STRINGS, "revision_explanations": STRINGS}

DEFAULTS = {
    "meta": {"schema_version": 1, "workspace_id": None, "username": None,
             "revision": 1, "created_at": None, "updated_at": None},
    "profile": {"display_name": None, "linkedin_url": None, "headline": None,
                "location": None, "about": None, "career": [], "education": [], "skills": [], "source_refs": []},
    "strategy": {"positioning": None, "goals": [], "audiences": [], "pillars": []},
    "voice": {**{key: None for key in SECTIONS["voice"] if key not in ("sample_source_ids", "rules")},
              "sample_source_ids": [], "rules": []},
    "visuals": {key: [] for key in SECTIONS["visuals"]},
    "sharing": {"default_visibility": "ask", "excluded_topics": [], "private_entities": [],
                "redaction_rules": [], "retain_original_exports": False},
    "sources": [], "knowledge": {"facts": [], "stories": [], "unknowns": []},
    "schedule": {"configured": False, "timezone": None, "week_start": "monday", "slots": [], "date_overrides": []},
    "ideas": [], "posts": [], "research": {"runs": [], "findings": []},
    "analytics": {"imports": [], "insights": []}, "experiments": [], "approvals": [], "changes": [],
}


def blank_contract():
    return copy.deepcopy(DEFAULTS)


def shape(value, spec, path="contract"):
    if isinstance(spec, dict):
        if not isinstance(value, dict):
            raise RailsError(f"{path}: expected object")
        missing, extra = set(spec) - set(value), set(value) - set(spec)
        if missing or extra:
            raise RailsError(f"{path}: missing keys {sorted(missing)}, unknown keys {sorted(extra)}")
        for key, child in spec.items():
            shape(value[key], child, f"{path}.{key}")
    elif isinstance(spec, tuple):
        kind, child = spec
        if kind == "nullable":
            if value is not None:
                shape(value, child, path)
        elif kind == "enum":
            if value not in child or not isinstance(value, str):
                raise RailsError(f"{path}: expected one of {child}")
        elif kind == "array":
            if not isinstance(value, list):
                raise RailsError(f"{path}: expected array")
            for i, item in enumerate(value):
                shape(item, child, f"{path}[{i}]")
        elif kind == "mapping":
            if not isinstance(value, dict):
                raise RailsError(f"{path}: expected mapping")
            for key, item in value.items():
                shape(item, child, f"{path}.{key}")
    elif type(value) is not spec:
        raise RailsError(f"{path}: expected {spec.__name__}")


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def instant(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset().total_seconds() != 0:
            raise ValueError()
        return parsed
    except (ValueError, TypeError, AttributeError):
        raise RailsError(f"Expected a UTC timestamp, got {value!r}")


def local_instant(value, zone):
    """Reject gaps and folds: choosing an offset requires a new explicit local time."""
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", value):
            raise ValueError("Expected YYYY-MM-DDTHH:MM:SS local_datetime")
        local = datetime.fromisoformat(value)
        if local.tzinfo is not None:
            raise ValueError("local_datetime must not include an offset")
        tz = ZoneInfo(zone)
    except (ValueError, TypeError, ZoneInfoNotFoundError) as exc:
        raise RailsError(f"Invalid local date/time or IANA zone: {value!r}, {zone!r}: {exc}")
    candidates = {}
    for fold in (0, 1):
        aware = local.replace(tzinfo=tz, fold=fold)
        utc = aware.astimezone(timezone.utc)
        if utc.astimezone(tz).replace(tzinfo=None) == local:
            candidates[utc] = aware
    if len(candidates) != 1:
        raise RailsError(f"{value} in {zone} is {'nonexistent' if not candidates else 'ambiguous'}; choose another local time")
    return next(iter(candidates))


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def validate_contract(data):
    shape(data, SECTIONS)
    meta = data["meta"]
    if meta["schema_version"] != 1:
        raise RailsError("Unsupported schema_version; migration requires review")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", meta["username"]):
        raise RailsError("username must be a confirmed lowercase filename-safe identifier")
    if not meta["workspace_id"].strip() or meta["revision"] < 1 or not data["profile"]["display_name"].strip():
        raise RailsError("Confirmed workspace_id, display_name and positive revision required")
    ids = {}
    for record in walk(data):
        if "id" in record:
            rid = record["id"]
            if not re.fullmatch(r"[a-z][a-z0-9]*-[A-Za-z0-9][A-Za-z0-9-]*", rid):
                raise RailsError(f"Invalid stable record ID: {rid}")
            if rid in ids:
                raise RailsError(f"Duplicate ID: {rid}")
            ids[rid] = record
    sets = {
        "source": {r["id"] for r in data["sources"]},
        "fact": {r["id"] for r in data["knowledge"]["facts"]},
        "audience": {r["id"] for r in data["strategy"]["audiences"]},
        "pillar": {r["id"] for r in data["strategy"]["pillars"]},
        "idea": {r["id"] for r in data["ideas"]}, "post": {r["id"] for r in data["posts"]},
        "slot": {r["id"] for r in data["schedule"]["slots"]},
        "import": {r["id"] for r in data["analytics"]["imports"]},
        "finding": {r["id"] for r in data["research"]["findings"]},
        "approval": {r["id"] for r in data["approvals"]},
    }
    for record in walk(data):
        for key, kind in (("sample_source_ids", "source"), ("preferred_pillar_ids", "pillar")):
            if key in record and set(record[key]) - sets[kind]:
                raise RailsError(f"Broken {key} reference")
        for kind in sets:
            for key in (f"{kind}_id", f"{kind}_ids"):
                if key not in record or record[key] is None:
                    continue
                values = record[key] if isinstance(record[key], list) else [record[key]]
                for ref in values:
                    if ref not in sets[kind]:
                        raise RailsError(f"Broken {key} reference: {ref}")
        for key in ("ready_approval_id", "supersedes_id"):
            if record.get(key) is not None:
                target = "approval" if key == "ready_approval_id" else "finding"
                if record[key] not in sets[target]:
                    raise RailsError(f"Broken {key}: {record[key]}")
        for key, value in record.items():
            if value is None:
                continue
            if key in {"created_at", "updated_at", "captured_at", "completed_at", "checked_at", "imported_at",
                       "approved_at", "confirmed_at", "publish_at_utc", "published_at_utc", "at"}:
                instant(value)
            if key in {"as_of", "period_start", "period_end", "event_date", "expires_on", "local_date", "start_on", "end_on"}:
                try:
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                        raise ValueError()
                    date.fromisoformat(value)
                except (ValueError, TypeError):
                    raise RailsError(f"{key}: expected ISO date or null")
            if key in {"sha256", "bundle_sha256"} and not re.fullmatch(r"[0-9a-f]{64}", value):
                raise RailsError(f"{key}: expected lowercase SHA-256")
            if key in {"row_count", "sample_size"} and value < 0:
                raise RailsError(f"{key}: cannot be negative")
        if "period_start" in record and record["period_start"] and record["period_end"]:
            if record["period_start"] > record["period_end"]:
                raise RailsError("period_start exceeds period_end")
    for rules in (data["voice"]["rules"], data["visuals"]["rules"]):
        for rule in rules:
            scope = rule["scope"]
            if scope["kind"] == "global":
                if scope["ref"] is not None:
                    raise RailsError("Global rule scope.ref must be null")
            elif scope["kind"] == "format":
                shape(scope["ref"], FORMATS, "rule.scope.ref")
            elif scope["ref"] not in sets[scope["kind"]]:
                raise RailsError("Broken rule scope.ref")
    schedule = data["schedule"]
    if schedule["configured"]:
        if not schedule["timezone"] or not schedule["slots"]:
            raise RailsError("Configured schedule requires an IANA timezone and at least one slot")
    if schedule["timezone"]:
        try:
            ZoneInfo(schedule["timezone"])
        except (ZoneInfoNotFoundError, ValueError):
            raise RailsError("Unknown IANA timezone; install system timezone data if necessary")
    times = set()
    for slot in schedule["slots"]:
        if slot["weekday"] not in range(1, 8) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", slot["local_time"]):
            raise RailsError("Slots require weekday 1..7 and HH:MM local_time")
        key = (slot["weekday"], slot["local_time"])
        if key in times:
            raise RailsError("Two schedule slots occupy the same weekly time")
        times.add(key)
    overrides = set()
    for override in schedule["date_overrides"]:
        key = (override["slot_id"], override["local_date"])
        if key in overrides:
            raise RailsError("Duplicate date override")
        overrides.add(key)
        slot = next(s for s in schedule["slots"] if s["id"] == override["slot_id"])
        if date.fromisoformat(override["local_date"]).isoweekday() != slot["weekday"]:
            raise RailsError("Override date must match its slot weekday")
        if override["action"] == "replace" and not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", override["replacement_time"] or ""):
            raise RailsError("Replacement override requires HH:MM replacement_time")
        if override["action"] == "skip" and override["replacement_time"] is not None:
            raise RailsError("Skip override replacement_time must be null")
    for post in data["posts"]:
        if post["planned_for"]:
            p = post["planned_for"]
            local_instant(p["local_datetime"], p["timezone"])
        if post["status"] in ("ready", "scheduled", "published") and not post["ready_approval_id"]:
            raise RailsError(f"{post['id']}: publication state requires editorial approval")
        if post["status"] in ("scheduled", "published") and post["remote"] is None:
            raise RailsError(f"{post['id']}: verified remote evidence required")
        if post["status"] == "scheduled" and not post["remote"]["publish_at_utc"]:
            raise RailsError("Scheduled post requires verified publication time")
        if post["status"] == "published" and not post["remote"]["published_at_utc"]:
            raise RailsError("Published post requires observed publication time")
    for fact in data["knowledge"]["facts"]:
        if fact["evidence_status"] != "needs_confirmation" and not fact["source_refs"]:
            raise RailsError("Supplied/corroborated facts require at least one source reference")
    for experiment in data["experiments"]:
        if experiment["start_on"] and experiment["end_on"] and experiment["end_on"] < experiment["start_on"]:
            raise RailsError("Experiment end_on precedes start_on")
        if experiment["status"] == "active" and (not experiment["start_on"] or not experiment["end_on"]):
            raise RailsError("Active experiments require a measurement timeframe")
        if experiment["status"] == "completed" and not experiment["result"]:
            raise RailsError("Completed experiments require a reported result")
    for approval in data["approvals"]:
        if not approval["user_instruction"].strip() or not approval["item_ids"]:
            raise RailsError("Approval must identify selected items and the user's instruction")
        for digest in approval["material_hashes"].values():
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise RailsError("Invalid approved material fingerprint")
        if set(approval["material_hashes"]) - sets["post"]:
            raise RailsError("Approval fingerprints reference missing posts")
    return data
