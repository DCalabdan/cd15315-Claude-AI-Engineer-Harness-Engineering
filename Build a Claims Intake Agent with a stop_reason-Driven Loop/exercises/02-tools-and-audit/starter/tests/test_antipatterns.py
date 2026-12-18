"""Anti-pattern audit.

Verifies, by static AST analysis, that the agentic loop does NOT:
- use string-membership tests against text content to drive control flow
- use an integer-literal iteration cap as its primary stopping mechanism
- omit reference to `stop_reason` as the loop-breaking signal

And that the package broadly does not branch on `claim_type` equality
outside of the tool-schema definitions and the cost-estimate module.

Each test parses the relevant file with `ast` and walks the tree. There are
no runtime imports of claims_intake here — the audit is static, so it works
even if loop.py / tools.py do not run end-to-end.
"""

from __future__ import annotations

import ast
from pathlib import Path

PKG = Path(__file__).resolve().parents[1] / "claims_intake"
LOOP_PY = PKG / "loop.py"


def _parse(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


# ---------------------------------------------------------------------------
# Anti-pattern 1 — no string-membership tests against assistant text in the loop
# ---------------------------------------------------------------------------
def test_no_string_membership_against_text_in_loop() -> None:
    tree = _parse(LOOP_PY)
    offenders = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for op in node.ops:
                if isinstance(op, ast.In):
                    if (
                        isinstance(node.left, ast.Constant)
                        and isinstance(node.left.value, str)
                    ):
                        offenders.append(ast.unparse(node))

    assert not offenders, (
        "String membership checks found in loop.py: "
        + ", ".join(offenders)
    )


# ---------------------------------------------------------------------------
# Anti-pattern 2 — no integer-literal iteration cap as the primary stop mechanism
# ---------------------------------------------------------------------------
def test_no_integer_literal_iteration_cap_in_loop() -> None:
    """No `for _ in range(<int literal>)` and no `while <var> < <int literal>` in loop.py.

    Token/wall-clock/config-sourced budgets are explicitly allowed because they
    read their cap from a `Budget` instance (an attribute access or a function
    arg), not from a literal. If you need a cap, pass it in.
    """
    tree = _parse(LOOP_PY)
    offenders = []

    for node in ast.walk(tree):

        if isinstance(node, ast.For):
            iterator = node.iter

            if (
                isinstance(iterator, ast.Call)
                and isinstance(iterator.func, ast.Name)
                and iterator.func.id == "range"
            ):
                if any(
                    isinstance(arg, ast.Constant)
                    and type(arg.value) is int
                    for arg in iterator.args
                ):
                    offenders.append(ast.unparse(node))

        if isinstance(node, ast.While):
            condition = node.test

            if isinstance(condition, ast.Compare):
                if any(
                    isinstance(comp, ast.Constant)
                    and type(comp.value) is int
                    for comp in condition.comparators
                ):
                    offenders.append(ast.unparse(node))

    assert not offenders, (
        "Hard-coded iteration limits found. "
        "Use a Budget instead: "
        + ", ".join(offenders)
    )


# ---------------------------------------------------------------------------
# Positive evidence — stop_reason is the value that breaks the while loop
# ---------------------------------------------------------------------------
def test_stop_reason_is_loop_control() -> None:
    """loop.py references `stop_reason` AND a `while` loop exits via return/raise on it."""
    tree = _parse(LOOP_PY)

    has_stop_reason = any(
        (
            isinstance(node, ast.Attribute)
            and node.attr == "stop_reason"
        )
        or (
            isinstance(node, ast.Name)
            and node.id == "stop_reason"
        )
        for node in ast.walk(tree)
    )

    assert has_stop_reason, (
        "loop.py must reference stop_reason"
    )

    has_valid_exit = False

    for node in ast.walk(tree):
        if isinstance(node, ast.While):
            body_source = "\n".join(
                ast.unparse(statement)
                for statement in node.body
            )

            if (
                "stop_reason" in body_source
                and (
                    "return" in body_source
                    or "raise" in body_source
                )
            ):
                has_valid_exit = True

    assert has_valid_exit, (
        "The agentic loop must terminate using stop_reason"
    )


# ---------------------------------------------------------------------------
# Decision-tree-in-Python — no `if claim_type == "..."` branches in the package
# ---------------------------------------------------------------------------
def test_no_claim_type_equality_branching_in_package() -> None:
    """Decision logic about claim type lives in the model, not in Python.

    tools.py is exempt (it defines the enum in input_schema).
    pricing.py is exempt (it may map claim_type to per-queue cost weights).
    """
    offenders = []

    excluded_files = {
        "tools.py",
        "pricing.py",
        "__init__.py"
    }

    for path in PKG.rglob("*.py"):
        if path.name in excluded_files:
            continue

        tree = _parse(path)

        for node in ast.walk(tree):
            if isinstance(node, ast.Compare):
                if any(isinstance(op, ast.Eq) for op in node.ops):

                    left = node.left

                    is_claim_type = (
                        isinstance(left, ast.Name)
                        and left.id == "claim_type"
                    ) or (
                        isinstance(left, ast.Attribute)
                        and left.attr == "claim_type"
                    )

                    has_string = any(
                        isinstance(comp, ast.Constant)
                        and isinstance(comp.value, str)
                        for comp in node.comparators
                    )

                    if is_claim_type and has_string:
                        offenders.append(
                            f"{path.name}:{node.lineno}:"
                            f"{ast.unparse(node)}"
                        )

    assert not offenders, (
        "Claim-type decision logic must be handled "
        "by the model through tool calls: "
        + ", ".join(offenders)
    )
