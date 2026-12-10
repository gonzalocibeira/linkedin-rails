---
name: li-rails-draft-schedule
description: Generate complete LinkedIn drafts for a requested number of weeks using the approved Rails posting cadence, content categories and topic backlog. Produces reviewable drafts without rendering assets or scheduling LinkedIn posts.
---

# Draft the calendar

Read the shared [contract](../li-rails-start/references/workspace-contract.md), [approval protocol](../li-rails-start/references/approval-protocol.md), [helper interface](../li-rails-start/references/helper-interface.md), and [writing guidance](../li-rails-draft/references/writing.md).

Require a positive number of weeks and a configured schedule. Ask for the week count if omitted; route an unconfigured profile to `li-rails-set-schedule`. Accept an explicit start date, otherwise use the next Monday in the saved timezone.

Run `calendar`: include occurrences from start inclusive to start + 7 × weeks exclusive, applying skips/replacements. Reuse existing nonarchived posts occupying an occurrence. Do not overwrite them unless the user requested replacement, which requires showing the old/new versions.

For each uncovered slot, select a supported angle suited to its category, pillar preferences and format. Use backlog ideas and knowledge while varying stories, hooks and conclusions across the batch. Apply the single-draft evidence and voice rules. Produce complete copy, review notes, source IDs and an asset brief for every drafted slot.

If material runs out, report blocked slots and what is needed; do not produce fictional personal anecdotes, empty placeholders or a brief presented as a completed draft. Show a calendar distinguishing reused, newly drafted and blocked occurrences, plus links to all complete temporary drafts.

Use one review item per post, with explicit dependencies for new shared facts/ideas. Large requests may use weekly proposal bundles; track requested versus completed coverage and do not silently truncate the request. Wait for approval, then save only selected drafts and their idea links. Asset rendering and browser scheduling remain separate requests.
