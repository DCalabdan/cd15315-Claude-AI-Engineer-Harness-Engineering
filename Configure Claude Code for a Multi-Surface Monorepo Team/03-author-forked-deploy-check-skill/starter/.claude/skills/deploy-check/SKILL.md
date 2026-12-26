---
name: deploy-check
description: Run read-only pre-deployment checks for the team's monorepo
context: fork
argument-hint: "<branch-or-pr>"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash(git status:*)
  - Bash(git diff:*)
  - Bash(gh pr view:*)
  - Bash(gh pr checks:*)
---

# /deploy-check

Runs the team's pre-deployment validation checklist against the current working tree and the branch you're about to ship. Read-only by design — this skill never modifies files, never pushes, never deploys. It returns a single structured summary so the calling session can decide whether to proceed.

## Why this is a skill (not a CLAUDE.md addition)

The `/deploy-check` workflow belongs in a skill because it is an on-demand, task-specific operation that runs only before deployment. It uses `context: fork` to perform detailed checks in an isolated context without filling the main conversation with intermediate output.

By contrast, `CLAUDE.md` contains always-loaded, universal project conventions that Claude Code needs during every session. Keeping deployment checks in a separate skill reduces unnecessary context usage.

## Why `context: fork`

The `context: fork` setting runs the deploy-check skill in an isolated sub-agent context. This keeps verbose intermediate output, such as file enumeration, Git diffs, and individual check results, out of the main conversation. Only the final structured deployment summary returns to the calling session.

This follows the Branching Reality pattern: begin from a shared starting point, then perform isolated explorations without bringing their intermediate working output back into the parent context. Claude Code's `context: fork` is a product feature that applies this pattern at the skill-invocation level, while `fork_session` applies a similar concept to an entire session.

## Checks

Run all three. Each check produces a pass-or-fail verdict; if any fails, the overall summary is **fail**.

### Check 1: Uncommitted changes

- **Detect:** Run `git status --porcelain` to inspect the working tree for modified, staged, or untracked files.
- **Pass:** The command returns no output, confirming that the working tree is clean.
- **Fail:** The command returns one or more file entries. Report the affected files and instruct the author to commit, stash, or resolve the changes before deployment.

### Check 2: Database migrations

- **Detect:** Run `git diff` against the target branch and inspect changes to database repositories, models, and schema-related files. Verify that any schema changes requiring migrations have corresponding migration files.
- **Pass:** All database schema changes are accompanied by the required migration files, or no migration-requiring changes are detected.
- **Fail:** A database schema change requires a migration but no corresponding migration file exists. Report the affected files and the missing migration.

### Check 3: CI checks

- **Detect:** Run `gh pr view --json statusCheckRollup` to inspect the pull request's required CI checks.
- **Pass:** All required CI checks report `SUCCESS`.
- **Fail:** Any required check reports `FAILURE`, `ERROR`, or remains incomplete. Report the failing or incomplete checks and instruct the author to resolve them before deployment.

## Output format

Return exactly this shape to the main session:

```
verdict: pass | fail
checks:
  - name: <check-name>
    status: pass | fail
    detail: <one line or empty>
```

Do not include the raw `git status`, raw diff hunks, or full check logs in the returned summary — those stay in the fork. If the author wants to investigate a failed check, they can re-invoke the skill targeting that single check or run the underlying command themselves.

## Personalization

The `/deploy-check` skill is project-scoped because it is stored in `.claude/skills/deploy-check/`. This allows the entire team to use the same pre-deployment checks and maintain consistent deployment standards across the monorepo.

A teammate who prefers stricter personal checks can create a separate skill at `~/.claude/skills/deploy-check-strict/` with a different name. For example, this personal variant could fail when a pull request contains more than 500 changed lines without a sufficiently detailed PR description.

Because the personal skill is stored in the user's home directory rather than the project repository, it is not committed to the team's Git repository and does not affect other teammates.

## What this skill deliberately does not do

- It never pushes, deploys, or runs migrations. The `allowed-tools` allowlist is read-only by construction; even if a future maintainer adds `Write` here, the team's `/review` command should catch the change.
- It does not run the test suite. Tests have their own pre-merge gate in CI; duplicating that here would slow every deploy check without adding signal.
- It does not check for secrets in code. That's the job of the `gitleaks` pre-commit hook, which fails the commit, not the deploy.
