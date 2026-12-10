"""Lossless managed-block updates and exact post publication fingerprints."""
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

from . import RailsError
from .schema import SECTIONS, POST_META, POST_NOTES, ASSET, array, shape, validate_contract

HEADINGS = dict(zip(SECTIONS, ("Metadata", "Profile", "Strategy", "Voice", "Visual identity",
    "Sharing boundaries", "Sources", "Knowledge", "Posting schedule", "Idea backlog", "Post index",
    "Research", "Analytics", "Experiments", "Approvals", "Change history")))
MARKER = re.compile(r"<!-- li-rails:([a-z][a-z_-]*) -->")


def json_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise RailsError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    try:
        return json.loads(text, object_pairs_hook=pairs,
                          parse_constant=lambda s: (_ for _ in ()).throw(RailsError(f"Invalid JSON constant {s}")))
    except (ValueError, TypeError) as exc:
        raise RailsError(f"Invalid JSON: {exc}")


def blocks(text, expected):
    found = {}
    for marker in MARKER.finditer(text):
        key = marker.group(1)
        if key not in expected or key in found:
            raise RailsError(f"Unknown or duplicate managed block: {key}")
        fence = re.match(r"\n(`{3,})(json|text)\n", text[marker.end():])
        if not fence:
            raise RailsError(f"{key}: expected a fenced json/text block immediately after marker")
        start = marker.end() + fence.end()
        close = re.search(r"^" + re.escape(fence.group(1)) + r"[ \t]*$", text[start:], re.MULTILINE)
        if close is None:
            raise RailsError(f"{key}: unclosed fence")
        end = start + close.start()
        if end <= start or text[end - 1] != "\n":
            raise RailsError(f"{key}: block must end with a newline")
        raw = text[start:end - 1]  # Exactly one framing newline; copy whitespace is otherwise untouched.
        value = strict_json(raw) if fence.group(2) == "json" else raw
        required_language = "text" if key == "copy" else "json"
        if fence.group(2) != required_language:
            raise RailsError(f"{key}: requires {required_language} fence")
        found[key] = (value, start, end)
    if set(found) != set(expected):
        raise RailsError(f"Missing managed blocks: {sorted(set(expected) - set(found))}")
    # A marker embedded in a managed value would make parsing ambiguous.
    spans = [(start, end) for _, start, end in found.values()]
    for marker in MARKER.finditer(text):
        if any(start <= marker.start() < end for start, end in spans):
            raise RailsError("Managed marker embedded inside another managed block")
    return found


def parse_contract(text):
    return {key: entry[0] for key, entry in blocks(text, SECTIONS).items()}


def render_contract(data, original=None):
    if original is not None:
        parsed = blocks(original, SECTIONS)
        for key, (_, start, end) in sorted(parsed.items(), key=lambda item: item[1][1], reverse=True):
            raw = json.dumps(data[key], ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            original = original[:start] + raw + original[end:]
        return original
    result = [f"# LinkedIn Rails — {data['meta']['username'] or '<username>'}\n"]
    for key in SECTIONS:
        raw = json.dumps(data[key], ensure_ascii=False, indent=2, allow_nan=False)
        result.append(f"\n## {HEADINGS[key]}\n<!-- li-rails:{key} -->\n```json\n{raw}\n```\n")
    return "".join(result)


def parse_post(text):
    data = {k: v[0] for k, v in blocks(text, ("post", "copy", "assets", "notes")).items()}
    shape(data["post"], POST_META, "post")
    shape(data["assets"], array(ASSET), "assets")
    shape(data["notes"], POST_NOTES, "notes")
    if data["post"]["schema_version"] != 1 or data["post"]["content_revision"] < 1:
        raise RailsError("Unsupported post schema or invalid content revision")
    if not data["copy"].strip() or not data["post"]["language"].strip():
        raise RailsError("Post requires complete copy and a language")
    for locked in data["post"]["locked_text"]:
        if locked not in data["copy"]:
            raise RailsError(f"Locked wording missing: {locked!r}")
    asset_ids = [asset["asset_id"] for asset in data["assets"]]
    if len(set(asset_ids)) != len(asset_ids):
        raise RailsError("Duplicate asset_id")
    if data["post"]["asset_requirement"] == "none" and data["assets"]:
        raise RailsError("asset_requirement none conflicts with attachments")
    for asset in data["assets"]:
        if not re.fullmatch(r"[0-9a-f]{64}", asset["sha256"]):
            raise RailsError("Invalid attachment SHA-256")
        for field in ("byte_size", "width", "height", "page_count", "duration_ms"):
            if asset[field] is not None and asset[field] <= 0:
                raise RailsError(f"Asset {field} must be positive when present")
    return data


def render_post(data):
    parts = [f"# {data['post']['internal_title']}\n"]
    for key, title in (("post", "Metadata"), ("copy", "Copy"), ("assets", "Assets"), ("notes", "Review notes")):
        raw = data[key] if key == "copy" else json.dumps(data[key], ensure_ascii=False, indent=2, allow_nan=False)
        fence = "`" * max(3, max((len(m.group(0)) + 1 for m in re.finditer(r"`+", raw)), default=3))
        parts.append(f"\n## {title}\n<!-- li-rails:{key} -->\n{fence}{'text' if key == 'copy' else 'json'}\n{raw}\n{fence}\n")
    return "".join(parts)


def safe_path(root, relative, internal=False):
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise RailsError(f"Invalid managed path: {relative!r}")
    p = PurePosixPath(relative)
    if str(p) != relative or p.is_absolute() or any(part in ("..", ".") for part in relative.split("/")) or ":" in p.parts[0]:
        raise RailsError(f"Managed path escapes workspace: {relative}")
    if not internal and p.parts[0] == ".rails":
        raise RailsError(".rails is reserved for helper bookkeeping")
    root = Path(root).resolve()
    target = root.joinpath(*p.parts)
    if not target.resolve().is_relative_to(root):
        raise RailsError(f"Managed path escapes workspace through a symlink: {relative}")
    # Replacing symlink targets makes fingerprints/recovery ambiguous, even inside root.
    cursor = root
    for part in p.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise RailsError(f"Managed paths cannot contain symlinks: {relative}")
    return target


def declared_material(post):
    return {"copy": post["copy"], "language": post["post"]["language"],
            "visibility": post["post"]["visibility"],
            "attachments": [{key: asset[key] for key in ("sha256", "media_type", "alt_text", "document_title")}
                            for asset in post["assets"]]}


def material(post, read_bytes):
    for asset in post["assets"]:
        raw = read_bytes(asset["path"])
        if digest(raw) != asset["sha256"] or len(raw) != asset["byte_size"]:
            raise RailsError(f"Attachment changed or has incorrect size: {asset['path']}")
    return declared_material(post)


def fingerprint(post, read_bytes):
    return digest(json_bytes(material(post, read_bytes)))


def validate_workspace(data, root, overrides=None):
    validate_contract(data)
    overrides = overrides or {}
    def read(relative):
        path = safe_path(root, relative)
        if relative in overrides:
            return overrides[relative]
        try:
            return path.read_bytes()
        except OSError as exc:
            raise RailsError(f"Missing/unreadable managed artifact {relative}: {exc}")
    source_ids = {r["id"] for r in data["sources"]}
    fact_ids = {r["id"] for r in data["knowledge"]["facts"]}
    pillar_ids = {r["id"] for r in data["strategy"]["pillars"]}
    audience_ids = {r["id"] for r in data["strategy"]["audiences"]}
    idea_ids = {r["id"] for r in data["ideas"]}
    approvals = {r["id"]: r for r in data["approvals"]}
    used_paths = set()
    for entry in data["posts"]:
        if entry["path"].casefold() in used_paths:
            raise RailsError("Two posts share the same post path")
        used_paths.add(entry["path"].casefold())
        post = parse_post(read(entry["path"]).decode("utf-8"))
        meta = post["post"]
        if meta["post_id"] != entry["id"] or meta["idea_ids"] != entry["idea_ids"]:
            raise RailsError(f"Post/index identity mismatch: {entry['id']}")
        for key, valid in (("fact_ids", fact_ids), ("idea_ids", idea_ids)):
            if set(meta[key]) - valid:
                raise RailsError(f"Broken post {key}")
        for key, valid in (("pillar_id", pillar_ids), ("audience_id", audience_ids)):
            if meta[key] is not None and meta[key] not in valid:
                raise RailsError(f"Broken post {key}")
        if any(ref["source_id"] not in source_ids for ref in meta["source_refs"]):
            raise RailsError("Broken post source reference")
        current_hash = fingerprint(post, read)
        if entry["status"] in ("ready", "scheduled", "published"):
            approval = approvals.get(entry["ready_approval_id"])
            if not approval or approval["scope"] != "editorial" or approval["material_hashes"].get(entry["id"]) != current_hash:
                raise RailsError(f"{entry['id']}: editorial approval is absent or invalidated")
            if post["notes"]["unresolved_questions"]:
                raise RailsError(f"{entry['id']}: unresolved questions prevent editorial readiness")
            if meta["asset_requirement"] == "required" and not post["assets"]:
                raise RailsError(f"{entry['id']}: required assets missing")
            for fact in data["knowledge"]["facts"]:
                if fact["id"] in meta["fact_ids"] and (fact["sharing"] != "public" or fact["evidence_status"] == "needs_confirmation"):
                    raise RailsError(f"{entry['id']}: cited fact needs confirmation/public-sharing approval")
        if entry["remote"]:
            remote = entry["remote"]
            receipt = strict_json(read(remote["evidence_ref"]).decode("utf-8"))
            if (receipt.get("post_id") != entry["id"] or receipt.get("material_sha256") != current_hash
                    or not receipt.get("evidence") or any(receipt.get(k) != remote[k] for k in
                        ("publish_at_utc", "published_at_utc", "post_url", "confirmed_at"))):
                raise RailsError("Remote receipt does not match post material/state")
            if entry["status"] in ("scheduled", "published") and receipt.get("state") != entry["status"]:
                raise RailsError("Remote receipt has a different state")
            covered = False
            for approval in data["approvals"]:
                if (approval["scope"] != "schedule" or entry["id"] not in approval["item_ids"]
                        or approval["material_hashes"].get(entry["id"]) != current_hash):
                    continue
                manifest = strict_json(read(f"reports/scheduling/{approval['proposal_id']}-manifest.json").decode("utf-8"))
                payload = {k: v for k, v in manifest.items() if k not in ("bundle_sha256", "applications", "results")}
                if digest(json_bytes(payload)) != approval["bundle_sha256"]:
                    raise RailsError("Stored scheduling manifest changed")
                scheduled = next((p for p in manifest["schedule"]["posts"] if p["post_id"] == entry["id"]), None)
                if (scheduled and scheduled["material_sha256"] == current_hash
                        and scheduled["publish_at_utc"] == remote["publish_at_utc"]
                        and manifest["schedule"]["account_url"].rstrip("/") == receipt.get("account_url", "").rstrip("/")):
                    covered = True
                    break
            if not covered:
                raise RailsError("Remote result lacks a matching approved scheduling manifest")
    for path in data["visuals"]["reference_asset_paths"]:
        read(path)
    for run in data["research"]["runs"]:
        read(run["report_path"])
    for imported in data["analytics"]["imports"]:
        read(imported["report_path"])
        strict_json(read(imported["normalized_path"]).decode("utf-8"))
    return data
