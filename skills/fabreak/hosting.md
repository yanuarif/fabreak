# Hosting

Only the PR/MR → CI → merge box depends on the git host.

## Detect

`git remote get-url origin`, matched in this order:

| Match | Host | Tooling |
|---|---|---|
| `github.com` | GitHub | `gh` |
| `gitlab.com`, or a host for which `glab auth status --hostname <host>` succeeds | GitLab | `glab` |
| `bitbucket.org` | Bitbucket Cloud | REST API 2.0 via `curl`, with `BITBUCKET_USER` and `BITBUCKET_APP_PASSWORD` from the environment |
| anything else | unknown | stop with one question: which host |
| no remote | none yet | state check 2 runs the suite locally; the first PR or MR stops with one question: which host |

A repository with a remote but no CI reports no checks and no runs (`gh pr checks <number> -R <repo>` exits 1 with "no checks reported", `gh run list -R <repo> --commit <sha>` prints nothing); the engineer's verify lines (summary and exit code) stand in for CI green, and the PR or MR body carries them.

**CI that never started.** A repository with CI whose checks on the head commit all failed before any job ran counts as without CI for loop.md, Merge. On GitHub: `gh pr checks <number> -R <repo>` lists them as failed in 0 s, and `gh run view <run id> -R <repo>` (ids from `gh run list -R <repo> --branch <branch> --commit <sha>`) shows an ANNOTATIONS block saying the job was not started, for failed payments or a spending limit; a run whose conclusion is `startup_failure` counts too. No run at all for the head commit, while a workflow exists for pull requests, is waited on for 10 minutes, then counts too. On GitLab: no job of the pipeline ran, and its `failure_reason` says why (such as `ci_quota_exceeded`); a pipeline that failed in a job is red CI, not this. The PR or MR body quotes that annotation beside the engineer's verify lines.

A missing or logged-out CLI (`gh auth status`, `glab auth status`) is an owner step (board.md, Owner steps).

Default branch: `git symbolic-ref --short refs/remotes/origin/HEAD` with the `origin/` prefix removed; when that prints nothing (origin/HEAD unset, common after `gh repo create`), `gh repo view --json defaultBranchRef -q .defaultBranchRef.name` on GitHub, `glab repo view -F json` on GitLab, falling back to `main`.

## Commands

Verify `<repo>` against origin, `<base>` against the assignment and `<branch>` against the worker's branch. Find requests across all states, e.g. `gh pr list -R <repo> --base <base> --head <branch> --state all`. Check the source repository too. Resolve any ambiguity before acting. Use explicit targets for every check, edit, review and merge, including GraphQL queries. Never rely on the current checkout. For a record PR verify its own branch, number and SHA separately.

On GitHub run `gh pr view <number> -R <repo> --json number,baseRefName,headRepositoryOwner,headRepository,headRefName,headRefOid,state,mergeCommit` before merge and again to confirm it. Require the reviewed head SHA and the same request throughout. Only `MERGED` with the merge SHA confirms success. Keep branches through recording and leave cleanup to the owner on resume.

| Need | GitHub | GitLab | Bitbucket |
|---|---|---|---|
| Open PR or MR | `gh pr create -R <repo> --base <base> --head <branch> --title <subject> --body-file <body>` | `glab mr create -R <repo> --target-branch <base> --source-branch <branch> --title <subject> --description-file <body>` | `POST /2.0/repositories/{ws}/{repo}/pullrequests` with source and destination branches |
| CI status of this branch | `gh pr checks <number> -R <repo> --watch` | `glab mr view <iid> -R <repo> -F json` (check `head_pipeline` for the reviewed SHA) | `GET /2.0/repositories/{ws}/{repo}/commit/{sha}/statuses` |
| CI status of the default branch | `gh run list -R <repo> --branch <default> --limit 1` | `glab ci list -R <repo> --ref <default> --per-page 1` | the statuses endpoint with the default branch's head sha |
| Merge | `gh pr merge <number> -R <repo> --squash --match-head-commit <reviewed-sha>`, then confirm as above | `glab mr merge <iid> -R <repo> --squash`, then confirm `glab mr view <iid> -R <repo> -F json` reports `merged` | `POST /2.0/repositories/{ws}/{repo}/pullrequests/{id}/merge`, then confirm `GET .../pullrequests/{id}` has state `MERGED` |
| Review comments | `gh pr view <number> -R <repo> --comments` | `glab mr view <iid> -R <repo> --comments` | `GET /2.0/repositories/{ws}/{repo}/pullrequests/{id}/comments` |
| Review state | `gh pr view <number> -R <repo> --json reviewDecision,reviews,comments`, plus `gh api graphql` for `pullRequest.reviewThreads.nodes.isResolved` | `glab mr view <iid> -R <repo> -F json` (`blocking_discussions_resolved`, `detailed_merge_status`) | `GET .../pullrequests/{id}` (`participants[].state`) and `GET .../pullrequests/{id}/comments` |
| Open issues | `gh issue list -R <repo> --state open --limit 50 --json number,title,body,labels,createdAt,url` | `glab issue list -R <repo> --per-page 50 --output json` | `GET /2.0/repositories/{ws}/{repo}/issues` with `q` = `state="new" OR state="open" OR state="on hold"`, URL-encoded (404 when the issue tracker is off: no issues) |

Review state blocks a merge (loop.md, Merge, gate c) when: GitHub `reviewDecision` is `CHANGES_REQUESTED`, any reviewer's latest review is `CHANGES_REQUESTED`, or a review thread has `isResolved` false; GitLab `blocking_discussions_resolved` is false or `detailed_merge_status` is not `mergeable`; Bitbucket a participant has state `changes_requested`. On every host, a comment from anyone but the account that opened the PR or MR that is newer than the branch's last push and has no reply also blocks.

The PR or MR body (`<body>`) is defined here and nowhere else. The engineer writes, in order: the root cause (fix) or the task heading, the verify lines (summary and exit code), `Tier: <model id>` and "For the plan". After the last review run the CTO adds "Review": one line per check with its verdict, then the cosmetic findings of the security and design reviews. Findings the `code-review` skill grades `nit` or `pre_existing` stay out unless the owner asks for them, as that skill requires. Any footer the host requires comes last. The merge runs asynchronously on the host, so the merge command can exit non-zero ("merge already in progress") after a merge that succeeded; the confirm line is the evidence.

Without API credentials on Bitbucket, print the manual steps for the owner (the PR page, both branch names, the merge option) and wait until the owner reports it merged.

## Branch protection

Set by the owner as an owner step (board.md, Owner steps): the checklist names the settings page and what to tick. The status-check settings apply only when the repository has CI; without CI the rule requires the PR or MR and blocks direct pushes:

- **GitHub**: Settings → Branches → rule for the default branch: require a pull request, require status checks (name the CI job), block force pushes. The app's PR monitor and Auto-fix exist here only. A private repository on GitHub Free has no branch protection (the API answers 403): record that in `CLAUDE.md` and rely on the PR flow.
- **GitLab**: Settings → Repository → Protected branches (Maintainers merge, nobody pushes) and Settings → Merge requests → "Pipelines must succeed".
- **Bitbucket**: Repository settings → Branch restrictions (prevent pushes, require one approval) and "Minimum successful builds" set to 1. The CTO checks status itself with the commands above.

Done when a push straight to the default branch is rejected.
