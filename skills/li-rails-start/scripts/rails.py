#!/usr/bin/env python3
"""Local consistency tools for LinkedIn Rails. Human approval is obtained by the skill."""
import argparse
import json
import sys
from pathlib import Path

from railslib import RailsError
from railslib.calendar import expand
from railslib.documents import render_contract, strict_json, validate_workspace
from railslib.metrics import summarize
from railslib.proposals import apply, create, record_result, schedule_manifest, show
from railslib.schema import blank_contract
from railslib.status import dashboard
from railslib.workspace import load, locate, recover


def read_json(path):
    return strict_json(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("locate", help="Discover all profiles without choosing one")
    p.add_argument("--root", default=".")
    sub.add_parser("template", help="Print the blank master template to stdout")
    for name in ("validate", "status", "calendar"):
        p = sub.add_parser(name)
        p.add_argument("--workspace", required=True)
        if name in ("calendar", "status"):
            p.add_argument("--weeks", type=int, default=2 if name == "status" else None, required=name == "calendar")
        if name == "calendar":
            p.add_argument("--start")
    p = sub.add_parser("proposal")
    actions = p.add_subparsers(dest="action", required=True)
    p = actions.add_parser("create")
    p.add_argument("--workspace", required=True)
    p.add_argument("--spec", required=True, help="JSON file; artifact sources may be absolute paths")
    p = actions.add_parser("show")
    p.add_argument("--proposal", required=True)
    p = actions.add_parser("apply")
    p.add_argument("--proposal", required=True)
    p.add_argument("--items", nargs="+", required=True)
    p.add_argument("--approval-file", required=True, help="JSON record of actual user approval")
    p = sub.add_parser("schedule-manifest")
    p.add_argument("--workspace", required=True)
    p.add_argument("--posts", nargs="+", required=True)
    p.add_argument("--account-url", required=True)
    p.add_argument("--verified-account-url", required=True, help="Personal profile observed in the live browser")
    p = sub.add_parser("record-result")
    p.add_argument("--proposal", required=True)
    p.add_argument("--result-file", required=True)
    p = sub.add_parser("recover", help="Restore approved local files from an interrupted transaction")
    p.add_argument("--workspace", required=True)
    p.add_argument("--clear-dead-lock", action="store_true")
    p = sub.add_parser("analytics-summary", help="Summarize an explicitly mapped normalized export")
    p.add_argument("--dataset", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "template":
            print(render_contract(blank_contract()), end="")
            return 0
        if args.command == "locate":
            result = locate(args.root)
        elif args.command == "validate":
            data, _, _ = load(args.workspace)
            validate_workspace(data, args.workspace)
            result = {"valid": True, "schema_version": 1, "revision": data["meta"]["revision"]}
        elif args.command == "calendar":
            data, _, _ = load(args.workspace)
            result = expand(data, args.weeks, args.start)
        elif args.command == "status":
            result = dashboard(args.workspace, args.weeks)
        elif args.command == "proposal":
            if args.action == "create":
                result = create(args.workspace, read_json(args.spec))
            elif args.action == "show":
                result = show(args.proposal)
            else:
                result = apply(args.proposal, args.items, read_json(args.approval_file))
        elif args.command == "schedule-manifest":
            result = schedule_manifest(args.workspace, args.posts, args.account_url, args.verified_account_url)
        elif args.command == "record-result":
            result = record_result(args.proposal, read_json(args.result_file))
        elif args.command == "recover":
            result = recover(args.workspace, args.clear_dead_lock)
        else:
            result = summarize(read_json(args.dataset))
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    except (RailsError, OSError, UnicodeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    except (KeyError, TypeError, IndexError) as exc:
        print(json.dumps({"error": "Malformed input: " + str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
