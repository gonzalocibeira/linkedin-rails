# Browser scheduling runbook

## Preconditions

Use only a personal profile matching `profile.linkedin_url`. Respect the host browser tool's login handoff and completion rules. Sign-in is performed by the user. Keep credentials out of the workspace. Inspect current UI rather than relying on coordinates or fixed selectors from this document.

Run workspace validation, inspect the existing queue and verify selected posts are ready with unchanged attachment hashes. Check both this run's durable receipts and the visible queue before retrying an interrupted run. A missing permalink does not mean scheduling failed.

Verify scheduling capabilities with the live composer and [official help](https://www.linkedin.com/help/linkedin/answer/a1347212). The scheduling window, supported formats and controls can change. A valid local calendar occurrence is not proof that LinkedIn accepts it. In particular, test the actual attachment type rather than assuming every generated GIF/PDF can be scheduled.

Generate and display the exact manifest, including local timezone and UTC instant. If the device/composer zone differs, show the equivalent entry required by that UI. Wait for user scheduling approval and apply that proposal before uploading any draft material.

## Per approved post

1. Revalidate current text/assets/account/date against the manifest and stop if its date has elapsed. Approval does not authorize a changed date.
2. Open the composer on the verified personal profile. Confirm visibility. Enter exact copy and upload the ordered approved files.
3. Set approved alt text/document title where supported. If an approved setting cannot be reproduced, stop; explain the limitation and obtain a revised manifest rather than silently dropping it.
4. Choose scheduling, enter the equivalent approved instant, and verify the composer preview still shows the right account, copy, media and scheduled date/time.
5. Submit the scheduling action. An immediate `Post` option is not an alternative authorization.
6. Verify the confirmation and the matching queue entry/details. Record observed UI evidence, verified publication time, account, material hash and confirmation time with `record-result`.

An approval scope covers recording verified outcomes and related transaction receipts without asking again for each bookkeeping update. Never set `scheduled` because a click was attempted.

## Failure and resumption

- Unsupported attachment/window/account or a requested edit: stop that item and obtain a revised reviewed manifest. Do not replace media or dates automatically.
- Ambiguous submit/network timeout: stop submissions and inspect the queue. Retry only once the previous attempt is known not to have scheduled; if uncertain, request user help and preserve the ambiguity.
- Confirmed partial batch: keep successes and report remaining items. Do not delete successes to simulate an all-or-nothing browser transaction.
- Remote success/local update failure: the receipt is retained before the local transaction. Reconcile it, recover an interrupted local transaction if necessary, then replay `record-result` for the same verified result. Never resubmit that post merely to repair local state.
- Temporary previews may expire. Approved schedule manifests are also saved under `reports/scheduling/<proposal-id>-manifest.json`; use that path for later verification/results. Durable receipts are under `.rails/receipts/`.
- Published state needs observed publication evidence or user-confirmed export evidence, not merely elapsed time. A published receipt can be recorded under the original scheduling approval; preserve the original scheduled instant and provide the actual publication timestamp.

If the browser cannot inspect identity or results reliably, stop and explain the limitation. Offer a manual publication packet through `li-rails-review` when appropriate. Rescheduling/deleting an already remote post is not implemented by this runbook; obtain a separate explicit user instruction and revised review before any such action.
