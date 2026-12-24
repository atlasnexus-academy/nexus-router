# Spec: API Authentication & Rate Limiting

- **UID**: `201`
- **Category**: `knowledge`
- **Keywords**: `auth`, `jwt`, `oauth`, `rate limit`

## Standard Rules
- All external endpoints require Bearer JWT or signed webhook verification.
- Default rate limit: 120 requests/min per token.
- Never log raw authorization headers or bearer tokens.
