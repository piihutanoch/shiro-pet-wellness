# Shiro API contract (v1)
The agreement between the frontend and the backend. Update this file in the same PR whenever an endpoint is added or changed.

## Conventions

| Topic | Rule |
|---|---|
| Base URL | Local: `http://localhost:8000` · Live: `https://shiro-api-t1lk.onrender.com` |
| Prefix | Every endpoint starts with `/api` |
| Format | JSON in, JSON out (`Content-Type: application/json`). Exception: login takes form data. |
| Auth | Send `Authorization: Bearer <access_token>` on protected endpoints |
| Times | ISO 8601 in UTC, e.g. `2026-11-18T10:15:00Z` |
| IDs | Users are identified outside the API by `public_id` (a UUID) and `handle`. The internal integer id never leaves the backend. |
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
`[{"field": "password", "message": "Value error, Password must contain at least one number."}]`.

| Status | Codes used so far | Meaning |
|---|---|---|
| 401 | `not_authenticated`, `invalid_token`, `invalid_credentials` | Who are you? (missing, bad or expired token; wrong login) |
| 403 | `forbidden` (from Week 22) | I know who you are, but you may not do this |
| 404 | `not_found` | No such URL or object |
| 409 | `email_taken`, `handle_taken` | Conflicts with existing data |
| 422 | `validation_error` | Body or parameters failed validation |

## Endpoints

### GET /api/health (Week 1)

No auth. `200 {"status": "ok", "version": "0.1.0"}`

### POST /api/auth/signup (Week 3)

No auth. Body:

```json
{"email": "pihu@example.com", "handle": "pihu", "password": "Qz7#mKp2vL", "display_name": "Pihu"}
```

Rules:
- email: valid email, stored lowercase, unique
- handle: 3-20 characters (a-z, 0-9, _), starting with a letter, stored lowercase, unique
- password: 8-20 characters, no spaces, at least one uppercase letter, one number
  and one of `< _ @ # *`, and a zxcvbn strength score of at least 3
- # Shiro API contract (v1)
The agreement between the frontend and the backend. Update this file in the same PR whenever an endpoint is added or changed.

## Conventions

| Topic | Rule |
|---|---|
| Base URL | Local: `http://localhost:8000` · Live: `https://shiro-api-t1lk.onrender.com` |
| Prefix | Every endpoint starts with `/api` |
| Format | JSON in, JSON out (`Content-Type: application/json`). Exception: login takes form data. |
| Auth | Send `Authorization: Bearer <access_token>` on protected endpoints |
| Times | ISO 8601 in UTC, e.g. `2026-11-18T10:15:00Z` |
| IDs | Users are identified outside the API by `public_id` (a UUID) and `handle`. The internal integer id never leaves the backend. |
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
`[{"field": "password", "message": "Value error, Password must contain at least one number."}]`.

| Status | Codes used so far | Meaning |
|---|---|---|
| 401 | `not_authenticated`, `invalid_token`, `invalid_credentials` | Who are you? (missing, bad or expired token; wrong login) |
| 403 | `forbidden` (from Week 22) | I know who you are, but you may not do this |
| 404 | `not_found` | No such URL or object |
| 409 | `email_taken`, `handle_taken` | Conflicts with existing data |
| 422 | `validation_error` | Body or parameters failed validation |

## Endpoints

### GET /api/health (Week 1)

No auth. `200 {"status": "ok", "version": "0.1.0"}`

### POST /api/auth/signup (Week 3)

No auth. Body:

```json
{"email": "pihu@example.com", "handle": "pihu", "password": "Qz7#mKp2vL", "display_name": "Pihu"}
```

Rules:
- email: valid email, stored lowercase, unique
- handle: 3-20 characters (a-z, 0-9, _), starting with a letter, stored lowercase, unique
- password: 8-20 characters, no spaces, at least one uppercase letter, one number
  and one of `< _ @ # *`, and a zxcvbn strength score of at least 3
- display_name: 1-50 characters after trimming

`201` -> the new user (same shape as GET /api/users/me). `409 email_taken`, `409 handle_taken`, `422`.

### POST /api/auth/login (Week 3)

No auth. **Form data** (`application/x-www-form-urlencoded`), OAuth2 standard:
`username=<email>&password=<password>`.

`200 {"access_token": "<jwt>", "token_type": "bearer"}` · `401 invalid_credentials`.

The token's `sub` is the user's `public_id`. Tokens expire after
`ACCESS_TOKEN_EXPIRE_MINUTES` (default 60); then log in again.

### GET /api/users/me (Week 3)

Auth required. `200`:

```json
{"public_id": "3f9a2c1e-7b4d-4e8a-9c21-5d6f0a1b2c3d", "handle": "pihu", "email": "pihu@example.com", "display_name": "Pihu", "created_at": "2026-12-27T10:15:00Z"}
```

`401` if the token is missing, invalid or expired.

### PATCH /api/users/me (Week 3)

Auth required. Body: any subset of `{"display_name": "New name"}`.

`200` -> updated user · `401` · `422`.

`201` -> the new user (same shape as GET /api/users/me). `409 email_taken`, `409 handle_taken`, `422`.

### POST /api/auth/login (Week 3)

No auth. **Form data** (`application/x-www-form-urlencoded`), OAuth2 standard:
`username=<email or handle>&password=<password>`.


`200 {"access_token": "<jwt>", "token_type": "bearer"}` · `401 invalid_credentials`.

The token's `sub` is the user's `public_id`. Tokens expire after
`ACCESS_TOKEN_EXPIRE_MINUTES` (default 60); then log in again.

### GET /api/users/me (Week 3)

Auth required. `200`:

```json
{"public_id": "3f9a2c1e-7b4d-4e8a-9c21-5d6f0a1b2c3d", "handle": "pihu", "email": "pihu@example.com", "display_name": "Pihu", "created_at": "2026-12-27T10:15:00Z"}
```

`401` if the token is missing, invalid or expired.

### PATCH /api/users/me (Week 3)

Auth required. Body: any subset of `{"display_name": "New name"}`.

`200` -> updated user · `401` · `422`.