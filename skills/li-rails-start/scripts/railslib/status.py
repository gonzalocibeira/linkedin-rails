"""Read-only dashboard. Validation warnings never repair or advance state."""
from collections import Counter
from datetime import datetime, timezone

from . import RailsError
from .calendar import expand
from .documents import validate_workspace
from .proposals import find_proposal, proposal_root, read_post
from .schema import instant, local_instant
from .workspace import load, unfinished


def dashboard(root, weeks=2):
    data, _, path = load(root)
    warnings = []
    try:
        validate_workspace(data, root)
    except (RailsError, OSError, UnicodeError) as exc:
        warnings.append(str(exc))
    posts = data["posts"]
    pending = []
    for manifest in sorted(proposal_root(root).glob("*/manifest.json")):
        try:
            value, _ = find_proposal(manifest)
            applied = {i for app in value["applications"] for i in app["item_ids"]}
            remaining = [i["id"] for i in value["items"] if i["id"] not in applied]
            if remaining:
                pending.append({"id": value["id"], "scope": value["scope"], "items": remaining,
                                "path": str(manifest.parent), "summary": value["summary"]})
        except (RailsError, OSError, KeyError) as exc:
            warnings.append(f"Temporary proposal {manifest.parent.name}: {exc}")
    calendar = None
    if data["schedule"]["configured"]:
        try:
            calendar = expand(data, weeks)
        except RailsError as exc:
            warnings.append(str(exc))
    formats, pillars, topics = Counter(), Counter(), Counter()
    post_checks = []
    for entry in posts:
        try:
            post, _ = read_post(root, entry)
            formats[post["post"]["format"]] += 1
            pillars[post["post"]["pillar_id"] or "unassigned"] += 1
            topics[post["post"]["internal_title"].strip().casefold()] += 1
            if post["post"]["asset_requirement"] == "required" and not post["assets"]:
                post_checks.append({"post_id": entry["id"], "issue": "required assets missing"})
        except (RailsError, OSError, UnicodeError) as exc:
            post_checks.append({"post_id": entry["id"], "issue": str(exc)})
    next_actions = []
    if not data["schedule"]["configured"]:
        next_actions.append("li-rails-set-schedule")
    if pending or any(p["status"] == "draft" for p in posts):
        next_actions.append("li-rails-review")
    if post_checks:
        next_actions.append("li-rails-asset")
    if any(p["status"] == "ready" for p in posts):
        next_actions.append("li-rails-post-schedule")
    if not data["ideas"]:
        next_actions.append("li-rails-ideas")
    ages = [{"id": run["id"], "days_old": max(0, (datetime.now(timezone.utc) - instant(run["completed_at"])).days)}
            for run in data["research"]["runs"]]
    upcoming, overdue = [], []
    now = datetime.now(timezone.utc)
    for entry in posts:
        if entry["planned_for"] and entry["status"] not in ("published", "archived"):
            planned = entry["planned_for"]
            try:
                at = local_instant(planned["local_datetime"], planned["timezone"])
                (upcoming if at >= now else overdue).append((at, entry))
            except RailsError as exc:
                warnings.append(f"{entry['id']}: {exc}")
    receipts = []
    for receipt in (path.parent / ".rails/receipts").glob("*.json"):
        from .documents import strict_json
        result = strict_json(receipt.read_text(encoding="utf-8"))
        entry = next((p for p in posts if p["id"] == result["post_id"]), None)
        covered = entry and (entry["status"] == result["state"] or
            (entry["status"] in ("published", "archived") and entry["remote"] is not None))
        if not covered:
            receipts.append(str(receipt))
    return {"workspace": str(path.parent), "username": data["meta"]["username"],
        "revision": data["meta"]["revision"], "warnings": warnings,
        "knowledge_gaps": data["knowledge"]["unknowns"],
        "profile_completeness": {"linkedin_url": bool(data["profile"]["linkedin_url"]),
            "voice_language": bool(data["voice"]["language"]), "goals": bool(data["strategy"]["goals"]),
            "audiences": bool(data["strategy"]["audiences"]), "pillars": bool(data["strategy"]["pillars"])},
        "post_counts": {s: sum(p["status"] == s for p in posts)
                        for s in ("draft", "ready", "scheduled", "published", "archived")},
        "upcoming_posts": [entry for _, entry in sorted(upcoming, key=lambda pair: pair[0])],
        "overdue_posts": [entry for _, entry in sorted(overdue, key=lambda pair: pair[0])],
        "calendar": calendar, "pending_proposals": pending, "post_checks": post_checks,
        "distribution_scope": "all saved posts", "format_distribution": dict(formats), "pillar_distribution": dict(pillars),
        "category_distribution": dict(Counter(s["category"] for s in data["schedule"]["slots"])),
        "repeated_titles": [title for title, count in topics.items() if count > 1],
        "evergreen_ideas": [i["id"] for i in data["ideas"] if i["status"] == "backlog" and i["expires_on"] is None],
        "active_experiments": [e for e in data["experiments"] if e["status"] == "active"],
        "research_age": ages, "unfinished_transactions": [j["id"] for _, j in unfinished(root)],
        "unreconciled_receipts": receipts, "next_skills": list(dict.fromkeys(next_actions))}
