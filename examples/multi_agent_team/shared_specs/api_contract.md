# API Contract v2.1
- Base URL: `/api/v2`
- Auth: Bearer JWT (15m access token, 7d refresh token)
- Rate Limit: 120 req/min per API key (HTTP 429 with `Retry-After`)
- Error Format: `{ "error": { "code": "...", "message": "..." } }`
