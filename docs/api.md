# Shiro API contract (v1)
The agreement between the frontend and the backend. Update this file in the same PR whenever an endpoint is added or changed.

## Conventions

| Topic | Rule |
|---|---|
| Base URL | Local: `http://localhost:8000` · Live: your Render URL |
| Prefix | Every endpoint starts with `/api` |
| Format | JSON in, JSON out (`Content-Type: application/json`). Exception: login takes form data. |
| Auth | Send `Authorization: Bearer <access_token>` on protected endpoints |
| Times | ISO 8601 in UTC, e.g. `2026-11-18T10:15:00Z` |
| IDs | Integers |
| Interactive docs | `/docs` (Swagger UI) on any running backend |

## Error format (every non-2xx response)

```json
{
  "error": {
    "code": "email_taken",
    "message": "An account with this email already exists.",
    "details": null
  }
}
```

`code` is stable and machine-readable. `message` is safe to show to users.
For `validation_error`, `details` lists the bad fields:
`[{"field": "password", "message": "String should have at least 8 characters"}]`.

| Status | Codes used so far | Meaning |
|---|---|---|
| 401 | `not_authenticated`, `invalid_token`, `invalid_credentials` | Who are you? (missing, bad or expired token; wrong login) |
| 403 | `forbidden` (from Week 22) | I know who you are, but you may not do this |
| 404 | `not_found` | No such URL or object |
| 409 | `email_taken` | Conflicts with existing data |
| 422 | `validation_error` | Body or parameters failed validation |

## Endpoints

### GET /api/health (Week 1)

No auth. `200 {"status": "ok", "version": "0.1.0"}`

### POST /api/auth/signup (Week 3)

No auth. Body:

```json
{"email": "pihu@example.com", "password": "correct-horse-42", "display_name": "Pihu"}
```

Rules: valid email (stored lowercase); password 8-128 characters with at least
one letter and one number; display_name 1-50 characters after trimming.

`201` -> the new user (same shape as GET /api/users/me). `409 email_taken`, `422`.

### POST /api/auth/login (Week 3)

No auth. **Form data** (`application/x-www-form-urlencoded`), OAuth2 standard:
`username=<email>&password=<password>`.

`200 {"access_token": "<jwt>", "token_type": "bearer"}` · `401 invalid_credentials`.

Tokens expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (default 60); then log in again.

### GET /api/users/me (Week 3)

Auth required. `200`:

```json
{"id": 1, "email": "pihu@example.com", "display_name": "Pihu", "created_at": "2026-11-18T10:15:00Z"}
```

`401` if the token is missing, invalid or expired.

### PATCH /api/users/me (Week 3)

Auth required. Body: any subset of `{"display_name": "New name"}`.

`200` -> updated user · `401` · `422`.