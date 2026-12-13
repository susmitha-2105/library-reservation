# Contributing

All four members follow the same workflow so every change is reviewed and traceable to a JIRA story.

## Branches

| Branch | Purpose |
| --- | --- |
| `main` | Always working; Jenkins deploys from it. Nobody pushes directly. |
| `develop` | Integration branch; finished features are merged here first. |
| `feature/<JIRA-key>-<name>` | One branch per JIRA story, for example `feature/LIB-6-reserve-book` |
| `bugfix/<JIRA-key>-<name>` | Fixes found during testing |

## Workflow

1. Pick a JIRA story and move its card to **In Progress**.
2. Create a GitHub Issue for it and mention the JIRA key.
3. Create your branch from `develop`.
4. Commit small changes. Start every commit message with the JIRA key, for example `LIB-6: add reservation limit check`.
5. Push the branch and open a pull request into `develop`. Write `Closes #<issue number>` in the description.
6. Move the JIRA card to **In Review**.
7. A teammate (not the author) reviews the code and approves or requests changes.
8. Merge only when the review is approved and the Jenkins build is green.
9. Move the JIRA card to **Done**.

When `develop` is stable, open a pull request from `develop` into `main` and tag a release such as `v1.0`.

## Rules

- No direct pushes to `main`.
- Every pull request needs at least 1 approval.
- Every pull request must include tests for new behaviour.
- AI-generated code must be run, read and tested before it is committed. Note what you changed in the pull request.
- Never commit passwords, tokens or database files.
