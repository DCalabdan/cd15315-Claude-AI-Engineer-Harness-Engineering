# Plan mode vs. direct execution — team decision guide

Choosing between Claude Code's **plan mode** (investigate and propose before changing anything) and **direct execution** (change code immediately) is the single biggest leverage point in how the team uses the harness day-to-day. The wrong mode at either extreme costs us: plan mode for trivial fixes is friction; direct execution for architectural changes burns context and produces rework.

<!--
TODO: Replace this comment with a blockquote citation for the Knight-Webb
      "SWE Is Becoming Plan and Review" anchor talk that frames this decision,
      for example:

        > Anchor talk: Knight-Webb, "SWE Is Becoming Plan and Review."

      The validator checks that the citation names the speaker (Knight-Webb), the
      talk title, and the words "anchor talk".
-->

This doc walks four concrete decisions against our codebase: one plan-mode example, one direct-execution example, one Explore-subagent example, and one combined-workflow example.

---

## 1. Plan-mode example

### Scenario: Extract a shared shopping cart hook

The team needs to refactor shopping cart functionality currently duplicated across three React components:

- `src/components/Cart/Cart.tsx`
- `src/components/Checkout/Checkout.tsx`
- `src/components/MiniCart/MiniCart.tsx`

The proposed change is to extract the shared cart state and behavior into a reusable useCart(userId) hook under src/hooks/.

### Why use plan mode?

This is a multi-file refactor that affects three components and introduces a shared abstraction. There are multiple valid approaches to managing cart state, including a custom React hook, context-based state management, or a shared service.

Use plan mode to investigate the existing implementations, compare approaches, and agree on the hook's interface before changing code.

Planning first helps prevent costly rework by identifying dependencies, state synchronization concerns, and component-specific behavior before implementation begins.

### Proposed plan

1. Inspect the cart state and behavior in all three components.
2. Identify shared logic and differences between the components.
3. Design the useCart(userId) hook interface.
4. Review the proposed architecture and obtain approval.
5. Implement the shared hook and update the three components.
6. Run the relevant tests to verify that existing cart behavior is preserved.

---

## 2. Direct-execution example

<!--
TODO: Write a direct-execution worked example. Requirements:

  - Target a single, well-scoped change in ONE function. A natural candidate is
    adding a `min: 0` validation to the quantity field in the orders schema or
    handler:
      - src/api/orders/handler.ts (or src/api/_schemas/orders.ts)
    Confirm the file exists before referencing it.

  - State the reasoning that uses the direct-execution criterion: simple,
    well-scoped changes.

  - Convey the bar for "direct execution": you (the author) already know what
    the diff looks like before invoking Claude. If you can describe the change
    in one sentence and predict the patch, skip planning.
-->

---

## 3. Explore-subagent example

<!--
TODO: Write an Explore-subagent worked example. Requirements:

  - A real discovery task in this codebase. A natural candidate: "find every
    place we call `processRefund`" — the answer touches src/api/orders/refund.ts,
    src/api/billing/issue.ts, and src/services/payment.ts. Confirm the files
    and the call sites exist before referencing them.

  - State the reasoning that uses the Explore criterion: isolating verbose
    discovery output and returning summaries to preserve main conversation context.

  - REFERENCE THE SCRATCHPAD PATTERN. The Explore sub-agent
    should write its working notes to a scratchpad file (e.g. tmp/refund-callsites.md)
    so the inventory survives the main session's context window. Name it
    explicitly — "scratchpad pattern" should appear in your text.
-->

---

## 4. Combined workflow — plan mode for investigation, then direct execution

<!--
TODO: Write a combined-workflow worked example. This is the most subtle of the
      four — developers often see plan mode and direct execution as binary. The
      combined workflow uses plan mode for the DISCOVERY part (where you don't
      yet know the call-site list) and direct execution for the MECHANICAL part
      (where the rename is keystrokes once the list is known).

      Requirements:

      - A real change in this codebase where investigation should precede edits.
        A natural anchor: renaming `ordersRepo.findById` → `ordersRepo.getById`
        in src/db/orders.ts to align with a team naming convention
        (get* for single-row reads, find* for multi-row). The investigation
        question is "where is findById called, and are any of them dynamic
        (constructed string lookups grep would miss)?" — plan mode handles that.
        Once the call-site list is in hand, the rename itself is mechanical:
        direct execution.

      - State the reasoning: "Combining plan mode for investigation with
        direct execution for implementation."

      - Show the flow as a 3-step sequence: (1) plan mode investigates and
        proposes; (2) you approve the plan; (3) direct execution applies the
        rename and runs tests.
-->

---

## Quick reference

| Situation | Mode |
|-----------|------|
| Single function, fix is obvious, you can predict the diff | Direct execution |
| Multi-file refactor, API shape is debatable | Plan mode |
| Discovery / inventory across the codebase, you'll throw away the intermediate steps | Explore subagent |
| Investigation-then-mechanical-change | Plan mode → direct execution |
| Architectural decision (which database, which queue) | Plan mode, possibly with a fork to compare options |

When in doubt: plan mode is recoverable (you can switch to execution), but direct execution on a complex change is not. Default to plan when uncertain.
