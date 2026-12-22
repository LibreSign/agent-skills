<!-- SPDX-FileCopyrightText: 2026 LibreCode coop and contributors
     SPDX-License-Identifier: AGPL-3.0-or-later -->

# Decision policy

## Default policy

Use these defaults when the user's request does not say otherwise, and state them in the policy block:

| Situation | Action |
| --- | --- |
| Draft pull request | Skip |
| Pull request authored by the interacting user | Skip |
| New feature from a new contributor, not mapped to an issue, roadmap or prior maintainer agreement | Do not review; list it for the team to evaluate its usefulness |
| Confirmed problem, internal contributor | Fix on the branch with new commits, comment on the PR |
| Confirmed problem, external contributor | Request changes with line-anchored comments |
| No confirmed problem, required checks green on the reviewed head | Approve and thank the contributor |
| No confirmed problem, checks pending or slow | List as awaiting CI for approval |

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
| Light | lockfile-only dependency updates, clean backports of an already reviewed change | one verification pass: compare with the original change, check CI and the changed files |
| Standard | ordinary bug fixes, features mapped to an issue, refactors | one independent review, then verification and action |
| Sensitive | authorization, credentials or cryptography, data deletion, privacy, public API contracts, migrations | two independent reviews in separate contexts, then verification and action |

Raise the tier when the diff touches sensitive paths, even if the title looks routine. Lower it only when the diff itself proves the change is trivial.

## Proving a bug fix

Run the PR's new or changed tests against the base revision and against the head. The base run should fail for the reported reason; the head run should pass. If the tests cannot run, trace the failing path and say that execution was not possible. A green CI run alone does not prove the bug existed.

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

Keep each comment to the consequence, the evidence and the requested outcome. Credit what is correct when requesting changes on a sound fix. Do not repeat a point a bot or reviewer already raised and that is still open; refer to it instead. Ask the author to fetch before rewriting history when you pushed commits to their branch.
