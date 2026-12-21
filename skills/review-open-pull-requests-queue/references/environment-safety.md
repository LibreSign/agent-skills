<!-- SPDX-FileCopyrightText: 2026 LibreCode coop and contributors
     SPDX-License-Identifier: AGPL-3.0-or-later -->

# Environment safety

A queue touches many branches in an environment the user is also using. Keep every stage from disturbing it.

## Checkouts and Git

- Never switch branches, stash or edit files in the user's checkout. Read PR code through the API, a temporary ref, a separate clone or a worktree in a scratch directory, and remove it at the end.
- Do not run `git worktree prune` or delete branches and refs you did not create: other sessions may own them.
- Use a separate clone for repositories other than the one checked out.

## Runtime

- Use only the containers or services of the target project's development environment. Confirm the container name before copying files into it; another project's container can share a similar name.
- Do not start, stop or reconfigure shared services, and do not install or initialize the application inside a mounted volume: installers rewrite configuration files of the real environment. Prefer unit tests, mocks or an in-memory database outside the environment.
- Stop only the processes the stage started, by their own identifier.

## Deletion and blocked commands

- Before deleting anything you did not create, look at what it contains and ask the user if it holds anything unexpected.
- When a command is blocked by a permission or safety check, do not run it another way: leave the item in place and report it.

## Report side effects

Every stage reports what it changed outside its scratch area, including accidental changes, with the exact path and how to restore it. Do not revert a file you cannot prove you changed; report it instead.
