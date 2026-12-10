"""Workspace discovery, locking, journaled application, and recovery."""
import contextlib
import json
import os
import uuid
from pathlib import Path

from . import RailsError
from .documents import digest, json_bytes, parse_contract, safe_path, strict_json
from .schema import SECTIONS, shape, utc_now


def master_path(root, username=None):
    root = Path(root).resolve()
    matches = sorted(root.glob("li-rails-*.md")) if root.exists() else []
    if len(matches) > 1:
        raise RailsError("Multiple master files in one workspace")
    if matches:
        return matches[0]
    username = username or root.name
    import re
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", username):
        raise RailsError("Workspace directory name must be the confirmed username")
    return root / f"li-rails-{username}.md"


def load(root):
    path = master_path(root)
    if not path.is_file() or path.is_symlink():
        raise RailsError(f"No regular master file in {root}; use li-rails-start")
    text = path.read_text(encoding="utf-8")
    data = parse_contract(text)
    shape(data, SECTIONS)
    if path.name != f"li-rails-{data['meta']['username']}.md" or Path(root).name != data["meta"]["username"]:
        raise RailsError("Workspace directory, filename, and confirmed username must match")
    return data, text, path


def locate(root):
    root = Path(root).resolve()
    result = []
    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d not in (".git", ".rails", "node_modules", ".venv")
                   and not Path(directory, d).is_symlink()]
        for name in sorted(files):
            if name.startswith("li-rails-") and name.endswith(".md"):
                path = Path(directory, name)
                if path.is_symlink():
                    continue
                try:
                    data = parse_contract(path.read_text(encoding="utf-8"))
                    result.append({"path": str(path), "username": data["meta"]["username"],
                                   "workspace_id": data["meta"]["workspace_id"]})
                except (RailsError, KeyError, OSError) as exc:
                    result.append({"path": str(path), "error": str(exc)})
    return sorted(result, key=lambda row: row["path"])


def file_hash(path):
    path = Path(path)
    if path.is_symlink():
        raise RailsError(f"Refusing symlink: {path}")
    return digest(path.read_bytes()) if path.exists() else None


def atomic_write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temp.open("xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


@contextlib.contextmanager
def locked(root):
    root = Path(root).resolve()
    state = safe_path(root, ".rails", internal=True)
    state.mkdir(parents=True, exist_ok=True)
    lock = state / "lock"
    try:
        fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise RailsError("Workspace locked; inspect .rails/lock. Use recover only after the owner process has stopped")
    try:
        with os.fdopen(fd, "w") as handle:
            json.dump({"pid": os.getpid(), "at": utc_now()}, handle)
        yield
    finally:
        lock.unlink(missing_ok=True)


def unfinished(root):
    directory = safe_path(root, ".rails/transactions", internal=True)
    result = []
    if directory.exists():
        for path in sorted(directory.glob("*/journal.json")):
            journal = strict_json(path.read_text(encoding="utf-8"))
            if journal["state"] in ("prepared", "applying", "recovery_required"):
                result.append((path, journal))
    return result


def transact(root, writes, expected, receipt, fail_after=None):
    """Called with the workspace lock held and authorization already checked."""
    root = Path(root).resolve()
    if unfinished(root):
        raise RailsError("An interrupted transaction requires recover before new writes")
    for relative, old_hash in expected.items():
        if file_hash(safe_path(root, relative)) != old_hash:
            raise RailsError(f"Stale base file: {relative}; generate a new proposal and obtain approval")
    txid = "tx-" + uuid.uuid4().hex
    directory = safe_path(root, f".rails/transactions/{txid}", internal=True)
    directory.mkdir(parents=True)
    entries = []
    for index, (relative, raw) in enumerate(sorted(writes.items())):
        target = safe_path(root, relative)
        previous = target.read_bytes() if target.exists() else None
        backup = f"before-{index}.bin" if previous is not None else None
        if backup:
            atomic_write(directory / backup, previous)
        atomic_write(directory / f"after-{index}.bin", raw)
        entries.append({"path": relative, "before": digest(previous) if previous is not None else None,
                        "after": digest(raw), "backup": backup, "candidate": f"after-{index}.bin"})
    journal = {"id": txid, "state": "prepared", "at": utc_now(), "receipt": receipt, "entries": entries}
    journal_path = directory / "journal.json"
    atomic_write(journal_path, json_bytes(journal))
    try:
        journal["state"] = "applying"
        atomic_write(journal_path, json_bytes(journal))
        for index, entry in enumerate(entries):
            if fail_after is not None and index == fail_after:
                raise OSError("Simulated interrupted transaction")
            atomic_write(safe_path(root, entry["path"]), (directory / entry["candidate"]).read_bytes())
        journal["state"] = "committed"
        atomic_write(journal_path, json_bytes(journal))
    except Exception:
        journal["state"] = "recovery_required"
        atomic_write(journal_path, json_bytes(journal))
        raise
    return {"transaction_id": txid, "written_paths": sorted(writes)}


def recover(root, clear_dead_lock=False):
    """Roll back incomplete approved local writes, never touching browser effects."""
    root = Path(root).resolve()
    lock = safe_path(root, ".rails/lock", internal=True)
    if clear_dead_lock and lock.exists():
        owner = strict_json(lock.read_text(encoding="utf-8"))
        try:
            os.kill(owner["pid"], 0)
        except ProcessLookupError:
            lock.unlink()
        except PermissionError:
            raise RailsError("Lock owner may still be running")
        else:
            raise RailsError("Lock owner is still running; cannot clear")
    with locked(root):
        pending = unfinished(root)
        # Preflight every target before rolling back anything.
        for path, journal in pending:
            for entry in journal["entries"]:
                if file_hash(safe_path(root, entry["path"])) not in (entry["before"], entry["after"]):
                    raise RailsError(f"Recovery found later edits to {entry['path']}; review manually")
                if entry["backup"] and digest((path.parent / entry["backup"]).read_bytes()) != entry["before"]:
                    raise RailsError("Recovery backup hash mismatch")
        restored = []
        for path, journal in pending:
            for entry in reversed(journal["entries"]):
                target = safe_path(root, entry["path"])
                if entry["backup"]:
                    atomic_write(target, (path.parent / entry["backup"]).read_bytes())
                elif target.exists():
                    target.unlink()
            journal["state"] = "rolled_back"
            atomic_write(path, json_bytes(journal))
            restored.append(journal["id"])
    return {"rolled_back": restored, "note": "Browser effects are retained in proposal receipts; reconcile them before retrying"}
