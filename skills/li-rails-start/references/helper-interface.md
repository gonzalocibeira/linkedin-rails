# Local helper interface

Run `python3 <installed-li-rails-start>/scripts/rails.py …`, resolving the actual installed directory. All commands use Python 3.9+ and the standard library. An IANA timezone database is required for calendar operations. Host document/rendering/browser tools are separate capabilities.

Commands emit JSON to stdout (except `template`, which emits Markdown). Errors emit JSON to stderr and exit 2. Use structured JSON files for specs, approval records and browser results; do not interpolate user text into shell commands. Create those input files in OS temporary storage.

## Discovery, validation and reading

```sh
python3 /resolved/skills/li-rails-start/scripts/rails.py locate --root .
python3 /resolved/skills/li-rails-start/scripts/rails.py template
python3 /resolved/skills/li-rails-start/scripts/rails.py validate --workspace linkedin-rails/example
python3 /resolved/skills/li-rails-start/scripts/rails.py calendar --workspace linkedin-rails/example --weeks 2 --start 2026-12-14
python3 /resolved/skills/li-rails-start/scripts/rails.py status --workspace linkedin-rails/example --weeks 2
```

Never silently select one of several discovered profiles. `calendar` defaults to the next Monday in the schedule's timezone and returns an inclusive-start/exclusive-end horizon, exact local/UTC instants and existing occupancy. Gaps/folds caused by daylight saving are blockers requiring another explicitly reviewed time.

Candidate schedule preview before approval can use `railslib.calendar.expand(candidate_contract, weeks, start)` in the host Python environment, after adding the installed scripts directory to `sys.path`. This reads temporary data and does not save the candidate workspace.

## Save proposals

A spec contains `scope`, `summary`, `items`, and, only for first creation, `initial_contract`. Initial creation is one atomic review item containing the filled master-contract object and any first report/source file operations. The helper fills missing workspace ID/creation timestamps; confirmed username and display name are supplied by intake.

Each item has exactly `id`, `summary`, `depends_on`, `post_ids`, `operations`. `depends_on` and `post_ids` are string arrays. Include post IDs when the item concerns their copy/assets so the review includes complete copy and attachment metadata.

Supported operations:

```json
{
  "scope": "save",
  "summary": "Save a new public fact and draft",
  "items": [
    {
      "id": "context",
      "summary": "Add the source and supported fact",
      "depends_on": [],
      "post_ids": [],
      "operations": [
        {"op": "set_value", "path": "strategy.positioning", "value": "An explicitly reviewed positioning statement"}
      ]
    }
  ]
}
```

- `set_value`: `op`, dotted object-key `path`, `value`. No numeric array paths; no writes to meta/approvals/changes.
- `upsert_record`: `op`, collection `path` (such as `knowledge.facts`), complete `record` with stable ID. Append new records or replace the matching record. Do not pass a full combined array for independently approvable records.
- `write_artifact`: `op`, workspace-relative `target`, temporary input-file `source`. The helper copies the source into the review bundle and hashes its bytes. Canonical master files and `.rails/` are protected from this operation.

For new posts, group the post-file write and index upsert in one item; dependencies include selected sources/facts/ideas. For an asset revision, group the binary and updated post manifest. Applying a subset rebuilds state from selected operations rather than copying a combined candidate master containing unselected records.

```sh
python3 /resolved/skills/li-rails-start/scripts/rails.py proposal create --workspace linkedin-rails/example --spec /tmp/rails-save.json
python3 /resolved/skills/li-rails-start/scripts/rails.py proposal show --proposal /returned/proposal/path
```

The response provides a proposal path, review Markdown and bundle hash. Stage candidates under the returned OS temporary proposal area; `review.md` and its previews are not canonical. Show readable Markdown previews and display actual image/PDF/GIF outputs with host tools. Staged files preserve the target extension for previews; a file link does not replace visual inspection.

Only after an actual user response, create an approval file:

```json
{
  "scope": "save",
  "item_ids": ["context"],
  "bundle_sha256": "the exact returned 64-character digest",
  "user_instruction": "A faithful record of the actual user's approval for these items"
}
```

```sh
python3 /resolved/skills/li-rails-start/scripts/rails.py proposal apply --proposal /returned/proposal/path --items context --approval-file /tmp/rails-approval.json
```

The user does not type helper JSON; the skill records consent after it is given. Missing dependencies, already applied items and stale files are errors. A partially applied bundle's remainder needs a fresh proposal/review because its base changed. Refused application does not silently rebase or merge approval.

## Editorial approval

Use `scope: editorial`; each item has saved `post_ids`, empty `operations` and normal summary/dependencies. Create/show it, perform preflight, obtain editorial approval, and apply selected items. This records fingerprints and marks those saved posts ready without modifying publication material. Save revisions in a separate prior proposal. The helper rejects unresolved questions, missing required assets and cited unconfirmed/nonpublic facts.

## Scheduling authorization and receipts

```sh
python3 /resolved/skills/li-rails-start/scripts/rails.py schedule-manifest --workspace linkedin-rails/example --posts post-example --account-url https://www.linkedin.com/in/example --verified-account-url https://www.linkedin.com/in/example
```

The verified URL must actually have been observed in the browser. The manifest includes copy, asset metadata, exact account/local times/UTC instants and material hashes. It does not upload anything. Obtain scope `schedule` approval, then `proposal apply` with selected post IDs as item IDs. This records consent, preserving ready status until verified results arrive.

An approved manifest is retained at `reports/scheduling/<proposal-id>-manifest.json`; use it even after the OS clears temporary proposals. Before executing each item, validate current material/date/account against this manifest and inspect the queue for duplicates.

When moving a workspace, copy the entire directory and use that retained manifest at its new location for results. It binds to the current directory through the unchanged workspace ID while retaining the original approval digest. Retained manifests are audit records and cannot be applied again as new scheduling consent.

`record-result --proposal <path> --result-file <file>` takes:

```json
{
  "post_id": "post-example",
  "state": "scheduled",
  "account_url": "https://www.linkedin.com/in/example",
  "material_sha256": "approved publication fingerprint",
  "publish_at_utc": "2030-01-07T12:00:00Z",
  "published_at_utc": null,
  "post_url": null,
  "confirmed_at": "2026-12-09T12:00:00Z",
  "evidence": "Actual observed queue/confirmation details, including account and publication time"
}
```

Use the actual observed values. Published results also require an observed publication timestamp. A scheduling approval must cover the post, account and fingerprint. The command saves a receipt before the canonical update, verifies unchanged material/dates, and records status/evidence. It is idempotent for the same result; conflicting receipts require reconciliation. Repeat a retained verified result after repairing a local transaction, never the browser submission.

## Recovery and analysis

```sh
python3 /resolved/skills/li-rails-start/scripts/rails.py recover --workspace linkedin-rails/example
python3 /resolved/skills/li-rails-start/scripts/rails.py analytics-summary --dataset /tmp/rails-normalized.json
```

Recovery restores incomplete local transactions whose target hashes still match expected old/new bytes. It stops on later edits or corrupt backups. `--clear-dead-lock` only removes a lock whose process no longer exists. Never clear a live lock or undo browser effects as a local recovery shortcut.

Analytics-summary reads the [normalized format](analytics-format.md), emits deduplicated rows/cohort statistics and limitations, and writes no workspace files. Artifact parsing/column interpretation remains the agent's job using available host readers.
