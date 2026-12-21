<!-- SPDX-FileCopyrightText: 2026 LibreCode coop and contributors
     SPDX-License-Identifier: AGPL-3.0-or-later -->

# Batch report

## Progress updates

After each PR, send a short update: outcome, link, what is pending and the next PR. Do not wait for the end of the queue when the user asked for early results.

## Final report

Refresh the live state of every PR before writing. Deliver Markdown the user can forward, in the user's language, with these sections in this order:

1. **Approved**, with links and state (open or merged).
2. **Ready but missing an approval**, with what is left.
3. **Changes requested or fixed on the branch**, with the main reason per PR and whether the author pushed after the review.
4. **Reviewed without findings**.
5. **Awaiting CI to pass for approval**, with links.
6. **New features to evaluate for usefulness to the project**, with links.
7. **Left the queue**: merged or closed during the run, with the reason.
8. **Decisions for the team**, each with a recommendation.
9. **Follow-ups**: issues worth opening, workflows waiting for approval, merge order.

Keep the shareable report free of vulnerability details. Say only that security points were sent privately.

## Private part

List separately, for the interacting user only: pre-existing security or privacy problems with the evidence level, public mentions that already exist (such as bot comments), side effects on the user's environment, and where the checkpoint is stored. Remind the user that scratch directories may be cleared.
