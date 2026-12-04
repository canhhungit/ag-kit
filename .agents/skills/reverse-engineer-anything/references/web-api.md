# Authorized web and API analysis

## Collection priority
1. Source repository and published schemas.
2. User-exported HAR (sanitize Cookie, Authorization, tokens, session identifiers, query secrets, and personal data before storing).
3. Local mocks and staging deployments explicitly in scope.
4. Public documentation and manually observed UI behavior.

## Record
- Routes, URL patterns, component hierarchy, navigation transitions, UI state and validation.
- HTTP method, endpoint path, schema, status codes, auth expectations, caching, retries, and pagination.
- Evidence location and whether each detail was observed or inferred.

## Reconstruction
Implement a compatible interface from documented behavior. Use fixtures with invented non-sensitive data. For browser UI, validate responsiveness, keyboard interaction, and error states. For APIs, generate contract tests and local mock endpoints. Avoid reproducing undocumented private endpoints through aggressive discovery or authentication bypass.
