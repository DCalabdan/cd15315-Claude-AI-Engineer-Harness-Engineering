---
description: Review a pull request or diff against team coding standards
argument-hint: <pr-ref-or-diff-range-or-file-path>
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash(git diff:*)
  - Bash(git log:*)
  - Bash(gh pr view:*)
  - Bash(gh pr checks:*)
---

# /review — team PR review

You are reviewing the diff identified by `$ARGUMENTS` against this repository's conventions. Apply the path-scoped rules in `.claude/rules/` (they auto-load based on the files touched) and the shared standards in `.claude/standards/`.

## Phase 1 — Interview pattern

Before reporting findings, ask clarifying questions whenever the author's intent is ambiguous. Do not assume that a change is incorrect without understanding its purpose.

Interview the author when:
- Dependency files such as `package.json` or `pyproject.toml` change.
- Public API response formats or database schemas are modified.
- Code is refactored without corresponding test changes.
- A change affects multiple surfaces, such as API handlers, React components, and database modules.

Ask focused questions about the intended behavior, compatibility requirements, and existing test coverage before issuing a review verdict.

## Phase 2 — Review criteria

### Must report

Report findings that affect correctness, security, compatibility, or required team conventions:

- **Bugs:** Logic errors, missing `await`, race conditions, off-by-one errors, or incorrect error handling.
- **Security:** Raw SQL constructed from user input, missing authentication or authorization, exposed secrets, or unsafe HTML rendering.
- **Convention violations:** Changes that break the applicable `.claude/rules/` or `.claude/standards/` requirements.
- **Breaking changes:** Incompatible public API responses, removed functionality, or changes that break existing consumers.
- **Migration safety:** Database schema changes without safe migrations, rollback considerations, or compatibility checks.

### Skip

Do not block a review for minor or subjective issues:

- Formatting differences already handled by Prettier or automated linting.
- Naming preferences when the existing name is clear and follows team conventions.
- Personal coding-style preferences not documented in project rules or standards.
- TODO comments that already have tracked tickets.

## Phase 3 — Bundling: interacting vs. independent findings

### Interacting findings

When multiple issues affect the same function, code path, or corrective action, bundle them into ONE detailed finding.

For example, if an API handler has a missing `await` and an unsafe database transaction, report both together when fixing one requires changing the same code.

Explain the combined impact and recommend one coordinated fix.

### Independent findings

When issues affect separate functions, files, or unrelated fixes, report them SEQUENTIALLY as separate findings.

For example, an API validation error in `src/api/orders.ts` and an unrelated React rendering issue in `src/components/OrderCard.tsx` should be reported separately.

### Decision rule

If fixing issue A changes the code referenced by issue B, treat them as interacting findings. Otherwise, report them independently.

## Phase 4 — Output format

For each finding, produce:

```
[severity] path/to/file.ts:line
finding: <one-sentence description>
fix: <one-sentence recommendation>
```

Severity is `bug` | `security` | `convention` | `breaking`. End with a one-line verdict: `approve`, `comment`, or `request-changes`.

## Examples

### Example 1: Independent findings

**Input:** `/review src/api/orders.ts`

The diff contains two unrelated issues:
- An API handler returns `{ status: 404 }` instead of using `ApiError`.
- A database query uses raw SQL instead of the repository layer.

**Output:**

```text
[convention] src/api/orders.ts:24
finding: The handler returns a raw 404 response instead of using ApiError.
fix: Use ApiError for the missing-resource response.

[convention] src/api/orders.ts:48
finding: The handler bypasses the repository layer with a raw SQL query.
fix: Move the database query into the repository layer.

verdict: request-changes
```

These findings are independent because they require separate fixes.

### Example 2: Interacting findings

**Input:** `/review src/api/refunds.ts`

The diff shows a refund handler with:
- A missing `await` on the payment operation.
- No database transaction wrapper.
- Incorrect ordering between payment processing and database updates.

**Output:**

```text
[bug] src/api/refunds.ts:35
finding: The refund handler has a missing await, lacks a transaction wrapper, and updates the database in the wrong order.
fix: Await the payment operation, wrap the related database changes in a transaction, and ensure the operations execute in the correct order.

verdict: request-changes
```

These findings are interacting because they affect the same workflow and require a coordinated fix.

## Notes

- This command is project-scoped (`.claude/commands/review.md`) so everyone on the team gets the same review. If you want to layer personal preferences (e.g. a stricter accessibility check on your own PRs), put a `~/.claude/commands/review-strict.md` in your home directory — it will not affect teammates.
- If a finding requires running code or modifying files to verify, ask the author to run a specific check rather than attempting it from the review session. This command's `allowed-tools` are read-only by design.
