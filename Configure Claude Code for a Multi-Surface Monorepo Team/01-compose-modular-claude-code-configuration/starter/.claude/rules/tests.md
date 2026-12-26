---
description: Coding conventions for co-located TypeScript and React test files
paths:
  - "**/*.test.ts"
  - "**/*.test.tsx"
---

# Test file rules

- Use descriptive test names that clearly explain the expected behavior.
- Follow the Arrange-Act-Assert pattern to keep tests readable and consistent.
- Use test data builders to create reusable and predictable test fixtures.
- Avoid snapshot tests for business logic; use explicit assertions instead.
- Do not use `setTimeout` to wait for asynchronous operations; use proper async utilities.
- Mock external services and database dependencies to keep unit tests isolated.
- Use `describe` blocks to group related test scenarios.
- Use `beforeEach` to reset mocks and test state before each test.
- Use `expect` assertions to verify actual results against expected behavior.
- Ensure each `it` test case is independent and does not rely on execution order.
