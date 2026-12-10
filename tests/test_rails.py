"""Behavioral tests use fictional data and synthetic approval records; no network/browser."""
import copy
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/li-rails-start/scripts"
sys.path.insert(0, str(SCRIPTS))

from railslib import RailsError
from railslib.calendar import expand
from railslib.documents import (blocks, digest, fingerprint, parse_contract, parse_post,
                               render_contract, render_post, safe_path, strict_json, validate_workspace)
from railslib.metrics import summarize
from railslib.proposals import apply, create, find_proposal, read_post, record_result, schedule_manifest, show
from railslib.schema import blank_contract, local_instant, utc_now, validate_contract
from railslib.status import dashboard
from railslib.workspace import load, locate, recover


def source(sid="source-cv"):
    return {"id": sid, "kind": "cv", "label": "Fictional CV", "origin": "fictional fixture",
            "captured_at": "2026-12-09T12:00:00Z", "as_of": None, "period_start": None,
            "period_end": None, "sha256": None, "sharing": "ask"}


def initial():
    data = blank_contract()
    data["meta"]["username"] = "example"
    data["profile"]["display_name"] = "Example Author"
    data["profile"]["linkedin_url"] = "https://www.linkedin.com/in/example"
    data["profile"]["source_refs"] = [{"source_id": "source-cv", "locator": "Name"}]
    data["sources"] = [source()]
    data["voice"]["language"] = "en"
    return data


def item(iid, operations=None, posts=None, depends=None):
    return {"id": iid, "summary": "Fictional " + iid, "depends_on": depends or [],
            "post_ids": posts or [], "operations": operations or []}


def post_data(pid="post-one", copy_text="A fictional prototype taught me to check the small details."):
    return {"post": {"schema_version": 1, "post_id": pid, "content_revision": 1,
        "internal_title": "A fictional prototype", "language": "en", "pillar_id": None,
        "audience_id": None, "idea_ids": [], "fact_ids": [],
        "source_refs": [{"source_id": "source-cv", "locator": "Prototype"}],
        "format": "text", "asset_requirement": "none", "visibility": "anyone", "locked_text": []},
        "copy": copy_text, "assets": [],
        "notes": {"fact_checks": ["Fictional test material"], "unresolved_questions": [],
                  "source_notes": [], "visual_checks": [], "revision_explanations": []}}


def post_index(pid="post-one", planned=True):
    return {"id": pid, "path": f"posts/{pid}/post.md", "status": "draft", "idea_ids": [],
        "planned_for": {"slot_id": None, "local_datetime": "2030-01-07T09:00:00",
                        "timezone": "America/Argentina/Buenos_Aires"} if planned else None,
        "ready_approval_id": None, "remote": None}


def schedule():
    return {"configured": True, "timezone": "America/Argentina/Buenos_Aires", "week_start": "monday",
        "slots": [{"id": "slot-" + name, "weekday": day, "local_time": "09:00", "category": category,
            "preferred_pillar_ids": [], "preferred_format": None, "brief": None}
            for name, day, category in (("mon", 1, "serious"), ("wed", 3, "serious"), ("fri", 5, "light"))],
        "date_overrides": []}


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.area = Path(self.temp.name)
        self.root = self.area / "linkedin-rails/example"
        self.temp_patch = patch("railslib.proposals.tempfile.gettempdir", return_value=str(self.area / "os-temp"))
        self.temp_patch.start()

    def tearDown(self):
        self.temp_patch.stop()
        self.temp.cleanup()

    def approval(self, proposal, selected=None):
        value, _ = find_proposal(proposal["proposal_path"])
        return {"scope": value["scope"], "item_ids": selected or [i["id"] for i in value["items"]],
                "bundle_sha256": value["bundle_sha256"], "user_instruction": "Synthetic test approval; no real publication"}

    def accept(self, proposal, selected=None):
        auth = self.approval(proposal, selected)
        return apply(proposal["proposal_path"], auth["item_ids"], auth)

    def onboard(self, skips=False):
        data = initial()
        if skips:
            data["knowledge"]["unknowns"] = ["Analytics explicitly skipped", "Agent export explicitly skipped"]
            data["profile"]["linkedin_url"] = None
        proposal = create(self.root, {"scope": "save", "summary": "Fictional onboarding",
            "initial_contract": data, "items": [item("onboarding")]})
        self.accept(proposal)
        return proposal

    def save(self, operations, iid="change", posts=None):
        proposal = create(self.root, {"scope": "save", "summary": "Fictional update",
            "items": [item(iid, operations, posts)]})
        self.accept(proposal)
        return proposal

    def add_post(self, pid="post-one", data=None, entry=None):
        data, entry = data or post_data(pid), entry or post_index(pid)
        temporary = self.area / f"{pid}.md"
        temporary.write_text(render_post(data), encoding="utf-8")
        self.save([{"op": "write_artifact", "target": entry["path"], "source": str(temporary)},
                   {"op": "upsert_record", "path": "posts", "record": entry}], iid=pid, posts=[pid])

    def ready(self, pid="post-one"):
        proposal = create(self.root, {"scope": "editorial", "summary": "Fictional final review",
            "items": [item(pid, posts=[pid])]})
        self.accept(proposal)
        return proposal

    def authorize_schedule(self, pids=None):
        proposal = schedule_manifest(self.root, pids or ["post-one"],
            "https://www.linkedin.com/in/example", "https://www.linkedin.com/in/example")
        self.accept(proposal)
        return proposal

    def result(self, proposal, pid="post-one"):
        value, _ = find_proposal(proposal["proposal_path"])
        scheduled = next(p for p in value["schedule"]["posts"] if p["post_id"] == pid)
        return {"post_id": pid, "state": "scheduled", "account_url": value["schedule"]["account_url"],
            "material_sha256": scheduled["material_sha256"], "publish_at_utc": scheduled["publish_at_utc"],
            "published_at_utc": None, "post_url": None, "confirmed_at": utc_now(),
            "evidence": "Fictional browser: matching personal profile, exact copy, and queue date/time verified"}

    def test_onboarding_does_not_create_workspace_before_approval(self):
        p = create(self.root, {"scope": "save", "summary": "Start", "initial_contract": initial(),
                               "items": [item("onboarding")]})
        self.assertFalse(self.root.exists())
        self.assertTrue(Path(p["review_path"]).is_file())
        self.accept(p)
        data, _, _ = load(self.root)
        validate_workspace(data, self.root)
        self.assertEqual(data["meta"]["revision"], 1)
        self.assertEqual(len(data["approvals"]), 1)

    def test_temporary_proposals_cannot_be_placed_inside_workspace(self):
        with patch("railslib.proposals.tempfile.gettempdir", return_value=str(self.root)):
            with self.assertRaisesRegex(RailsError, "external TMPDIR"):
                create(self.root, {"scope": "save", "initial_contract": initial(), "items": [item("onboarding")]})
        self.assertFalse(self.root.exists())

    def test_cv_without_url_and_optional_skips(self):
        self.onboard(skips=True)
        data, _, _ = load(self.root)
        self.assertIsNone(data["profile"]["linkedin_url"])
        self.assertEqual(len(data["knowledge"]["unknowns"]), 2)

    def test_onboarding_is_one_atomic_item(self):
        with self.assertRaisesRegex(RailsError, "atomic"):
            create(self.root, {"scope": "save", "initial_contract": initial(), "items": [item("one"), item("two")]})

    def test_partial_approval_does_not_leak_unselected_changes(self):
        self.onboard()
        proposal = create(self.root, {"scope": "save", "summary": "Two choices", "items": [
            item("one", [{"op": "set_value", "path": "strategy.positioning", "value": "Approved"}]),
            item("two", [{"op": "set_value", "path": "voice.humor", "value": "Unapproved"}])]})
        self.accept(proposal, ["one"])
        data, _, _ = load(self.root)
        self.assertEqual(data["strategy"]["positioning"], "Approved")
        self.assertIsNone(data["voice"]["humor"])
        with self.assertRaisesRegex(RailsError, "Stale"):
            self.accept(proposal, ["two"])

    def test_dependencies_require_explicit_selection(self):
        self.onboard()
        fact = {"id": "fact-new", "kind": "project", "text": "A fictional result", "event_date": None,
                "source_refs": [{"source_id": "source-new", "locator": None}], "evidence_status": "supplied", "sharing": "ask"}
        proposal = create(self.root, {"scope": "save", "items": [
            item("source", [{"op": "upsert_record", "path": "sources", "record": source("source-new")}]),
            item("fact", [{"op": "upsert_record", "path": "knowledge.facts", "record": fact}], depends=["source"])]})
        with self.assertRaisesRegex(RailsError, "dependencies"):
            self.accept(proposal, ["fact"])
        self.accept(proposal)

    def test_stale_manual_edit_is_not_overwritten(self):
        self.onboard()
        proposal = create(self.root, {"scope": "save", "items": [item("change", [
            {"op": "set_value", "path": "voice.register", "value": "plain"}])]})
        _, _, path = load(self.root)
        path.write_text(path.read_text() + "\nManual note\n")
        with self.assertRaisesRegex(RailsError, "Stale"):
            self.accept(proposal)
        self.assertTrue(path.read_text().endswith("Manual note\n"))

    def test_notes_outside_blocks_are_preserved(self):
        self.onboard()
        _, _, path = load(self.root)
        path.write_text(path.read_text() + "\n## My note\nKeep this exactly.\n")
        self.save([{"op": "set_value", "path": "voice.register", "value": "plain"}])
        self.assertIn("## My note\nKeep this exactly.", path.read_text())

    def test_wrong_scope_or_digest_is_rejected(self):
        p = create(self.root, {"scope": "save", "initial_contract": initial(), "items": [item("onboarding")]})
        auth = self.approval(p)
        auth["scope"] = "schedule"
        with self.assertRaisesRegex(RailsError, "scope/digest"):
            apply(p["proposal_path"], ["onboarding"], auth)
        self.assertFalse(self.root.exists())

    def test_already_applied_item_not_replayed(self):
        p = self.onboard()
        with self.assertRaises(RailsError):
            self.accept(p)

    def test_duplicate_blocks_and_keys_rejected(self):
        self.onboard()
        data, text, _ = load(self.root)
        with self.assertRaisesRegex(RailsError, "duplicate"):
            parse_contract(text + '\n<!-- li-rails:ideas -->\n```json\n[]\n```\n')
        with self.assertRaisesRegex(RailsError, "Duplicate JSON"):
            strict_json('{"x": 1, "x": 2}')
        with self.assertRaises(RailsError):
            strict_json('{"x": NaN}')

    def test_unknown_fields_versions_and_references_rejected(self):
        self.onboard()
        for mutate in (lambda d: d["meta"].update(schema_version=2),
                       lambda d: d["profile"].update(extra="unknown"),
                       lambda d: d["voice"]["sample_source_ids"].append("source-missing")):
            data, _, _ = load(self.root)
            mutate(data)
            with self.assertRaises(RailsError):
                validate_contract(data)

    def test_managed_path_traversal_and_symlinks(self):
        for relative in ("../escape", "/tmp/escape", "posts/../../escape", "posts\\escape", ".rails/receipt"):
            with self.assertRaises(RailsError):
                safe_path(self.root, relative)
        self.root.mkdir(parents=True)
        (self.root / "linked").symlink_to(self.area)
        with self.assertRaises(RailsError):
            safe_path(self.root, "linked/escape")

    def test_tampered_staged_artifact_invalidates_bundle(self):
        self.onboard()
        raw = self.area / "report.md"
        raw.write_text("Original report")
        p = create(self.root, {"scope": "save", "items": [item("report", [
            {"op": "write_artifact", "target": "reports/research/report.md", "source": str(raw)}])]})
        value, manifest = find_proposal(p["proposal_path"])
        (manifest.parent / value["items"][0]["operations"][0]["staged"]).write_text("Changed")
        with self.assertRaisesRegex(RailsError, "changed"):
            self.accept(p)

    def test_draft_save_editorial_readiness_and_revision(self):
        self.onboard()
        self.add_post()
        data, _, _ = load(self.root)
        self.assertEqual(data["posts"][0]["status"], "draft")
        self.ready()
        changed = post_data(copy_text="A revised fictional observation.")
        changed["post"]["content_revision"] = 2
        self.add_post(data=changed, entry=load(self.root)[0]["posts"][0])
        data, _, _ = load(self.root)
        self.assertEqual(data["posts"][0]["status"], "draft")
        self.assertIsNone(data["posts"][0]["ready_approval_id"])

    def test_direct_material_change_invalidates_editorial_approval(self):
        self.onboard()
        self.add_post()
        self.ready()
        data, _, _ = load(self.root)
        path = self.root / data["posts"][0]["path"]
        path.write_text(path.read_text().replace("check the small details", "ignore the small details"))
        with self.assertRaisesRegex(RailsError, "invalidated"):
            validate_workspace(data, self.root)

    def test_readiness_blocks_questions_required_assets_and_private_facts(self):
        for mode in ("questions", "assets", "private"):
            with self.subTest(mode=mode):
                if self.root.exists():
                    shutil.rmtree(self.root)
                self.onboard()
                doc = post_data()
                if mode == "questions":
                    doc["notes"]["unresolved_questions"] = ["Was this actually launched?"]
                elif mode == "assets":
                    doc["post"]["asset_requirement"] = "required"
                else:
                    fact = {"id": "fact-private", "kind": "work", "text": "Private fictional work", "event_date": None,
                        "source_refs": [{"source_id": "source-cv", "locator": None}], "evidence_status": "supplied", "sharing": "context_only"}
                    self.save([{"op": "upsert_record", "path": "knowledge.facts", "record": fact}])
                    doc["post"]["fact_ids"] = ["fact-private"]
                self.add_post(data=doc)
                with self.assertRaises(RailsError):
                    self.ready()

    def test_required_asset_hash_and_alt_text_are_fingerprinted(self):
        self.onboard()
        raw = b"fictional binary fixture"
        source_path = self.area / "asset.png"
        source_path.write_bytes(raw)
        doc = post_data()
        doc["post"].update(format="image", asset_requirement="required")
        doc["assets"] = [{"asset_id": "asset-one", "path": "posts/post-one/assets/image.png",
            "sha256": digest(raw), "media_type": "image/png", "byte_size": len(raw), "width": 1080, "height": 1080,
            "page_count": None, "duration_ms": None, "alt_text": "Fictional illustration", "document_title": None,
            "quality_checks": ["Synthetic fixture; no visual quality claim"]}]
        self.save([{"op": "write_artifact", "target": doc["assets"][0]["path"], "source": str(source_path)}])
        self.add_post(data=doc)
        self.ready()
        data, _, _ = load(self.root)
        post, read = read_post(self.root, data["posts"][0])
        old_hash = fingerprint(post, read)
        post["assets"][0]["alt_text"] = "Different alt text"
        self.assertNotEqual(old_hash, fingerprint(post, read))
        (self.root / doc["assets"][0]["path"]).write_bytes(b"Changed")
        with self.assertRaisesRegex(RailsError, "Attachment changed"):
            validate_workspace(data, self.root)

    def test_missing_asset_can_be_repaired_under_save_approval(self):
        self.onboard()
        raw = b"fictional approved bytes"
        source_path = self.area / "asset.png"
        source_path.write_bytes(raw)
        target = "posts/post-one/assets/image.png"
        doc = post_data()
        doc["post"].update(format="image", asset_requirement="required")
        doc["assets"] = [{"asset_id": "asset-one", "path": target, "sha256": digest(raw),
            "media_type": "image/png", "byte_size": len(raw), "width": 1080, "height": 1080,
            "page_count": None, "duration_ms": None, "alt_text": "Fictional image", "document_title": None, "quality_checks": []}]
        self.save([{"op": "write_artifact", "target": target, "source": str(source_path)}])
        self.add_post(data=doc)
        self.ready()
        (self.root / target).unlink()
        self.save([{"op": "write_artifact", "target": target, "source": str(source_path)}])
        data, _, _ = load(self.root)
        validate_workspace(data, self.root)
        self.assertEqual(data["posts"][0]["status"], "ready")

    def test_copy_whitespace_and_backticks_roundtrip(self):
        doc = post_data(copy_text="  Leading spaces\n```literal```\nlast line  \n")
        self.assertEqual(parse_post(render_post(doc))["copy"], doc["copy"])

    def test_locked_wording_is_not_silently_removed(self):
        self.onboard()
        doc = post_data()
        doc["post"]["locked_text"] = ["small details"]
        self.add_post(data=doc)
        replacement = post_data(copy_text="Different complete copy")
        replacement["post"]["content_revision"] = 2
        with self.assertRaisesRegex(RailsError, "locked"):
            self.add_post(data=replacement)

    def test_calendar_two_weeks_six_slots_and_existing_draft(self):
        self.onboard()
        self.save([{"op": "set_value", "path": "schedule", "value": schedule()}])
        self.add_post()
        data, _, _ = load(self.root)
        result = expand(data, 2, "2030-01-07")
        self.assertEqual(len(result["slots"]), 6)
        self.assertEqual([r["category"] for r in result["slots"]], ["serious", "serious", "light"] * 2)
        self.assertEqual(result["slots"][0]["existing_post_id"], "post-one")
        default = expand(data, 1, now=datetime(2026, 12, 9, 15, tzinfo=timezone.utc))
        self.assertEqual(default["start"], "2026-12-14")

    def test_calendar_exceptions_and_timezone_conversion(self):
        self.onboard()
        candidate = schedule()
        candidate["date_overrides"] = [
            {"id": "override-skip", "slot_id": "slot-fri", "local_date": "2030-01-11", "action": "skip", "replacement_time": None, "brief": None},
            {"id": "override-time", "slot_id": "slot-mon", "local_date": "2030-01-14", "action": "replace", "replacement_time": "11:00", "brief": "New time"}]
        self.save([{"op": "set_value", "path": "schedule", "value": candidate}])
        result = expand(load(self.root)[0], 2, "2030-01-07")
        self.assertEqual(len(result["slots"]), 5)
        shifted = next(s for s in result["slots"] if s["local_datetime"].startswith("2030-01-14"))
        self.assertEqual(shifted["utc"], "2030-01-14T14:00:00Z")

    def test_dst_gap_and_fold_are_not_silently_adjusted(self):
        for local in ("2027-03-14T02:30:00", "2027-11-07T01:30:00"):
            with self.assertRaisesRegex(RailsError, "nonexistent|ambiguous"):
                local_instant(local, "America/New_York")

    def test_status_is_readonly_and_date_does_not_publish(self):
        self.onboard()
        entry = post_index()
        entry["planned_for"]["local_datetime"] = "2000-01-03T09:00:00"
        self.add_post(entry=entry)
        before = {str(p): (p.read_bytes(), p.stat().st_mtime_ns) for p in self.area.rglob("*") if p.is_file()}
        result = dashboard(self.root)
        after = {str(p): (p.read_bytes(), p.stat().st_mtime_ns) for p in self.area.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(result["post_counts"]["published"], 0)

    def test_locate_returns_multiple_profiles(self):
        self.onboard()
        other = self.area / "linkedin-rails/other"
        data = initial()
        data["meta"]["username"] = "other"
        p = create(other, {"scope": "save", "initial_contract": data, "items": [item("onboarding")]})
        self.accept(p)
        self.assertEqual({r["username"] for r in locate(self.area / "linkedin-rails")}, {"example", "other"})

    def test_interrupted_transaction_recovers_prior_state(self):
        self.onboard()
        raw = self.area / "report.md"
        raw.write_text("A fictional report")
        p = create(self.root, {"scope": "save", "items": [item("report", [
            {"op": "write_artifact", "target": "reports/research/new.md", "source": str(raw)},
            {"op": "set_value", "path": "voice.register", "value": "changed"}])]})
        before = load(self.root)[1]
        auth = self.approval(p)
        with self.assertRaisesRegex(OSError, "Simulated"):
            apply(p["proposal_path"], auth["item_ids"], auth, fail_after=1)
        recovered = recover(self.root)
        self.assertEqual(len(recovered["rolled_back"]), 1)
        self.assertEqual(load(self.root)[1], before)
        self.assertFalse((self.root / "reports/research/new.md").exists())

    def test_recovery_refuses_later_manual_changes(self):
        self.onboard()
        raw = self.area / "report.md"
        raw.write_text("Report")
        p = create(self.root, {"scope": "save", "items": [item("report", [
            {"op": "write_artifact", "target": "reports/new.md", "source": str(raw)},
            {"op": "set_value", "path": "voice.register", "value": "changed"}])]})
        auth = self.approval(p)
        with self.assertRaises(OSError):
            apply(p["proposal_path"], auth["item_ids"], auth, fail_after=1)
        path = self.root / "li-rails-example.md"
        path.write_text(path.read_text() + "\nLater user edit\n")
        with self.assertRaisesRegex(RailsError, "later edits"):
            recover(self.root)

    def test_scheduling_requires_ready_date_and_matching_account(self):
        self.onboard()
        self.add_post()
        with self.assertRaisesRegex(RailsError, "ready"):
            schedule_manifest(self.root, ["post-one"], "https://www.linkedin.com/in/example", "https://www.linkedin.com/in/example")
        self.ready()
        with self.assertRaisesRegex(RailsError, "match"):
            schedule_manifest(self.root, ["post-one"], "https://www.linkedin.com/in/example", "https://www.linkedin.com/in/other")

    def test_elapsed_date_does_not_schedule(self):
        self.onboard()
        entry = post_index()
        entry["planned_for"]["local_datetime"] = "2000-01-03T09:00:00"
        self.add_post(entry=entry)
        self.ready()
        with self.assertRaisesRegex(RailsError, "future"):
            self.authorize_schedule()

    def test_authorization_alone_does_not_mark_scheduled(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        self.assertEqual(load(self.root)[0]["posts"][0]["status"], "ready")
        value, _ = find_proposal(p["proposal_path"])
        self.assertTrue((self.root / f"reports/scheduling/{value['id']}-manifest.json").exists())

    def test_verified_result_and_idempotent_replay(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        result = self.result(p)
        record_result(p["proposal_path"], result)
        data, _, _ = load(self.root)
        self.assertEqual(data["posts"][0]["status"], "scheduled")
        validate_workspace(data, self.root)
        revision = data["meta"]["revision"]
        self.assertTrue(record_result(p["proposal_path"], result)["already_recorded"])
        self.assertEqual(load(self.root)[0]["meta"]["revision"], revision)

    def test_unapproved_or_mismatching_results_are_rejected(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = schedule_manifest(self.root, ["post-one"], "https://www.linkedin.com/in/example", "https://www.linkedin.com/in/example")
        result = self.result(p)
        with self.assertRaisesRegex(RailsError, "No recorded"):
            record_result(p["proposal_path"], result)
        self.accept(p)
        result["publish_at_utc"] = "2030-01-08T12:00:00Z"
        with self.assertRaisesRegex(RailsError, "differs"):
            record_result(p["proposal_path"], result)

    def test_remote_success_local_failure_keeps_receipt_and_blocks_resubmission(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        result = self.result(p)
        with patch("railslib.proposals.transact", side_effect=OSError("local disk failure")):
            with self.assertRaisesRegex(OSError, "disk"):
                record_result(p["proposal_path"], result)
        self.assertEqual(load(self.root)[0]["posts"][0]["status"], "ready")
        self.assertTrue(list((self.root / ".rails/receipts").glob("*.json")))
        with self.assertRaisesRegex(RailsError, "receipts"):
            self.authorize_schedule()
        record_result(p["proposal_path"], result)
        self.assertEqual(load(self.root)[0]["posts"][0]["status"], "scheduled")

    def test_retained_manifest_works_after_temp_proposal_is_removed(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        result = self.result(p)
        value, _ = find_proposal(p["proposal_path"])
        shutil.rmtree(p["proposal_path"])
        retained = self.root / f"reports/scheduling/{value['id']}-manifest.json"
        record_result(retained, result)
        self.assertEqual(load(self.root)[0]["posts"][0]["status"], "scheduled")

    def test_show_retained_manifest_writes_only_temporary_previews(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        value, _ = find_proposal(p["proposal_path"])
        retained = self.root / f"reports/scheduling/{value['id']}-manifest.json"
        before = {str(f): (f.read_bytes(), f.stat().st_mtime_ns) for f in self.root.rglob("*") if f.is_file()}
        preview = show(retained)
        after = {str(f): (f.read_bytes(), f.stat().st_mtime_ns) for f in self.root.rglob("*") if f.is_file()}
        self.assertEqual(before, after)
        self.assertFalse(Path(preview["review_path"]).is_relative_to(self.root))

    def test_copied_workspace_records_results_at_its_current_location(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        result = self.result(p)
        value, _ = find_proposal(p["proposal_path"])
        moved = self.area / "moved/example"
        moved.parent.mkdir()
        self.root.rename(moved)
        retained = moved / f"reports/scheduling/{value['id']}-manifest.json"
        record_result(retained, result)
        self.assertFalse(self.root.exists())
        data, _, _ = load(moved)
        validate_workspace(data, moved)
        self.assertEqual(data["posts"][0]["status"], "scheduled")

    def test_save_preview_contains_the_complete_candidate_master(self):
        p = create(self.root, {"scope": "save", "initial_contract": initial(), "items": [item("onboarding")]})
        preview = show(p["proposal_path"])
        data = parse_contract(Path(preview["candidate_master_path"]).read_text())
        self.assertEqual(data["profile"]["display_name"], "Example Author")
        self.assertFalse(self.root.exists())

    def test_scheduled_post_can_later_be_confirmed_published(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        result = self.result(p)
        record_result(p["proposal_path"], result)
        result.update(state="published", published_at_utc="2030-01-07T12:00:00Z",
                      confirmed_at="2030-01-07T12:01:00Z", post_url="https://www.linkedin.com/feed/update/urn:li:activity:fictional",
                      evidence="Fictional publication view: matching account, copy, assets and publication time")
        record_result(p["proposal_path"], result)
        data, _, _ = load(self.root)
        self.assertEqual(data["posts"][0]["status"], "published")
        self.assertFalse(dashboard(self.root)["unreconciled_receipts"])
        validate_workspace(data, self.root)

    def test_durable_receipt_blocks_retry_after_temp_expiry_and_local_failure(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        result = self.result(p)
        with patch("railslib.proposals.transact", side_effect=OSError("local failure")):
            with self.assertRaises(OSError):
                record_result(p["proposal_path"], result)
        shutil.rmtree(p["proposal_path"])
        with self.assertRaisesRegex(RailsError, "receipts"):
            self.authorize_schedule()

    def test_publication_result_requires_real_evidence_and_timestamp(self):
        self.onboard()
        self.add_post()
        self.ready()
        p = self.authorize_schedule()
        result = self.result(p)
        result["evidence"] = ""
        with self.assertRaisesRegex(RailsError, "evidence"):
            record_result(p["proposal_path"], result)
        result.update(state="published", evidence="Fictional view")
        with self.assertRaisesRegex(RailsError, "publication timestamp"):
            record_result(p["proposal_path"], result)

    def test_ordinary_save_cannot_create_remote_state(self):
        self.onboard()
        self.add_post()
        entry = load(self.root)[0]["posts"][0]
        entry.update(status="scheduled", remote={"publish_at_utc": "2030-01-07T12:00:00Z", "published_at_utc": None,
            "post_url": None, "confirmed_at": utc_now(), "evidence_ref": "reports/fake.json"})
        with self.assertRaisesRegex(RailsError, "Remote state"):
            self.save([{"op": "upsert_record", "path": "posts", "record": entry}])

    def test_material_hash_includes_asset_order(self):
        doc = post_data()
        doc["post"].update(format="multi_image", asset_requirement="required")
        binaries = {"one.png": b"one", "two.png": b"two"}
        for name, raw in binaries.items():
            doc["assets"].append({"asset_id": "asset-" + name.split(".")[0], "path": name, "sha256": digest(raw),
                "media_type": "image/png", "byte_size": len(raw), "width": 1080, "height": 1080,
                "page_count": None, "duration_ms": None, "alt_text": name, "document_title": None, "quality_checks": []})
        old = fingerprint(doc, binaries.__getitem__)
        doc["assets"].reverse()
        self.assertNotEqual(old, fingerprint(doc, binaries.__getitem__))

    def test_partial_browser_success_keeps_other_post_ready(self):
        self.onboard()
        self.add_post()
        second = post_index("post-two")
        second["planned_for"]["local_datetime"] = "2030-01-09T09:00:00"
        self.add_post("post-two", entry=second)
        self.ready("post-one")
        self.ready("post-two")
        p = self.authorize_schedule(["post-one", "post-two"])
        record_result(p["proposal_path"], self.result(p))
        self.assertEqual([e["status"] for e in load(self.root)[0]["posts"]], ["scheduled", "ready"])

    def test_cli_template_and_error_exit(self):
        result = subprocess.run([sys.executable, str(SCRIPTS / "rails.py"), "template"], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(set(parse_contract(result.stdout)), set(blank_contract()))
        result = subprocess.run([sys.executable, str(SCRIPTS / "rails.py"), "validate", "--workspace", str(self.root)], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("error", json.loads(result.stderr))


class AnalyticsTests(unittest.TestCase):
    def dataset(self):
        return {"schema_version": 1, "column_mapping": {"impressions": "Sheet1!C"},
                "metric_definitions": {"impressions": "Cumulative impressions; count", "clicks": "Clicks; count"}, "rows": []}

    def row(self, value=100, observed="2026-12-01T12:00:00Z"):
        return {"post_key": "fictional-1", "published_at": "2026-11-01T12:00:00Z", "observed_at": observed,
                "window_kind": "snapshot", "period_start": None, "period_end": None,
                "metrics": {"impressions": value, "clicks": None}}

    def test_snapshots_are_not_summed_and_missing_is_not_zero(self):
        dataset = self.dataset()
        dataset["rows"] = [self.row(), self.row(200, "2026-12-02T12:00:00Z")]
        result = summarize(dataset)
        self.assertEqual(result["retained_rows"], 1)
        stats = result["cohorts"][0]["metrics"]
        self.assertEqual(stats["impressions"]["mean"], 200)
        self.assertIsNone(stats["clicks"]["mean"])
        self.assertEqual(stats["clicks"]["missing"], 1)

    def test_overlapping_intervals_are_separate(self):
        dataset = self.dataset()
        first, second = self.row(), self.row(150)
        first.update(window_kind="interval", period_start="2026-11-01", period_end="2026-11-15")
        second.update(window_kind="interval", period_start="2026-11-10", period_end="2026-11-30")
        dataset["rows"] = [first, second]
        result = summarize(dataset)
        self.assertEqual(len(result["cohorts"]), 2)
        self.assertTrue(any("Overlapping" in warning for warning in result["warnings"]))

    def test_conflicting_snapshots_and_invalid_metrics_rejected(self):
        dataset = self.dataset()
        dataset["rows"] = [self.row(), self.row(999)]
        with self.assertRaisesRegex(RailsError, "Conflicting"):
            summarize(dataset)
        for invalid in (-1, True, float("nan"), "100"):
            dataset["rows"] = [self.row(invalid)]
            with self.assertRaises(RailsError):
                summarize(dataset)


if __name__ == "__main__":
    unittest.main()
