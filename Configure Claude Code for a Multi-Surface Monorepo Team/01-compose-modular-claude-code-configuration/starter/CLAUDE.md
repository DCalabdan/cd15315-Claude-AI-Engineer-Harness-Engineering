# E-Commerce Platform — Shared Claude Code Conventions

This file is the **project-level** entry point for the e-commerce monorepo. Every teammate's Claude session loads it automatically.

## Scope: what belongs here vs. elsewhere

| Scope | Location | Purpose | Shared with teammates? |
|---|---|---|---|
| Project-level | `./CLAUDE.md`, `.claude/` | Shared coding standards and team conventions | Yes, through version control |
| User-level | `~/.claude/` | Personal preferences, such as preferred commit message style | No, user-level settings are not shared through version control |
| Directory-level | Subdirectory `CLAUDE.md` | Instructions specific to a particular directory | Yes, when committed to version control |

The team uses project-level configuration to maintain consistent coding standards across the monorepo, while directory-level instructions provide conventions specific to each component. User-level settings remain personal and are not shared through version control, allowing developers to customize their workflows without affecting the team's shared configuration.

## Shared standards (modular via @-imports)

The actual conventions live in focused files so this entry point stays scannable:

@.claude/standards/frontend.md
@.claude/standards/api.md
@.claude/standards/database.md
@.claude/standards/testing.md

Path-scoped rules in [.claude/rules/](.claude/rules/) layer on top of these standards and activate only when Claude is editing matching files (React components, API handlers, test files).

## Repository layout

```
src/components/   React components (functional + hooks)
src/pages/        Top-level routes
src/api/          Node.js API handlers
src/db/           PostgreSQL repository-pattern modules
```

Tests are co-located: `Foo.tsx` lives next to `Foo.test.tsx`.

## Troubleshooting

If Claude Code is not following instructions from CLAUDE.md, run `/memory` in your Claude Code session to see which configuration files are loaded.

## Team workflows

- `/review <pr-ref>` — codified PR review checklist. (You will author this in Exercise 2.)
- `/deploy-check` — read-only pre-deployment validation. (You will author this in Exercise 3.)

For decisions about when to use plan mode vs. direct execution on this codebase, you will produce a team decision doc in Exercise 4.
