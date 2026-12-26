---
description: Coding conventions for Node.js API handlers in src/api/
paths:
   - "src/api/**/*"
---

# API handler rules

- Validate all incoming request parameters before processing an API request.
- Use `ApiError` for validation failures instead of throwing generic errors.
- Return consistent JSON error responses with appropriate HTTP status codes.
- Keep API handlers focused on request validation and response formatting; move business logic into service functions.
- Every API handler must use the `ApiError` class for invalid input and return an HTTP 400 response; do not throw a generic `Error` for request validation failures.
- Validate request bodies using the shared validation schema before calling service functions.
- Use `req.params` only for route parameters and `req.query` for query-string filters.
- Never expose internal stack traces or database errors in API responses.
- Return HTTP 404 when a requested resource cannot be found.
- Use `async/await` consistently and forward unexpected errors to the centralized error handler.