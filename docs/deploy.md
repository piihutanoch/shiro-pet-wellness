# Deploying Shiro

Three parts, three hosts. Free tiers change: re-check each host's pricing page.

| Part | Host | Root directory | Live address |
|---|---|---|---|
| Database | Neon (free plan) | - | private (project `shiro`, region Singapore) |
| Backend | Render web service (free) | `backend` | https://shiro-api-t1lk.onrender.com |
| Frontend | Vercel | `frontend` | https://shiro-pet-wellness.vercel.app |

- Neon suspends after ~5 min idle; the first query wakes it.
- Render sleeps after ~15 min idle; the first request can take ~1 min.
- Render and Vercel redeploy automatically on every push to `master`.

## 1. Database (Neon)

1. Project `shiro`, region AWS Asia Pacific (Singapore).
2. Copy the connection string from **Connect** (format: "Connection string",
   starts with `postgresql://`, no `psql` and no quotes). Treat it like a password.
3. Apply migrations from `backend/` on your laptop (PowerShell):
   ```powershell
   $env:DATABASE_URL="<neon connection string>"
   alembic upgrade head
   Remove-Item Env:DATABASE_URL
   ```
   The last line is important: it switches back to the local database.
4. Check in Neon's SQL Editor: `SELECT * FROM alembic_version;` shows the
   latest revision id.

## 2. Backend (Render)

New -> Web Service -> repo `shiro-pet-wellness`.

| Setting | Value |
|---|---|
| Branch | `master` |
| Root Directory | `backend` |
| Runtime | Python 3 (version from `backend/.python-version`) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Region | Singapore |
| Instance type | Free |
| Health Check Path | `/api/health` |

Environment variables (names only, never commit the values):

| Key | Value |
|---|---|
| `ENVIRONMENT` | `production` |
| `DATABASE_URL` | Neon connection string |
| `CORS_ORIGINS` | `https://shiro-pet-wellness.vercel.app,http://localhost:5173` |

Watch the key names: `CORS_ORIGINS` (with S). A wrong name is silently ignored.

## 3. Frontend (Vercel)

Add New -> Project -> import `shiro-pet-wellness`.

| Setting | Value |
|---|---|
| Root Directory | `frontend` |
| Framework preset | Vite |
| Env var `VITE_API_URL` | `https://shiro-api-t1lk.onrender.com` (no trailing slash) |

- `VITE_` values are baked in at **build** time: after changing one, redeploy.
- `VITE_` values are public: never put a secret in one.
- `frontend/vercel.json` makes refreshing `/login` serve the app instead of a 404.

## 4. Connecting them

The Vercel address must be in Render's `CORS_ORIGINS`, exactly
(scheme + host, no trailing slash, no path). Saving it on Render redeploys.

## Every later migration (e.g. pets in Week 8)

1. Merge the PR containing the new migration.
2. Run `alembic upgrade head` against Neon (step 1.3) **before or right as**
   the new backend code goes live.

## Troubleshooting

- Render fails with `Field required ... database_url` -> env var missing or misspelled.
- Banner says "Backend not reachable" but `/api/health` works in a tab ->
  CORS: the site's origin is not exactly in `CORS_ORIGINS`; or `VITE_API_URL`
  is wrong (fix it and redeploy on Vercel).
- `/login` refresh gives a Vercel 404 -> `vercel.json` missing or Root Directory
  not `frontend`.
- Vercel preview URLs (`shiro-git-...vercel.app`) show "Backend not reachable":
  expected, they are not in `CORS_ORIGINS`. Test on the production URL.
- `relation "users" does not exist` on the live site -> migrations not run on Neon.