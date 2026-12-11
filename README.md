[English](README.md) · [Español](README.es.md) · [MIT License](LICENSE)

<img src="assets/wordmark.png" width="396" height="162" alt="LinkedIn Rails">

# LinkedIn Rails

LinkedIn Rails is an agent-assisted editorial system for LinkedIn. It connects your context, ideas, drafts, visuals and analytics in one workflow, with human approval at every step.

Built for Codex and Claude Code, it combines thirteen skills, a portable knowledge workspace and a local Python helper. You create posts from your own experience, in your own voice, and approve what gets saved, what is ready and what gets scheduled.

![LinkedIn Rails workflow](skills/li-rails-help/assets/rails-map.png)

Summary images: [English](skills/li-rails-help/assets/rails-map.png) · [Español](skills/li-rails-help/assets/rails-map-es.png). Help selects the user's requested or conversation language; both maps keep the same command names.

## How the system fits together

| Layer | Role |
| --- | --- |
| **Agent skills** | Provide the entry points for onboarding, planning, drafting, assets, review, research, updates, analysis and scheduling. They guide the host agent through each task. |
| **Knowledge workspace** | Carries profile context, sources, writing preferences, decisions and approval history between sessions. A versioned Markdown contract links the full drafts, assets and reports. |
| **Local Python helper** | Validates state and content versions, applies approved file updates, records results and supports recovery from interrupted local writes. |

The editorial workflow moves ideas through drafting, assets, review and scheduling. Research adds evidence and topics; analytics informs proposed improvements and experiments. Approved findings feed the next round of planning. Shared memory and separate save, editorial and scheduling approvals connect these steps across sessions.

You invoke the skills inside Codex or Claude Code. The host agent supplies the writing, research, rendering and browser capabilities; the workspace and helper maintain continuity and consistent local records. Actions run when requested and remain subject to the approval workflow.

## Skills: workflow entry points

| Skill | What it does |
| --- | --- |
| [`li-rails-start`](skills/li-rails-start/SKILL.md) | Builds your profile workspace from a LinkedIn export/CV, analytics, optional context, and another agent's context export. |
| [`li-rails-help`](skills/li-rails-help/SKILL.md) | Explains the editorial system and its skills, and shows the fixed workflow map for your language. |
| [`li-rails-set-schedule`](skills/li-rails-set-schedule/SKILL.md) | Sets weekly cadence, content mix, times, timezone and dated exceptions. |
| [`li-rails-ideas`](skills/li-rails-ideas/SKILL.md) | Builds an evidence-backed topic backlog, including an evergreen reserve. |
| [`li-rails-draft`](skills/li-rails-draft/SKILL.md) | Writes or revises a complete post with supported details and scoped voice preferences. |
| [`li-rails-draft-schedule`](skills/li-rails-draft-schedule/SKILL.md) | Drafts a requested number of weeks across your saved schedule. |
| [`li-rails-asset`](skills/li-rails-asset/SKILL.md) | Produces actual images, looping GIFs or PDF carousels and checks the exports. |
| [`li-rails-review`](skills/li-rails-review/SKILL.md) | Checks copy/assets and collects approval for exact selected versions. |
| [`li-rails-research`](skills/li-rails-research/SKILL.md) | Researches current sources, publishing practices and relevant topics. |
| [`li-rails-update`](skills/li-rails-update/SKILL.md) | Adds or corrects facts, context, sharing decisions and reusable preferences. |
| [`li-rails-analyze`](skills/li-rails-analyze/SKILL.md) | Analyzes exports and proposes improvements, topic ideas and measurable experiments. |
| [`li-rails-post-schedule`](skills/li-rails-post-schedule/SKILL.md) | Uses a live browser to schedule exact approved posts on your personal profile and verify results. |
| [`li-rails-status`](skills/li-rails-status/SKILL.md) | Reads your calendar, gaps, pending reviews, content mix and next actions. |

## Install

Clone the repository, then copy **all thirteen folders together**. Shared templates and the helper live under `li-rails-start` and are used by the other skills.

```sh
git clone https://github.com/gonzalocibeira/linkedin-rails.git
cd linkedin-rails
```

For Codex:

```sh
mkdir -p "$HOME/.agents/skills"
cp -R skills/li-rails-* "$HOME/.agents/skills/"
```

For Claude Code:

```sh
mkdir -p "$HOME/.claude/skills"
cp -R skills/li-rails-* "$HOME/.claude/skills/"
```

For project-local use, copy into that project's `.agents/skills/` or `.claude/skills/`. Start a new agent session after installation. These replace the former `linkedin-post` and `linkedin-visual` skills; remove those old installed folders if you previously copied them. There are no compatibility aliases.

The local helper requires Python 3.9+ and a system IANA timezone database; it has no third-party Python dependencies. The agent needs file-reading tools for your input formats, web search for current research, rendering tools for visuals, and browser automation with user login handoff for scheduling. Which tools supply those capabilities depends on the host. The helper itself does not browse, generate images or parse arbitrary native exports.

## Start and create

Codex examples:

```text
Use $li-rails-start to set up my profile from this CV.
Use $li-rails-set-schedule for three posts weekly: two serious and a lighter Friday.
Use $li-rails-ideas to suggest five angles grounded in my recent work.
Use $li-rails-draft-schedule to draft the next two weeks.
Use $li-rails-asset to make a carousel for post-….
Use $li-rails-review to review these drafts and assets.
Use $li-rails-post-schedule to schedule the ready posts for next week.
Use $li-rails-analyze to compare these two activity exports.
Use $li-rails-status to show what is missing for the next two weeks.
```

In Claude Code, use `/li-rails-start`, `/li-rails-draft-schedule`, and the corresponding slash names followed by your request. Arguments are natural language.

Start asks for a complete LinkedIn profile export or CV, analytics, optional free-text context and an agent export. It provides a fixed prompt to paste into another agent and waits for the response or an explicit skip. Analytics and agent context can be skipped; the profile/CV is required. Initial suggestions and inferred preferences are shown for your review.

## Your knowledge workspace

The default location is `linkedin-rails/<username>/li-rails-<username>.md` inside your working directory. Each profile has its own folder. The [versioned contract](skills/li-rails-start/references/workspace-contract.md) defines fixed Markdown sections containing structured JSON. The [blank master](skills/li-rails-start/references/master-template.md) and [post template](skills/li-rails-start/references/post-template.md) show every field.

The master file holds profile knowledge, sources, strategy, voice, visual preferences, sharing boundaries, cadence, backlog, post index, concise research/analytics findings, experiments and approvals. Companion files contain complete drafts, actual assets and detailed reports. Copy the whole workspace when moving between agents. Raw originals are referenced unless you explicitly choose to retain copies.

Personal workspaces in this repository are ignored by Git. Keep private inputs out of contributions; tests and examples use fictional material.

## Approval and scheduling

Every persistent workspace change is reviewed. Temporary draft/asset previews can be prepared before approval. Partial batch approval saves only selected items and selected dependencies; stale versions require a fresh review.

1. **Save** retains working drafts, facts, reports, ideas or assets.
2. **Editorial approval** marks exact final copy and attachments `ready`.
3. **Scheduling approval** authorizes an exact account/content/assets/date/timezone batch in LinkedIn.

Revisions to publication material invalidate its final approval. Browser submission happens only after scheduling approval, and each `scheduled` result needs observed confirmation. Passing a date never automatically marks a post published. If submission is uncertain, the agent stops and checks the queue before retrying. Confirmed partial successes and receipts are retained.

The helper validates data, dependencies, fingerprints and file versions; the skills obtain real user consent. It cannot independently authenticate approval. Read the [approval protocol](skills/li-rails-start/references/approval-protocol.md) and [helper interface](skills/li-rails-start/references/helper-interface.md) for operational details.

Browser scheduling currently targets personal profiles. Live LinkedIn support and device timezone are checked at execution rather than encoded as permanent UI selectors/limits. Without capable browser tools, review can prepare an approved manual publication packet.

## What the Python code does

The skills use the Python helper to keep local files and workflow state consistent. The agent interprets your inputs, writes posts, researches topics, creates visuals and operates the browser. Python handles the repeatable checks and file operations behind those tasks. During normal use, the agent runs the helper for you.

### From a proposal to an approved update

1. **Prepare a proposal.** `proposal create` stages candidate changes and artifacts in OS temporary storage, outside your saved workspace, and records the current file hashes. Save proposals include a complete proposed master file, a change review and draft/asset previews. Your saved files remain unchanged.
2. **Record your selection.** After you approve specific items and a scope (`save`, `editorial` or `schedule`), the agent records your actual response. The helper checks that the approval matches the reviewed bundle, that dependencies were selected and that the files have not changed since review. Changed files require a fresh proposal and approval.
3. **Apply selected changes.** `proposal apply` rebuilds the result from the selected operations, validates the resulting contract and references, then writes under a workspace lock. It records the approval, increments the workspace revision and appends change history. Editorial approval fingerprints the exact publication material; saving changed text or attachments invalidates that readiness.
4. **Record browser outcomes.** Scheduling approval binds the account, content, attachments and publication times. The agent performs and verifies the browser action. `record-result` checks the observed result against that approval and records its evidence and status. Creating or approving a manifest does not itself schedule a post.

The agent must obtain real user consent and verify external results. The helper checks the supplied approval and evidence records; it cannot independently authenticate the person approving them or inspect LinkedIn.

### Transactions and recovery

Before replacing files, the helper stores their prior bytes, candidate bytes and a transaction journal under `.rails/transactions/`. Each file is replaced atomically, while the journal tracks progress across the whole batch. An interruption can leave an incomplete batch that must be recovered before further writes.

`recover` rolls back incomplete local transactions when every affected file still matches its expected old or new hash. It stops if it finds later edits or a damaged backup, so recovery does not overwrite unrelated work. It operates on local files; already confirmed LinkedIn actions remain in place.

Verified scheduling receipts are retained before the canonical status update. If scheduling succeeds but a local write fails, recover the local transaction as needed and replay the retained receipt to repair the records. Inspect the receipt and queue before any browser retry to avoid scheduling the same post twice.

### Code layout

The installed runtime lives under `li-rails-start/scripts/`:

| File | Responsibility |
| --- | --- |
| [rails.py](skills/li-rails-start/scripts/rails.py) | CLI entry point: routes commands and returns structured results or errors. |
| [schema.py](skills/li-rails-start/scripts/railslib/schema.py) | Defines contract fields, defaults, types, IDs, references and date/time rules. |
| [documents.py](skills/li-rails-start/scripts/railslib/documents.py) | Reads and updates marked Markdown blocks, preserves surrounding notes, validates artifacts and computes publication fingerprints. |
| [proposals.py](skills/li-rails-start/scripts/railslib/proposals.py) | Stages review bundles, applies selected approvals, binds scheduling manifests and records verified outcomes. |
| [workspace.py](skills/li-rails-start/scripts/railslib/workspace.py) | Finds and loads profiles; manages locks, file replacement, transaction journals, backups and recovery. |
| [calendar.py](skills/li-rails-start/scripts/railslib/calendar.py) | Expands weekly slots and dated exceptions, resolves timezones and existing coverage, and rejects ambiguous or nonexistent local times. |
| [metrics.py](skills/li-rails-start/scripts/railslib/metrics.py) | Summarizes already-normalized metrics, deduplicates observations and reports comparable cohorts, missing values and limitations. |
| [status.py](skills/li-rails-start/scripts/railslib/status.py) | Builds the read-only dashboard of upcoming posts, gaps, pending proposals and next actions. |

From a clone of this repository, you can inspect an existing workspace directly. Replace `example` with your username:

```sh
python3 skills/li-rails-start/scripts/rails.py validate --workspace linkedin-rails/example
python3 skills/li-rails-start/scripts/rails.py status --workspace linkedin-rails/example --weeks 2
```

The [helper interface](skills/li-rails-start/references/helper-interface.md) documents every command, proposal operation, approval record and browser-result format. Developer scripts and tests are described below.

## Development and validation

```sh
python3 -m unittest discover -s tests -v
python3 tools/check_suite.py
```

The [runtime tests](tests/test_rails.py) exercise synthetic approvals, file transactions, calendars, metrics and simulated browser receipts. They do not sign in, upload or schedule live content. [Behavioral scenarios](tests/scenarios.md) cover the conversational decisions a local unit test cannot prove.

The [suite checker](tools/check_suite.py) validates skill metadata, local links, templates and artwork, then tests the installed CLI from clean Codex and Claude directory layouts.

The English and Spanish SVGs and PNGs are rebuilt with `python3 tools/build_artwork.py`; PNG export uses `rsvg-convert` from librsvg. This is an authoring dependency only. End users display the fixed help image for their language without rendering it again.

Brand assets include the [logo](assets/logo.svg), [transparent symbol](assets/mark.svg), [monochrome symbol](assets/mark-mono.svg), and wordmarks for [light](assets/wordmark.svg), [dark](assets/wordmark-dark.svg), and [transparent](assets/wordmark-transparent.svg) backgrounds, with matching PNG exports. The approved quotation-and-rails symbol is used in all skill icons and both summary maps. Wordmark lettering is outlined in [the vector source](assets/brand-lettering.svg), so the logo has no live-font dependency.

Future candidates are `sync` for external-state reconciliation, `campaign` for connected series and `repurpose` for longer source material. They are not part of the thirteen-skill release.

## Contribute and license

For a behavior change, include a fictional/sanitized example request, expected behavior and relevant validation. Report limitations honestly, especially when a host lacks a needed capability.

Released under the [MIT License](LICENSE).
