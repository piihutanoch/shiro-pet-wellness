# Shiro

A pet wellness and community app: pet profiles, daily check-ins, weather safety
alerts, anomaly detection on check-in data, and a community feed.

| Layer | Tech |
|---|---|
| Frontend | React + TypeScript (Vite), Tailwind CSS, React Router |
| Backend | FastAPI, Pydantic Settings, pytest |

## Run locally

Needs: Python 3.13, Node.js 22+, Git.

### 1. Backend (terminal 1)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

- API: http://localhost:8000/api/health
- Interactive docs: http://localhost:8000/docs

Windows: if PowerShell says "running scripts is disabled", run this once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2. Frontend (terminal 2)

```bash
cd frontend
npm install
cp .env.example .env.local       # Windows: copy .env.example .env.local
npm run dev
```

- App: http://localhost:5173 (the top bar should say "Backend connected")

### Tests

```bash
cd backend
pytest
```

## Docs

- [API contract](docs/api.md)