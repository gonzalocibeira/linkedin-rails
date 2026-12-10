"""Review bundles, subset application, and exact scheduling authorization."""
import copy
import difflib
import json
import re
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from . import RailsError
from .documents import (declared_material, digest, fingerprint, json_bytes, material, parse_contract, parse_post,
                        render_contract, safe_path, strict_json, validate_workspace)
from .schema import blank_contract, instant, local_instant, utc_now
from .workspace import atomic_write, file_hash, load, locked, master_path, transact


def proposal_root(workspace):
    workspace = Path(workspace).resolve()
    key = digest(str(workspace).encode("utf-8"))[:24]
    directory = (Path(tempfile.gettempdir()) / "li-rails" / key / "proposals").resolve()
    if directory.is_relative_to(workspace):
        raise RailsError("OS temporary proposals would be inside the canonical workspace; choose an external TMPDIR")
    return directory


def retained_root(manifest, value):
    """Canonical audit manifests travel with a copied workspace, keeping their original digest."""
    if manifest.parent.name == "scheduling" and manifest.parent.parent.name == "reports":
        root = manifest.parents[2]
        if manifest.name != value["id"] + "-manifest.json":
            raise RailsError("Unexpected retained manifest filename")
        data, _, _ = load(root)
        if data["meta"]["workspace_id"] != value["base_contract"]["meta"]["workspace_id"]:
            raise RailsError("Retained manifest belongs to a different workspace")
        return root
    return Path(value["workspace"])


def find_proposal(path):
    path = Path(path).resolve()
    manifest = path if path.suffix == ".json" else path / "manifest.json"
    try:
        value = strict_json(manifest.read_text(encoding="utf-8"))
    except OSError as exc:
        raise RailsError(f"Cannot read proposal: {exc}")
    if (not isinstance(value, dict) or value.get("schema_version") != 1
            or not re.fullmatch(r"prop-[0-9a-f]{32}", value.get("id", ""))
            or value.get("scope") not in ("save", "editorial", "schedule")):
        raise RailsError("Invalid or unsupported proposal identity/schema/scope")
    original_hash = value["bundle_sha256"]
    payload = {k: v for k, v in value.items() if k not in ("bundle_sha256", "applications", "results")}
    if digest(json_bytes(payload)) != original_hash:
        raise RailsError("Proposal manifest changed; create and review a new proposal")
    for item in value["items"]:
        for op in item["operations"]:
            if op["op"] == "write_artifact":
                staged = safe_path(manifest.parent, op["staged"])
                if file_hash(staged) != op["sha256"]:
                    raise RailsError("Staged artifact changed; create and review a new proposal")
    return value, manifest


def collection(data, path):
    parts = path.split(".")
    if not parts or parts[0] not in data or parts[0] in ("meta", "approvals", "changes"):
        raise RailsError(f"Protected or unknown section path: {path}")
    value = data
    for part in parts:
        if not isinstance(value, dict) or part not in value:
            raise RailsError(f"Unknown section path: {path}")
        value = value[part]
    return value


def set_value(data, path, value):
    collection(data, path)
    parts = path.split(".")
    target = data
    for part in parts[:-1]:
        target = target[part]
    target[parts[-1]] = copy.deepcopy(value)


def apply_operations(base, items, directory):
    data, writes, changed = copy.deepcopy(base), {}, set()
    for item in items:
        for op in item["operations"]:
            if op["op"] == "set_value":
                set_value(data, op["path"], op["value"])
                changed.add(op["path"].split(".")[0])
            elif op["op"] == "upsert_record":
                records = collection(data, op["path"])
                if not isinstance(records, list) or not isinstance(op["record"], dict) or "id" not in op["record"]:
                    raise RailsError("upsert_record requires an array and a record with id")
                found = next((i for i, r in enumerate(records) if isinstance(r, dict) and r.get("id") == op["record"]["id"]), None)
                if found is None:
                    records.append(copy.deepcopy(op["record"]))
                else:
                    records[found] = copy.deepcopy(op["record"])
                changed.add(op["path"].split(".")[0])
            elif op["op"] == "write_artifact":
                raw = safe_path(directory, op["staged"]).read_bytes()
                if op["target"] in writes and writes[op["target"]] != raw:
                    raise RailsError("Two approved operations write different bytes to one artifact")
                writes[op["target"]] = raw
            else:
                raise RailsError(f"Unknown operation: {op['op']}")
    return data, writes, changed


def reader(root, writes):
    def read(relative):
        path = safe_path(root, relative)
        if relative in writes:
            return writes[relative]
        try:
            return path.read_bytes()
        except OSError as exc:
            raise RailsError(f"Cannot read {relative}: {exc}")
    return read


def read_post(root, entry, writes=None):
    read = reader(root, writes or {})
    return parse_post(read(entry["path"]).decode("utf-8")), read


def snapshot(root):
    root = Path(root).resolve()
    path = master_path(root)
    if path.exists():
        data, text, _ = load(root)
    else:
        data, text = None, None
    hashes = {path.name: file_hash(path)}
    if data:
        for entry in data["posts"]:
            hashes[entry["path"]] = file_hash(safe_path(root, entry["path"]))
            post, _ = read_post(root, entry)
            for asset in post["assets"]:
                hashes[asset["path"]] = file_hash(safe_path(root, asset["path"]))
    return data, text, hashes


def create(root, spec):
    """Spec: scope, summary, initial_contract?, items[{id,summary,depends_on,post_ids,operations}]."""
    root = Path(root).resolve()
    scope = spec.get("scope")
    if scope not in ("save", "editorial"):
        raise RailsError("proposal create scope must be save or editorial; use schedule-manifest for scheduling")
    base, original, expected = snapshot(root)
    if base is None:
        if scope != "save" or "initial_contract" not in spec:
            raise RailsError("First save requires a complete initial_contract")
        base = copy.deepcopy(spec["initial_contract"])
        if base.get("meta", {}).get("username") != root.name:
            raise RailsError("Initial username must match workspace directory")
        # Helper-generated metadata cannot be used to smuggle prior approvals.
        if base.get("approvals") or base.get("changes"):
            raise RailsError("Initial contract cannot contain approval or change history")
        base["meta"]["workspace_id"] = base["meta"].get("workspace_id") or "ws-" + uuid.uuid4().hex
        base["meta"]["revision"] = 1
        base["meta"]["created_at"] = base["meta"].get("created_at") or utc_now()
        base["meta"]["updated_at"] = base["meta"]["created_at"]
    elif "initial_contract" in spec:
        raise RailsError("initial_contract cannot replace an existing workspace")
    if not isinstance(spec.get("items"), list) or not spec["items"]:
        raise RailsError("A proposal needs at least one review item")
    if original is None and len(spec["items"]) != 1:
        raise RailsError("Onboarding is one atomic review item; revise its initial_contract before partial acceptance")
    directory = proposal_root(root) / ("prop-" + uuid.uuid4().hex)
    directory.mkdir(parents=True)
    items, ids = [], set()
    for item in spec["items"]:
        if set(item) != {"id", "summary", "depends_on", "post_ids", "operations"}:
            raise RailsError("Item requires id, summary, depends_on, post_ids, operations")
        if not isinstance(item["id"], str) or not item["id"] or item["id"] in ids:
            raise RailsError("Item IDs must be nonempty and unique")
        ids.add(item["id"])
        if not isinstance(item["depends_on"], list) or not isinstance(item["post_ids"], list) or not isinstance(item["operations"], list):
            raise RailsError("depends_on, post_ids and operations must be arrays")
        staged_item = copy.deepcopy(item)
        for index, op in enumerate(staged_item["operations"]):
            if op.get("op") == "write_artifact":
                if set(op) != {"op", "target", "source"}:
                    raise RailsError("write_artifact requires op, target, source")
                target = safe_path(root, op["target"])
                if op["target"] == master_path(root).name or target.name.startswith("li-rails-"):
                    raise RailsError("Master file can only be changed through contract operations")
                raw = Path(op["source"]).read_bytes()
                staged = f"artifacts/{len(items)}-{index}{Path(op['target']).suffix or '.bin'}"
                atomic_write(directory / staged, raw)
                op.pop("source")
                op.update({"staged": staged, "sha256": digest(raw)})
                expected[op["target"]] = file_hash(target)
            elif op.get("op") == "set_value":
                if set(op) != {"op", "path", "value"}:
                    raise RailsError("set_value requires op, path, value")
            elif op.get("op") == "upsert_record":
                if set(op) != {"op", "path", "record"}:
                    raise RailsError("upsert_record requires op, path, record")
            else:
                raise RailsError("Unsupported proposal operation")
        items.append(staged_item)
    for item in items:
        if set(item["depends_on"]) - ids or item["id"] in item["depends_on"]:
            raise RailsError("Unknown/self dependency")
    value = {"schema_version": 1, "id": directory.name, "workspace": str(root),
             "scope": scope, "summary": spec.get("summary", "Review LinkedIn Rails changes"),
             "created_at": utc_now(), "base_contract": base, "base_text": original,
             "base_hashes": expected, "items": items}
    if scope == "save":
        data, writes, _ = apply_operations(base, items, directory)
        # Saved work cannot manufacture final or remote approval states.
        enforce_save_states(base if original is not None else None, data, root, writes)
        validate_workspace(data, root, writes)
    else:
        for item in items:
            if item["operations"] or not item["post_ids"]:
                raise RailsError("Editorial proposals select saved posts; save revisions before approving them")
        preview_editorial(value, root)
    value["bundle_sha256"] = digest(json_bytes(value))
    value.update({"applications": [], "results": {}})
    manifest = directory / "manifest.json"
    atomic_write(manifest, json_bytes(value))
    show(directory)
    return {"proposal_id": directory.name, "proposal_path": str(directory),
            "review_path": str(directory / "review.md"), "bundle_sha256": value["bundle_sha256"]}


def enforce_save_states(base, data, root, writes):
    before = {p["id"]: p for p in base["posts"]} if base else {}
    if set(before) - {p["id"] for p in data["posts"]}:
        raise RailsError("Archive existing posts instead of removing their index/history")
    for post in data["posts"]:
        old = before.get(post["id"])
        if old is None:
            if post["status"] not in ("draft", "archived") or post["ready_approval_id"] is not None or post["remote"] is not None:
                raise RailsError("New posts must be drafts; use editorial/scheduling approval for publication states")
        else:
            if post["remote"] != old["remote"]:
                raise RailsError("Remote state can only be changed by a verified result receipt")
            if post["ready_approval_id"] != old["ready_approval_id"] and post["ready_approval_id"] is not None:
                raise RailsError("Editorial approval IDs cannot be assigned by save operations")
            if post["status"] != old["status"] and post["status"] not in ("draft", "archived"):
                raise RailsError("Use editorial approval or a verified result for this status transition")
            if old["remote"] is not None and post["status"] not in (old["status"], "archived"):
                raise RailsError("A remote post cannot be demoted to a local draft")
            old_doc, old_read = read_post(root, old)
            new_doc, new_read = read_post(root, post, writes)
            # Old declarations allow a reviewed repair of missing/tampered bytes.
            # The new candidate always has its actual bytes checked before saving.
            if digest(json_bytes(declared_material(old_doc))) != fingerprint(new_doc, new_read):
                if old["remote"] is not None:
                    raise RailsError("Do not edit remote content locally; reconcile LinkedIn first or draft a new post")
                if new_doc["post"]["content_revision"] <= old_doc["post"]["content_revision"]:
                    raise RailsError("Changed publication material requires a greater content_revision")
                post["status"], post["ready_approval_id"] = "draft", None
            if any(text not in new_doc["copy"] for text in old_doc["post"]["locked_text"]):
                raise RailsError("Previously locked wording removed; obtain an explicit revised brief and unlock it in a separate reviewed save")


def preview_editorial(value, root):
    data = copy.deepcopy(value["base_contract"])
    approval_id = "approval-preview"
    hashes, ids = {}, []
    for item in value["items"]:
        for pid in item["post_ids"]:
            entry = next((p for p in data["posts"] if p["id"] == pid), None)
            if entry is None or entry["status"] not in ("draft", "ready"):
                raise RailsError("Editorial review requires saved draft/ready posts")
            post, read = read_post(root, entry)
            hashes[pid] = fingerprint(post, read)
            entry["status"], entry["ready_approval_id"] = "ready", approval_id
            ids.append(pid)
    data["approvals"].append({"id": approval_id, "proposal_id": value["id"], "scope": "editorial",
        "item_ids": ids, "bundle_sha256": "0" * 64, "material_hashes": hashes,
        "approved_at": utc_now(), "user_instruction": "Preview only; not an approval"})
    validate_workspace(data, root)
    return hashes


def show(path):
    value, manifest = find_proposal(path)
    root = retained_root(manifest, value)
    review_dir = proposal_root(root) / value["id"]
    review_dir.mkdir(parents=True, exist_ok=True)
    candidate_path = None
    lines = [f"# {value['id']}\n", f"Scope: **{value['scope']}**\n", value["summary"] + "\n",
             f"Bundle SHA-256: `{value['bundle_sha256']}`\n",
             "Review bundle; authorization is recorded separately for selected items.\n"]
    if value["scope"] == "schedule":
        lines.append("```json\n" + json.dumps(value["schedule"], ensure_ascii=False, indent=2) + "\n```\n")
    else:
        data, writes, _ = apply_operations(value["base_contract"], value["items"], manifest.parent)
        if value["scope"] == "save":
            enforce_save_states(value["base_contract"] if value["base_text"] else None, data, root, writes)
        before = value["base_text"] or ""
        after = render_contract(data, value["base_text"])
        if value["scope"] == "save":
            candidate_path = review_dir / "master.preview.md"
            atomic_write(candidate_path, after.encode("utf-8"))
            lines.append(f"[Complete proposed master file]({candidate_path})\n")
        diff = "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile="current", tofile="proposed"))
        lines.append("## Contract changes\n```diff\n" + diff + "\n```\n")
        for item in value["items"]:
            lines.append(f"## {item['id']}\n{item['summary']}\nDependencies: {', '.join(item['depends_on']) or 'none'}\n")
            for op in item["operations"]:
                if op["op"] == "write_artifact":
                    staged = manifest.parent / op["staged"]
                    lines.append(f"- `{op['target']}`: [staged file]({staged}) · SHA-256 `{op['sha256']}`\n")
                    if op["target"].endswith(".md"):
                        preview = review_dir / "previews" / op["target"]
                        atomic_write(preview, staged.read_bytes())
                        lines.append(f"  [Readable Markdown preview]({preview})\n")
            for pid in item["post_ids"]:
                entry = next((p for p in data["posts"] if p["id"] == pid), None)
                if entry:
                    post, _ = read_post(root, entry, writes)
                    lines.append("### Exact copy\n" + post["copy"] + "\n\n")
                    lines.append("### Attachments\n```json\n" + json.dumps(post["assets"], ensure_ascii=False, indent=2) + "\n```\n")
                    lines.append("### Review notes\n```json\n" + json.dumps(post["notes"], ensure_ascii=False, indent=2) + "\n```\n")
    atomic_write(review_dir / "review.md", "\n".join(lines).encode("utf-8"))
    return {"proposal": value, "review_path": str(review_dir / "review.md"),
            "candidate_master_path": str(candidate_path) if candidate_path else None}


def authorization(value, selected, approval):
    required = {"scope", "item_ids", "bundle_sha256", "user_instruction"}
    if set(approval) != required or approval["scope"] != value["scope"] or approval["bundle_sha256"] != value["bundle_sha256"]:
        raise RailsError("Approval scope/digest does not match the reviewed proposal")
    if not isinstance(approval["user_instruction"], str) or not approval["user_instruction"].strip() or not selected or len(set(selected)) != len(selected) or set(approval["item_ids"]) != set(selected):
        raise RailsError("Approval must record the actual user instruction and exact selected item IDs")
    by_id = {item["id"]: item for item in value["items"]}
    if set(selected) - set(by_id):
        raise RailsError("Approval selects an unknown item")
    for sid in selected:
        if set(by_id[sid]["depends_on"]) - set(selected):
            raise RailsError(f"Approval is missing dependencies for {sid}")
    if any(set(app["item_ids"]) & set(selected) for app in value["applications"]):
        raise RailsError("One or more selected items have already been applied")
    return [item for item in value["items"] if item["id"] in selected]


def apply(path, selected, approval, fail_after=None):
    value, manifest = find_proposal(path)
    if manifest.parent.name == "scheduling" and manifest.parent.parent.name == "reports":
        raise RailsError("A retained scheduling manifest is already approved; use record-result or create a fresh scheduling proposal")
    items = authorization(value, selected, approval)
    root = Path(value["workspace"])
    with locked(root):
        # A transaction receipt survives a crash between committing files and updating the temp manifest.
        for journal_path in (root / ".rails/transactions").glob("*/journal.json"):
            journal = strict_json(journal_path.read_text(encoding="utf-8"))
            rec = journal.get("receipt", {})
            if journal["state"] == "committed" and rec.get("proposal_id") == value["id"] and set(rec.get("item_ids", [])) & set(selected):
                raise RailsError("Selected items were already committed (see transaction receipt)")
        for relative, old_hash in value["base_hashes"].items():
            if file_hash(safe_path(root, relative)) != old_hash:
                raise RailsError(f"Stale proposal: {relative}; create a new review bundle")
        data, writes, changed = apply_operations(value["base_contract"], items, manifest.parent)
        now = utc_now()
        aid = "approval-" + uuid.uuid4().hex
        material_hashes = {}
        if value["scope"] == "save":
            enforce_save_states(value["base_contract"] if value["base_text"] is not None else None, data, root, writes)
        elif value["scope"] == "editorial":
            for item in items:
                for pid in item["post_ids"]:
                    entry = next(p for p in data["posts"] if p["id"] == pid)
                    post, read = read_post(root, entry)
                    material_hashes[pid] = fingerprint(post, read)
                    entry["status"], entry["ready_approval_id"] = "ready", aid
            changed.add("posts")
        elif value["scope"] == "schedule":
            for scheduled in value["schedule"]["posts"]:
                if scheduled["post_id"] in {pid for item in items for pid in item["post_ids"]}:
                    material_hashes[scheduled["post_id"]] = scheduled["material_sha256"]
            check_schedule(value, root, items)
            # Durable approved manifest remains available after temporary previews expire.
            writes[f"reports/scheduling/{value['id']}-manifest.json"] = json_bytes(value)
        data["approvals"].append({"id": aid, "proposal_id": value["id"], "scope": value["scope"],
            "item_ids": selected, "bundle_sha256": value["bundle_sha256"], "material_hashes": material_hashes,
            "approved_at": now, "user_instruction": approval["user_instruction"]})
        if value["base_text"] is not None:
            data["meta"]["revision"] += 1
        data["meta"]["updated_at"] = now
        data["changes"].append({"revision": data["meta"]["revision"], "at": now,
            "proposal_id": value["id"], "summary": value["summary"],
            "section_keys": sorted(changed | {"approvals"}), "item_ids": selected})
        validate_workspace(data, root, writes)
        master = master_path(root)
        writes[master.name] = render_contract(data, value["base_text"]).encode("utf-8")
        receipt = {"proposal_id": value["id"], "item_ids": selected, "approval_id": aid, "scope": value["scope"]}
        result = transact(root, writes, value["base_hashes"], receipt, fail_after=fail_after)
        value["applications"].append({**receipt, "at": now})
        atomic_write(manifest, json_bytes(value))
    return {**result, "approval_id": aid, "scope": value["scope"], "applied_items": selected}


def schedule_manifest(root, post_ids, account_url, verified_account_url):
    root = Path(root).resolve()
    data, text, expected = snapshot(root)
    if data is None:
        raise RailsError("Start a workspace first")
    validate_workspace(data, root)
    profile_url = data["profile"]["linkedin_url"]
    if not profile_url or account_url.rstrip("/") != profile_url.rstrip("/") or verified_account_url.rstrip("/") != profile_url.rstrip("/"):
        raise RailsError("Confirmed workspace profile and browser-verified personal account URLs must match")
    if not profile_url.startswith("https://www.linkedin.com/in/"):
        raise RailsError("Personal LinkedIn profile URL required")
    if not post_ids or len(set(post_ids)) != len(post_ids):
        raise RailsError("Select unique ready post IDs")
    pending_receipts = []
    for path in list(proposal_root(root).glob("*/manifest.json")) + list((root / "reports/scheduling").glob("*-manifest.json")):
        other = strict_json(path.read_text(encoding="utf-8"))
        for pid, result in other.get("results", {}).items():
            if pid in post_ids:
                pending_receipts.append(pid)
    for path in (root / ".rails/receipts").glob("*.json"):
        result = strict_json(path.read_text(encoding="utf-8"))
        if result["post_id"] in post_ids:
            pending_receipts.append(result["post_id"])
    if pending_receipts:
        raise RailsError(f"Existing external receipts for {sorted(set(pending_receipts))}; reconcile before scheduling again")
    posts = []
    instants = set()
    for pid in post_ids:
        entry = next((p for p in data["posts"] if p["id"] == pid), None)
        if not entry or entry["status"] != "ready" or not entry["planned_for"]:
            raise RailsError(f"{pid}: ready post and explicit planned_for required")
        post, read = read_post(root, entry)
        p = entry["planned_for"]
        utc = local_instant(p["local_datetime"], p["timezone"])
        if utc <= datetime.now(timezone.utc) or utc in instants:
            raise RailsError("Scheduling times must be unique and in the future")
        instants.add(utc)
        posts.append({"post_id": pid, "planned_for": p, "publish_at_utc": utc.isoformat().replace("+00:00", "Z"),
            "material_sha256": fingerprint(post, read), "publication": material(post, read),
            "assets": post["assets"]})
    directory = proposal_root(root) / ("prop-" + uuid.uuid4().hex)
    directory.mkdir(parents=True)
    value = {"schema_version": 1, "id": directory.name, "workspace": str(root), "scope": "schedule",
        "summary": "Authorize exact browser scheduling and recording verified outcomes", "created_at": utc_now(),
        "base_contract": data, "base_text": text, "base_hashes": expected,
        "items": [{"id": p["post_id"], "summary": "Schedule " + p["post_id"], "depends_on": [],
                   "post_ids": [p["post_id"]], "operations": []} for p in posts],
        "schedule": {"account_url": account_url, "verified_account_url": verified_account_url, "posts": posts}}
    value["bundle_sha256"] = digest(json_bytes(value))
    value.update({"applications": [], "results": {}})
    atomic_write(directory / "manifest.json", json_bytes(value))
    show(directory)
    return {"proposal_path": str(directory), "review_path": str(directory / "review.md"), "bundle_sha256": value["bundle_sha256"]}


def check_schedule(value, root, items):
    data, _, _ = load(root)
    validate_workspace(data, root)
    if data["profile"]["linkedin_url"].rstrip("/") != value["schedule"]["account_url"].rstrip("/"):
        raise RailsError("Scheduling account changed")
    selected_posts = {pid for item in items for pid in item["post_ids"]}
    for scheduled in value["schedule"]["posts"]:
        if scheduled["post_id"] not in selected_posts:
            continue
        entry = next(p for p in data["posts"] if p["id"] == scheduled["post_id"])
        post, read = read_post(root, entry)
        if entry["status"] != "ready" or entry["planned_for"] != scheduled["planned_for"] or fingerprint(post, read) != scheduled["material_sha256"]:
            raise RailsError("Scheduling manifest no longer matches ready content and dates")
        if instant(scheduled["publish_at_utc"]) <= datetime.now(timezone.utc):
            raise RailsError("Approved scheduling time has elapsed; obtain a new date approval")


def record_result(path, result):
    """Persist a browser receipt BEFORE attempting the canonical local update."""
    value, manifest = find_proposal(path)
    if value["scope"] != "schedule":
        raise RailsError("Result requires a scheduling proposal")
    required = {"post_id", "state", "account_url", "material_sha256", "publish_at_utc",
                "published_at_utc", "post_url", "confirmed_at", "evidence"}
    if set(result) != required or result["state"] not in ("scheduled", "published"):
        raise RailsError("Malformed verified browser result")
    if any(not isinstance(result[k], str) for k in required - {"published_at_utc", "post_url"}):
        raise RailsError("Browser result fields must be strings (publication timestamp/URL can be null)")
    if any(result[k] is not None and not isinstance(result[k], str) for k in ("published_at_utc", "post_url")):
        raise RailsError("Invalid browser publication timestamp/URL")
    pid = result["post_id"]
    scheduled = next((p for p in value["schedule"]["posts"] if p["post_id"] == pid), None)
    if not scheduled or result["material_sha256"] != scheduled["material_sha256"] or result["account_url"].rstrip("/") != value["schedule"]["account_url"].rstrip("/"):
        raise RailsError("Result does not match approved account/material")
    if result["publish_at_utc"] != scheduled["publish_at_utc"]:
        raise RailsError("Observed scheduled time differs from approved time; reconcile manually")
    if not isinstance(result["evidence"], str) or not result["evidence"].strip():
        raise RailsError("Observed UI evidence is required")
    instant(result["confirmed_at"])
    if result["state"] == "published":
        if not result["published_at_utc"]:
            raise RailsError("Published result requires observed publication timestamp")
        instant(result["published_at_utc"])
    root = retained_root(manifest, value)
    data, original, master = load(root)
    approval = next((a for a in data["approvals"] if a["proposal_id"] == value["id"] and a["scope"] == "schedule"
                     and pid in a["item_ids"] and a["bundle_sha256"] == value["bundle_sha256"]), None)
    if approval is None or approval["material_hashes"].get(pid) != result["material_sha256"]:
        raise RailsError("No recorded human scheduling approval covers this result")
    old_receipt = value["results"].get(pid)
    if old_receipt is not None and old_receipt != result:
        forward = old_receipt["state"] == "scheduled" and result["state"] == "published"
        same_material = all(old_receipt[k] == result[k] for k in ("post_id", "account_url", "material_sha256", "publish_at_utc"))
        if not forward or not same_material or instant(result["confirmed_at"]) < instant(old_receipt["confirmed_at"]):
            raise RailsError("Conflicting external receipt; preserve it and reconcile manually")
    value["results"][pid] = result
    atomic_write(manifest, json_bytes(value))
    atomic_write(manifest.parent / f"receipt-{pid}.json", json_bytes(result))
    with locked(root):
        # Authorized bookkeeping, independent of whether the canonical update can complete.
        durable_receipt = safe_path(root, f".rails/receipts/{value['id']}-{pid}-{result['state']}.json", internal=True)
        atomic_write(durable_receipt, json_bytes(result))
        data, original, master = load(root)
        expected = {master.name: file_hash(master)}
        entry = next(p for p in data["posts"] if p["id"] == pid)
        post, read = read_post(root, entry)
        if fingerprint(post, read) != scheduled["material_sha256"] or entry["planned_for"] != scheduled["planned_for"]:
            raise RailsError("Remote receipt retained; local content/dates changed, so reconcile before updating")
        evidence_path = f"reports/scheduling/{value['id']}-{pid}.json"
        remote = {k: result[k] for k in ("publish_at_utc", "published_at_utc", "post_url", "confirmed_at")}
        remote["evidence_ref"] = evidence_path
        if entry["status"] == result["state"] and entry["remote"] == remote:
            return {"post_id": pid, "state": result["state"], "already_recorded": True}
        if entry["status"] not in ("ready", "scheduled"):
            raise RailsError("Receipt retained; local post state requires reconciliation")
        entry["status"], entry["remote"] = result["state"], remote
        now = utc_now()
        data["meta"]["revision"] += 1
        data["meta"]["updated_at"] = now
        data["changes"].append({"revision": data["meta"]["revision"], "at": now, "proposal_id": value["id"],
            "summary": "Recorded verified browser result under prior scheduling approval",
            "section_keys": ["posts"], "item_ids": [pid]})
        writes = {evidence_path: json_bytes(result)}
        validate_workspace(data, root, writes)
        writes[master.name] = render_contract(data, original).encode("utf-8")
        expected[evidence_path] = file_hash(safe_path(root, evidence_path))
        return {**transact(root, writes, expected, {"proposal_id": value["id"], "item_ids": [pid],
                    "approval_id": approval["id"], "scope": "schedule-result"}), "post_id": pid, "state": result["state"]}
