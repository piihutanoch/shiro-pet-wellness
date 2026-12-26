# Shiro

A pet wellness and community app: pet profiles, daily check-ins, weather safety
alerts, anomaly detection on check-in data, and a community feed.

**Live:**
- Frontend: https://shiro-pet-wellness.vercel.app
- Backend: https://shiro-api-t1lk.onrender.com/api/health
- Database: Neon project `shiro` (private, no public link)

The free backend sleeps when unused, so the first visit can take up to a minute.

| Layer | Tech |
|---|---|
| Frontend | React + TypeScript (Vite), Tailwind CSS, React Router |
| Backend | FastAPI, Pydantic Settings, SQLModel, Alembic, pytest |
| Database | PostgreSQL |
| Hosting | Vercel (frontend), Render (backend), Neon (database) |

## Run locally

Needs: Python 3.13, Node.js 22+, PostgreSQL 16+, Git.

### 1. Database (once)

In psql as the `postgres` user (`psql -U postgres`):

```sql
CREATE USER shiro WITH PASSWORD 'shiro_dev_password' CREATEDB;
CREATE DATABASE shiro OWNER shiro;
CREATE DATABASE shiro_test OWNER shiro;
```

### 2. Backend (terminal 1)

```bash
cd backend
python -m venv .venv               # Windows: py -3.13 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
alembic upgrade head               # creates the tables
uvicorn app.main:app --reload
```

- API: http://localhost:8000/api/health
- Interactive docs: http://localhost:8000/docs

Windows: if PowerShell says "running scripts is disabled", run this once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 3. Frontend (terminal 2)

```bash
cd frontend
npm install
cp .env.example .env.local         # Windows: copy .env.example .env.local
npm run dev
```

- App: http://localhost:5173 (the top bar should say "Backend connected")

### Tests

```bash
cd backend
pytest
```

Tests use the separate `shiro_test` database and empty it after every test.

## Docs

- [API contract](docs/api.md)
- [Deployment](docs/deploy.md)