"""Weekly calendar expansion without silently correcting ambiguous local times."""
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import RailsError
from .schema import local_instant, validate_contract


def expand(data, weeks, start=None, now=None):
    validate_contract(data)
    if type(weeks) is not int or weeks < 1:
        raise RailsError("weeks must be a positive integer")
    schedule = data["schedule"]
    if not schedule["configured"]:
        raise RailsError("No posting schedule; use li-rails-set-schedule first")
    if start is None:
        today = (now or datetime.now(timezone.utc)).astimezone(ZoneInfo(schedule["timezone"])).date()
        start = today + timedelta(days=7 - today.weekday())
    elif isinstance(start, str):
        try:
            start = date.fromisoformat(start)
        except ValueError:
            raise RailsError("start must be an ISO date")
    end = start + timedelta(days=7 * weeks)
    overrides = {(o["slot_id"], o["local_date"]): o for o in schedule["date_overrides"]}
    occupied = {}
    for post in data["posts"]:
        if post["planned_for"] and post["status"] != "archived":
            p = post["planned_for"]
            key = local_instant(p["local_datetime"], p["timezone"])
            if key in occupied:
                raise RailsError("Multiple existing posts occupy one calendar instant; review their dates")
            occupied[key] = post["id"]
    result, seen = [], set()
    for offset in range(7 * weeks):
        day = start + timedelta(days=offset)
        for slot in schedule["slots"]:
            if slot["weekday"] != day.isoweekday():
                continue
            override = overrides.get((slot["id"], day.isoformat()))
            if override and override["action"] == "skip":
                continue
            clock = override["replacement_time"] if override else slot["local_time"]
            local = f"{day.isoformat()}T{clock}:00"
            utc = local_instant(local, schedule["timezone"])
            if utc in seen:
                raise RailsError("Date overrides cause a slot collision")
            seen.add(utc)
            result.append({"slot_id": slot["id"], "local_datetime": local,
                "timezone": schedule["timezone"], "utc": utc.isoformat().replace("+00:00", "Z"),
                "category": slot["category"], "preferred_pillar_ids": slot["preferred_pillar_ids"],
                "preferred_format": slot["preferred_format"],
                "brief": override["brief"] if override and override["brief"] is not None else slot["brief"],
                "existing_post_id": occupied.get(utc)})
    result.sort(key=lambda row: row["utc"])
    return {"start": start.isoformat(), "end_exclusive": end.isoformat(), "weeks": weeks, "slots": result}
