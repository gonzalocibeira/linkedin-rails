# LinkedIn Rails contract v1

Read this before using or changing a Rails workspace. [Master template](master-template.md), [post template](post-template.md), [helper interface](helper-interface.md), [approval protocol](approval-protocol.md), and [analytics format](analytics-format.md) are the supporting resources. The implementation is in `../scripts/railslib/schema.py` and `documents.py`.

## Representation and ownership

The canonical path is `linkedin-rails/<username>/li-rails-<username>.md`. Confirm a lowercase username matching `[a-z0-9][a-z0-9_-]{0,79}`. The directory, filename and metadata username match. Personal profiles use distinct workspaces; never merge people silently.

Each fixed heading is followed by `<!-- li-rails:<section-key> -->` and exactly one JSON fence. The post's `copy` block instead uses a `text` fence. The marker must be immediately followed by the fence on the next line. Longer backtick fences are supported if a copy contains backticks. Do not embed a managed marker inside another block. Duplicate markers/JSON keys, unknown fields and nonfinite JSON values are errors.

All fields in this reference/template are required. Nullable fields use null for unknown/not applicable values. Arrays are empty when unavailable, not fabricated. Preserve human Markdown outside blocks. JSON is authoritative; do not maintain conflicting prose copies of state.

Meta and append-only approval/change bookkeeping are helper-managed. A schema version other than 1 requires a separately reviewed migration. Sources/ideas/posts/reports are referenced by stable unique prefixed IDs, never array positions. IDs match `[a-z][a-z0-9]*-[A-Za-z0-9][A-Za-z0-9-]*`; examples are `source-profile`, `fact-prototype`, `post-8ae4`. Generate new IDs; do not recycle an archived one.

All timestamps are UTC ISO timestamps (`2026-12-09T12:00:00Z`). Date fields use `YYYY-MM-DD` or null; preserve partial career dates in the free-text `period` field. Local publication timestamps use `YYYY-MM-DDTHH:MM:SS` without an offset plus an IANA timezone. The helper rejects ambiguous/nonexistent daylight-saving times instead of choosing an offset. All managed paths are POSIX paths relative to the workspace; parent traversal and symlinks are rejected. A source `origin` is descriptive and can reference an external original; it is not a managed write path.

## Master sections

| Key | Shape and meaning |
| --- | --- |
| `meta` | `schema_version` = 1, `workspace_id` string, confirmed `username`, positive integer `revision`, UTC `created_at`, UTC `updated_at`. The helper fills missing creation metadata in an initial proposal. |
| `profile` | Required nonempty `display_name`; nullable strings `linkedin_url`, `headline`, `location`, `about`; `career[]`, `education[]`, `skills[]` (strings), `source_refs[]`. A CV without a profile URL can onboard; scheduling needs a confirmed personal URL. |
| `strategy` | Nullable `positioning`; `goals[]`, `audiences[]`, `pillars[]`. These are approved editorial choices, not assertions that the user already expressed an inferred goal. |
| `voice` | Nullable strings `language`, `locale`, `register`, `technical_depth`, `rhythm`, `humor`, `length_guidance`, `formatting`, `emoji_policy`, `hashtag_policy`, `cta_policy`; `sample_source_ids[]`, `rules[]`. Language/locale use the author's explicit language variety when known. |
| `visuals` | Arrays `preferred_formats`, `styles`, `palette`, `typography`, `reference_asset_paths`, `rules`. All but rules are strings; format strings use the format enum. Reference paths point to actual approved workspace files. |
| `sharing` | `default_visibility` (sharing enum), string arrays `excluded_topics`, `private_entities`, `redaction_rules`, boolean `retain_original_exports`. Default `ask` and false. This visibility classifies source material; it is separate from a LinkedIn post's audience setting. |
| `sources` | Source records. Original exports are retained only by explicit choice; useful normalized knowledge/metadata still lives here. |
| `knowledge` | `facts[]`, `stories[]`, `unknowns[]` (plain questions/gaps). Source-backed facts and possible editorial angles are distinct. |
| `schedule` | Boolean `configured`; nullable IANA `timezone`; `week_start` = `monday`; `slots[]`; `date_overrides[]`. Configured schedules require timezone and at least one slot. |
| `ideas` | Approved backlog records. |
| `posts` | Post index, authoritative for workflow status and planned/remote publication state. Full publication material is in companion post files. |
| `research` | `runs[]`, `findings[]`. Detailed reasoning is in reports; concise applicable findings remain in the master. |
| `analytics` | `imports[]`, `insights[]`. Normalized rows/reports are companions; accepted findings remain in the master. |
| `experiments` | Explicit hypothesis/change/measurement records; saving a proposed experiment is not activating or proving it. |
| `approvals` | Helper-managed records of actual user approval. |
| `changes` | Helper-managed revision history; transaction backups preserve earlier bytes. |

## Record shapes

Fields below are required; `?` means the value can be null. An unmarked field is nonnullable. Free-text strings describe information without inventing extra keys. ID arrays are arrays of strings.

| Record | Exact fields |
| --- | --- |
| Evidence reference | `source_id`, `locator?` (page/sheet/cell/section/URL fragment). |
| Source | `id`, `kind`, `label`, `origin`, `captured_at`, `as_of?`, `period_start?`, `period_end?`, `sha256?`, `sharing`. Hash is lowercase SHA-256 of the actual source file when available; do not invent one for a URL. |
| Career | `id`, `title`, `organization`, `period?`, `description?`, `source_refs[]`. |
| Education | `id`, `qualification`, `institution`, `period?`, `source_refs[]`. |
| Goal | `id`, `description`, `priority`, `success_measure?`, `horizon?`. |
| Audience | `id`, `description`, `needs[]` (strings), `language?`. |
| Pillar | `id`, `name`, `perspective?`, `audience_ids[]`, `fact_ids[]`. |
| Rule | `id`, `instruction`, `scope` = `{kind, ref?}`, `source_refs[]`. Global scope requires null ref; pillar/post scopes reference their IDs; format scope references a format enum. |
| Fact | `id`, `kind` (descriptive string), `text`, `event_date?`, `source_refs[]`, `evidence_status`, `sharing`. `supplied` does not mean independently verified. |
| Story | `id`, `summary`, `fact_ids[]`, `possible_angles[]` (strings). |
| Slot | `id`, `weekday` (integer 1 = Monday through 7 = Sunday), `local_time` (`HH:MM`), `category`, `preferred_pillar_ids[]`, `preferred_format?`, `brief?`. Duplicate weekly times are rejected. |
| Date override | `id`, `slot_id`, `local_date`, `action`, `replacement_time?`, `brief?`. Override date matches the slot weekday; replace requires HH:MM; skip requires null replacement time. |
| Idea | `id`, `title`, `angle`, `pillar_id?`, `audience_id?`, `fact_ids[]`, `source_refs[]`, `suggested_format?`, `timeliness?`, `expires_on?`, `status`, `post_ids[]`. |
| Post index | `id`, `path`, `status`, `idea_ids[]`, `planned_for?`, `ready_approval_id?`, `remote?`. |
| Planned publication | `slot_id?`, `local_datetime`, `timezone`. Snapshot the actual planned timezone; changing the recurrence does not alter this instant. |
| Remote publication | `publish_at_utc?`, `published_at_utc?`, `post_url?`, `confirmed_at`, `evidence_ref`. Evidence is an actual saved receipt path. Scheduled status needs publish_at; published status needs published_at. |
| Research run | `id`, `report_path`, `source_ids[]`, `completed_at`. |
| Finding | `id`, `text`, `source_refs[]`, `pillar_ids[]`, `checked_at`, `confidence`, `status`, `supersedes_id?`. Confidence reasoning belongs in the report. |
| Analytics import | `id`, `source_ids[]`, `normalized_path`, `report_path`, `period_start?`, `period_end?`, `imported_at`, `row_count` (nonnegative integer), `available_metrics[]`, `metric_definitions` (string-to-string object). |
| Insight | `id`, `finding`, `import_ids[]`, `post_ids[]`, `sample_size` (nonnegative integer), `recommendation`, `limitations[]` (strings). |
| Experiment | `id`, `hypothesis`, `change`, `metric`, `baseline?`, `start_on?`, `end_on?`, `post_ids[]`, `status`, `result?`. Explain the comparison method in baseline/change or the linked analysis. |
| Approval | `id`, `proposal_id`, `scope`, `item_ids[]`, `bundle_sha256`, `material_hashes` (post-ID to SHA-256 object), `approved_at`, `user_instruction`. The instruction records actual user consent. |
| Change | `revision`, `at`, `proposal_id`, `summary`, `section_keys[]`, `item_ids[]`. |

## Enumerations

- Source kind: `profile_export`, `cv`, `analytics_export`, `activity_export`, `agent_export`, `user_input`, `writing_sample`, `web`, `asset`.
- Sharing: `public`, `context_only`, `ask`. CV/agent facts default to ask; explicitly private material is context_only. A public-sharing choice must name the exact facts. Sources can remain private even if a separately reviewed derived fact is safe to publish.
- Evidence: `supplied`, `corroborated`, `needs_confirmation`.
- Goal priority: `primary`, `secondary`.
- Rule scope: `global`, `pillar`, `format`, `post`.
- Format: `text`, `image`, `multi_image`, `gif`, `document`.
- Override action: `skip`, `replace`.
- Idea status: `backlog`, `selected`, `used`, `archived`.
- Post status: `draft`, `ready`, `scheduled`, `published`, `archived`. Unapproved proposals are temporary and not post states.
- Finding confidence: `high`, `medium`, `low`; status: `active`, `superseded`.
- Experiment status: `proposed`, `active`, `completed`, `cancelled`.
- Approval scope: `save`, `editorial`, `schedule`.

## Post companion

`post.md` has markers `post`, `copy`, `assets`, `notes`, each exactly once. Metadata and notes use JSON; copy uses a text fence. Attachment order is array order.

**Metadata:** `schema_version` = 1, `post_id`, positive integer `content_revision`, `internal_title`, `language`, nullable `pillar_id`/`audience_id`, `idea_ids[]`, `fact_ids[]`, `source_refs[]`, `format`, `asset_requirement` (`none`, `optional`, `required`), `visibility` (`anyone`, `connections`), `locked_text[]` (exact strings).

**Copy:** exact public UTF-8 text, without framing fence newlines. Internal line endings/spaces are retained. Keep source notes, review instructions and assumptions outside it. Complete nonempty copy is required for a saved post.

**Assets:** each has `asset_id`, `path`, lowercase `sha256`, `media_type`, positive `byte_size`, nullable positive `width`, `height`, `page_count`, `duration_ms`, nullable `alt_text`, `document_title`, and string-array `quality_checks`. Media types are `image/png`, `image/jpeg`, `image/gif`, `application/pdf`. Nonapplicable fields are null. Record actual checks; do not claim automated fingerprinting verifies image quality.

**Notes:** string arrays `fact_checks`, `unresolved_questions`, `source_notes`, `visual_checks`, `revision_explanations`.

Readiness requires an editorial approval matching exact copy/language/visibility plus ordered actual attachment bytes/media types/alt text/document titles. It also requires no unresolved questions, all required assets, and cited facts approved for public use without needs_confirmation status. Source attribution and visual legibility remain agent/human review responsibilities.

## Lifecycle rules

Ordinary save operations create drafts or archive entries. Only editorial approval creates readiness; only verified results under scheduling approval create remote states. Revisions to publication material increase content_revision and demote readiness. Post paths and idea links must agree with the index. Existing scheduled/published content cannot be changed by a local save.

`knowledge.unknowns` describes current gaps, not a permanent audit log. When a workflow resolves a gap, propose its removal in the same reviewed save; the change history preserves the earlier state. Do not leave a missing-timezone or missing-export note after the relevant information has been supplied and approved.

Imported historical external posts are retained in activity datasets for analysis/deduplication; do not manufacture retrospective editorial approvals or remote receipts. Schedule changes may detach an old slot reference while preserving existing planned timestamps. A date passing does not prove publication. See the approval protocol for partial approval, stale bundles and recovery.

Reference-only original retention still permits approved derived artifacts: selected author-written excerpts with provenance, normalized activity and an imported-post text/format index. Register their paths through sources or a linked report. These travel with the workspace so subsequent skills need not reread the original CV/archive to recover voice or avoid repeated stories. Do not store an entire raw export under the name of a derived excerpt to bypass the user's retention choice.
