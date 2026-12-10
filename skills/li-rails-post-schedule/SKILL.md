---
name: li-rails-post-schedule
description: Schedule selected ready LinkedIn Rails posts through a live browser on the confirmed personal profile, after explicit approval of exact copy, assets, visibility, dates and timezone. Verify and record each result.
---

# Schedule approved posts on LinkedIn

Read the shared [contract](../li-rails-start/references/workspace-contract.md), [approval protocol](../li-rails-start/references/approval-protocol.md), [helper interface](../li-rails-start/references/helper-interface.md), and [browser runbook](references/browser-runbook.md).

Resolve requested ready posts or date range. If no selection is clear, show candidates. Validate current editorial fingerprints, attachments and explicit planned dates. Missing profile URL or changed identity needs a reviewed profile update first.

Use the host's available browser tools. Open LinkedIn and hand login/2FA to the user using the host's takeover mechanism when required. Never request passwords or codes in an export or store credentials. Reuse an authenticated session after verifying the personal profile URL; do not force sign-out.

Before uploads, inspect the selected posts' existing queue/publication evidence to detect duplicates. Check live scheduling support and current [LinkedIn scheduling guidance](https://www.linkedin.com/help/linkedin/answer/a1347212); do not hardcode selectors, time windows or unsupported-format assumptions. Convert approved instants to the device/composer zone when necessary and verify the intended instant.

Generate the exact `schedule-manifest`, show its account/copy/assets/order/visibility/dates/timezone and wait for explicit scheduling approval. Editorial approval does not cover this action. Apply the scheduling proposal to record consent; it does not itself change posts to scheduled.

Follow the runbook to upload and submit only approved items. If the content, date, account, visibility or supported attachments differ, stop for a revised manifest and approval. Never click an immediate-publication alternative or silently omit an attachment.

Verify each queue result and call `record-result` immediately. An ambiguous submission is a stop condition: inspect the queue before any retry. Preserve verified partial success and receipts. If browser tools are unavailable, offer an approved manual publication packet through review; do not claim agentic scheduling succeeded.
