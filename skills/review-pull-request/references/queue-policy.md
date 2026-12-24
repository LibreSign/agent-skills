<!-- SPDX-FileCopyrightText: 2026 LibreCode coop and contributors
     SPDX-License-Identifier: AGPL-3.0-or-later -->

# Queue policy

## Default policy

Use these defaults when the user's request does not say otherwise, and state them in the policy block:

| Situation | Action |
| --- | --- |
| Draft pull request | Skip |
| Pull request authored by the interacting user | Skip |
| Already reviewed by a human, with no update since | Skip; list it with who acts next |
| New feature from an external contributor, not planned or accepted by the team | Do not review; list it in the final report for the team to evaluate its usefulness |
| Bug fix whose bug could not be reproduced, or that does not fix it | Do not approve; follow the bug fix rules below |
| Confirmed problem, internal contributor | Fix on the branch with new commits, comment on the PR |
| Confirmed problem, external contributor | Request changes with line-anchored comments |
| No confirmed problem, required checks green on the reviewed head | Approve and thank the contributor |
| No confirmed problem, checks pending or slow | List as awaiting CI for approval |

## Skip already reviewed pull requests

Skip a pull request when a person other than its author has already reviewed the current head and the author has neither pushed nor replied since. Reviewing it again repeats work and adds noise for the contributor.

- Read every submitted review, not only the review decision: an approval, a change request or a review that only comments counts when it assesses the change. A lone question or a passing remark does not.
- Compare the reviewed commit with the current head SHA, and look for author replies in both the conversation and the review threads after that review.
- A review written as a conversation comment counts too. The reviews list does not show it, so read the conversation and compare its date with the last push. This is common when a reviewer pushed fixes and explained them in a comment, or asked for a change that is still pending.
- Bot reviews do not count as human reviews.
- A new commit puts the pull request back in the queue. Start from the earlier findings and check what changed since the reviewed commit. A merge of the base branch alone is not an update unless it resolved conflicts in the files the pull request changes.
- An author reply without a new commit puts it back only when the reply disputes a finding or asks something that needs a code review; otherwise list it as awaiting the author.
- List every skipped pull request with the reviewer, the review state and who acts next: the author after a change request, the maintainers after an approval.

The human may ask for a second review of a skipped pull request by naming it.

## Set aside unplanned features from external contributors

Do not run any stage on a pull request that adds a feature the project team did not plan, when its author is external. Whether the project wants the feature comes before whether the code is good.

- A feature is planned when an internal member opened its issue, accepted it in writing, or placed it in a roadmap, milestone or epic. Record the link that proves it.
- An issue opened by the contributor is not enough without that acceptance. Neither is a bot comment, a triage label or a code review that did not discuss whether the feature is wanted.
- This applies to every external contributor, including one with merged pull requests.
- Judge by the diff, not the title: a fix that also adds an option, screen, endpoint or policy contains a feature. When it is unclear whether the change is a feature or whether it was accepted, ask the human while showing the queue.
- Publish nothing on the pull request. List it in the final report with its link, what it proposes and why no acceptance was found.

## Actions never covered by the policy

These are never covered by the policy and need a separate express request:

- merging, closing or reopening a pull request, including closing a colleague's PR as a duplicate;
- force-pushing, rebasing a contributor's branch or rewriting published commits;
- signing off, amending or re-authoring another person's commits;
- approving workflow runs for first-time contributors;
- version bumps and release steps;
- product or design decisions, such as which conflicting rule wins or whether an option should exist;
- publishing anything about a vulnerability, including one that already exists on the base branch.

## Identify internal contributors

Use organization membership as the source of truth: query membership of the organizations the user names, or the repository owner's organizations by default. Do not rely on `author_association`: a `CONTRIBUTOR` label can belong to a member, and a `MEMBER` label does not tell which organization granted it. Report the identification method and any member whose status could not be read. Treat bots by their actual purpose: a dependency bot is reviewed as a light-tier PR; a bot commit inside a human PR counts toward the human PR's DCO and history checks.

## Classify and tier

| Tier | Typical PRs | Stages |
| --- | --- | --- |
| Light | lockfile-only dependency updates, clean backports of an already reviewed change | C only: compare with the original change, check CI and the changed files |
| Standard | ordinary bug fixes, features mapped to an issue, refactors | B, then C |
| Sensitive | authorization, credentials or cryptography, data deletion, privacy, public API contracts, migrations | A and B in separate contexts, then C |

Raise the tier when the diff touches sensitive paths, even if the title looks routine. Lower it only when the diff itself proves the change is trivial.

## Proving a bug fix

A bug fix needs two separate proofs, both obtained by execution: the bug exists, and this change fixes it.

1. **Reproduce the bug on the base revision.** Follow the reported steps or write a focused test that reaches the reported path through the project's real contract. The failure must be the reported one, not a setup error or a missing class or method the PR adds.
2. **Repeat the same reproduction on the head.** Nothing but the PR's change may differ. It must now produce the expected behavior.
3. **Check that the test detects the bug.** Run the PR's new or changed tests on the base code: at least one must fail for the reported reason. When they pass on the base, or mock away the faulty path, they prove nothing; ask for a regression test that does.
4. **Check the cause and the surroundings.** Confirm the change addresses the cause and not only the reported example: try a nearby input, a valid control that must keep working, and other callers of the changed code.

Record the commands, the revisions and both results. A green CI run, the PR description and reading the code do not replace these proofs.

Never approve a bug fix whose bug was not reproduced:

- When the reproduction ran and the bug did not appear, ask the author for the missing steps, version or configuration.
- When the environment cannot run it, trace the failing path, say that it was not executed and list the PR for the human with what is needed to prove it.
- When the bug is real but the change does not fix it, or fixes only part of it, treat that as a confirmed problem.

When the bug is a security defect of the base branch, keep the reproduction private.

## Checks and stale results

- Approve against the exact head SHA that was reviewed, and recheck the head immediately before submitting.
- A green check is stale when the base branch changed the relevant rules or dependencies after the run, for example new lint rules or a platform update. Re-run the relevant check against the current base, or ask the author to update the branch.
- Separate failures caused by the PR from failures inherited from the base or from the network. Cite the first causal log line.
- A later push can dismiss earlier approvals. Re-approve only after reviewing the new commits.
- Workflows waiting for maintainer approval have not run; say so instead of treating the PR as green. The combined status of the head commit can read as success when only lightweight checks such as DCO ran, so list the workflow runs for the head SHA and look for `action_required` before calling CI green.

## Conflicts and merge order

- On an internal branch, merge the base into the branch only when the conflict resolution is mechanical. If it requires choosing between behaviors, stop and report.
- Report merge order when PRs depend on each other: stacked branches, a backend PR that registers what a frontend PR uses, or a style PR that enables rules the other PR would violate. Prefer the order that puts the follow-up work on the branch the team controls.

## Public text

Every text must be clear and objective: reviews, inline comments, approvals, replies, progress updates and the final report.

- Start with the problem or the decision, not with context or a summary of the PR.
- Use short sentences and common words. Explain a technical term the reader may not know.
- Cover one problem per comment and say exactly what is expected from the author.
- Leave out how the review was run, repeated points, generic praise and remarks that need no action.
- Before publishing, read the text as someone who did not follow the review, and cut whatever does not help them act.

Keep each comment to the consequence, the evidence and the requested outcome. Credit what is correct when requesting changes on a sound fix. Do not repeat a point a bot or reviewer already raised and that is still open; refer to it instead. Ask the author to fetch before rewriting history when you pushed commits to their branch.
