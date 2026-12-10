---
name: li-rails-ideas
description: Propose evidence-backed LinkedIn post angles and maintain the approved Rails topic backlog, using profile knowledge, recent work, research, analytics and previous posts. Use before drafting full posts.
---

# Build the idea backlog

Read the shared [contract](../li-rails-start/references/workspace-contract.md), [approval protocol](../li-rails-start/references/approval-protocol.md), and [helper interface](../li-rails-start/references/helper-interface.md). Resolve the user's approved profile.

Accept an optional topic, audience, pillar, timeframe and count; default to five distinct ideas. Review relevant facts, stories, approved findings, analytics insights and previous drafts/publication history, including imported activity. When the user requests discovery from recent available conversations or project notes, default to the past week. Do not imply access to unavailable history.

For each idea show a title, concrete angle, intended reader, relevance to a goal/pillar, supporting fact/source IDs, suggested format, timeliness or evergreen value, and missing evidence/repetition risks. Distinguish ideas grounded in the user's experiences from sourced commentary. Do not attribute an opinion to the author without support.

Return fewer ideas when the context does not support the requested number. Flag old news and expiring angles. Prefer distinct supported choices over synonym variants of the same story. Backlog order is an editorial recommendation, not a predicted engagement score.

Stage selected ideas with `backlog` status, but save none until approved. Link saved drafts through `post_ids` and `idea_ids`, using `selected`; only confirmed publication or explicit user evidence justifies `used`. Allow archiving with a reviewed update. Suggest `li-rails-draft` or `li-rails-draft-schedule` for approved ideas.
