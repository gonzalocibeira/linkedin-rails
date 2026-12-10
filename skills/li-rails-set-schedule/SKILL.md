---
name: li-rails-set-schedule
description: Define or revise a LinkedIn Rails posting cadence, weekdays, local times, timezone, and content mix, including one-off skips and replacements. Does not schedule posts on LinkedIn.
---

# Set the editorial schedule

Read the shared [contract](../li-rails-start/references/workspace-contract.md), [approval protocol](../li-rails-start/references/approval-protocol.md), and [helper interface](../li-rails-start/references/helper-interface.md). Locate/select the approved profile; request `li-rails-start` if absent.

Translate the user's natural-language cadence into weekly slots: weekday 1–7, local HH:MM, category, preferred pillars, preferred format and a brief. Categories are user-defined, such as serious, practical, or Friday light. Ask about missing preferences or propose clearly labeled values for review. Confirm an IANA timezone; do not silently inherit the device timezone or claim a universal best posting time.

For exceptions, use dated skip/replace overrides. Show the recurrence, content mix and a two-week calendar with actual local dates and timezone, computed with `calendar`. If this is an unsaved candidate, run expansion against temporary data through the Python library; never save the schedule just to preview it.

Compare with the current recurrence. Keep existing post dates unchanged. If a removed slot is referenced by an existing post, propose clearing that historical `slot_id` while preserving its exact local datetime/timezone. Remove that slot's obsolete overrides in the same review item. Moving any existing draft or remotely scheduled post is a separate reviewed action; this skill does not change LinkedIn.

Stage the schedule and any necessary index-reference adjustments with a before/after summary. In the same review item, propose removing knowledge gaps that this approved schedule/timezone would resolve. Wait for save approval, apply selected changes, then report the new cadence and suggest `li-rails-draft-schedule`.
