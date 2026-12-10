#!/usr/bin/env python3
"""Validate package resources and exercise clean Codex/Claude installations offline."""
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/li-rails-start/scripts"))
from railslib.documents import parse_contract, parse_post
from railslib.schema import blank_contract

EXPECTED = {"start", "help", "set-schedule", "ideas", "draft-schedule", "draft", "asset", "review",
            "research", "update", "analyze", "post-schedule", "status"}
LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def check_links(base):
    for path in base.rglob("*.md"):
        if {".git", ".venv", "linkedin-rails"} & set(path.relative_to(base).parts):
            continue
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            if target.startswith(("https://", "http://", "#", "mailto:")):
                continue
            target = target.split("#", 1)[0]
            if not (path.parent / target).exists():
                raise ValueError(f"Broken resource link in {path}: {target}")


def check_skill(skill):
    raw = (skill / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)\n---\n", raw, re.S)
    if not match:
        raise ValueError(f"Missing frontmatter: {skill}")
    fields = dict(line.split(": ", 1) for line in match.group(1).splitlines())
    if set(fields) != {"name", "description"} or fields["name"] != skill.name or not fields["description"]:
        raise ValueError(f"Invalid skill identity/description: {skill}")
    if len(fields["name"]) > 64 or not re.fullmatch(r"[a-z0-9-]+", fields["name"]):
        raise ValueError(f"Invalid name: {skill}")
    # Our metadata uses quoted one-line JSON strings, a strict subset of YAML.
    metadata = (skill / "agents/openai.yaml").read_text(encoding="utf-8")
    values = {}
    for line in metadata.splitlines():
        if re.match(r"  [a-z_]+: \"", line):
            key, value = line.strip().split(": ", 1)
            values[key] = json.loads(value)
    if not 25 <= len(values["short_description"]) <= 64 or not values["default_prompt"].startswith("Use $" + skill.name + " "):
        raise ValueError(f"Invalid UI metadata: {skill}")
    if "  allow_implicit_invocation: true" not in metadata:
        raise ValueError(f"Skill discovery unexpectedly disabled: {skill}")
    for field in ("icon_small", "icon_large"):
        ET.parse(skill / values[field])


def run(helper, *args):
    result = subprocess.run([sys.executable, str(helper), *args], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"Installed helper failed: {args}: {result.stderr}")
    return result.stdout


def check_install(destination):
    for source in (ROOT / "skills").glob("li-rails-*"):
        shutil.copytree(source, destination / source.name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    check_links(destination)
    helper = destination / "li-rails-start/scripts/rails.py"
    data = parse_contract(run(helper, "template"))
    data["meta"]["username"] = "fictional-install"
    data["profile"]["display_name"] = "Fictional Installation Author"
    area = destination.parent / "check-files"
    area.mkdir()
    workspace = area / "linkedin-rails/fictional-install"
    spec = {"scope": "save", "summary": "Synthetic offline installation test", "initial_contract": data,
            "items": [{"id": "onboarding", "summary": "Synthetic test fixture", "depends_on": [], "post_ids": [], "operations": []}]}
    spec_path = area / "spec.json"
    spec_path.write_text(json.dumps(spec))
    proposal = json.loads(run(helper, "proposal", "create", "--workspace", str(workspace), "--spec", str(spec_path)))
    if workspace.exists():
        raise ValueError("Clean installation wrote canonical state before synthetic approval")
    approval_path = area / "approval.json"
    approval_path.write_text(json.dumps({"scope": "save", "item_ids": ["onboarding"],
        "bundle_sha256": proposal["bundle_sha256"], "user_instruction": "Synthetic offline test approval"}))
    run(helper, "proposal", "apply", "--proposal", proposal["proposal_path"], "--items", "onboarding", "--approval-file", str(approval_path))
    run(helper, "validate", "--workspace", str(workspace))
    run(helper, "status", "--workspace", str(workspace))
    # Only this check's synthetic previews are removed; personal review bundles are untouched.
    shutil.rmtree(proposal["proposal_path"])


def main():
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if {p.parent.name for p in skills} != {"li-rails-" + n for n in EXPECTED}:
        raise ValueError("Expected exactly thirteen Rails skills, with no legacy skills")
    for path in skills:
        check_skill(path.parent)
    check_links(ROOT)
    reference = ROOT / "skills/li-rails-start/references"
    if parse_contract((reference / "master-template.md").read_text()) != blank_contract():
        raise ValueError("Master template drifted from helper defaults")
    parse_post((reference / "post-template.md").read_text())
    for name, dimensions in (("logo", (512, 512)), ("mark", (512, 512)), ("mark-mono", (512, 512)),
                             ("wordmark", (1056, 432)), ("wordmark-dark", (1056, 432)), ("wordmark-transparent", (1056, 432))):
        asset = ROOT / "assets" / name
        ET.parse(asset.with_suffix(".svg"))
        raw = asset.with_suffix(".png").read_bytes()
        if raw[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", raw[16:24]) != dimensions:
            raise ValueError(f"Missing or invalid brand export: {name}")
    for language, filename in (("en", "rails-map.png"), ("es", "rails-map-es.png")):
        image = ROOT / "skills/li-rails-help/assets" / filename
        raw = image.read_bytes()
        if raw[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", raw[16:24]) != (1680, 1160):
            raise ValueError(f"Missing or invalid {language} help image")
        svg = ET.parse(image.with_suffix(".svg"))
        if svg.getroot().get("{http://www.w3.org/XML/1998/namespace}lang") != language:
            raise ValueError(f"Incorrect summary image language: {language}")
        labels = {node.text for node in svg.iter("{http://www.w3.org/2000/svg}text")}
        if not EXPECTED <= labels:
            raise ValueError(f"Summary image omits or renames a skill: {language}")
    with tempfile.TemporaryDirectory(prefix="rails-installs-") as tmp:
        for host in (".agents", ".claude"):
            check_install(Path(tmp) / host / "skills")
    print("Checked 13 skill definitions, UI metadata, resource links, templates, artwork, and clean Codex/Claude installations.")


if __name__ == "__main__":
    main()
