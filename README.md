# EnterpriseOS

EnterpriseOS is an enterprise knowledge retrieval and decision-support system. This repository currently contains only the MVP foundation: a small FastAPI backend and a React frontend, kept independent so each can evolve and deploy on its own.

## Structure

```
EnterpriseOS/
├── backend/                 # Python API service
│   ├── app/
│   │   ├── api/             # HTTP route modules
│   │   ├── core/            # Shared application configuration
│   │   └── main.py          # FastAPI application entry point
│   ├── requirements.txt     # Minimal backend dependencies
│   └── .gitignore
├── frontend/                # React single-page application
│   ├── src/                 # UI source code
│   ├── index.html           # Vite HTML entry point
│   ├── package.json         # Frontend scripts and dependencies
│   └── .gitignore
└── .gitignore               # Repository-wide ignored files
```

## Current scope

The backend exposes a health endpoint and the frontend displays a simple MVP landing page. No retrieval pipeline, vector database, authentication, agents, or other product features are included yet.

## Run locally

Backend (Python 3.11+ recommended):

```bash
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The health check will be available at `http://127.0.0.1:8000/api/v1/health`.

Frontend (Node.js 20+ recommended):

```bash
cd frontend
npm install
npm run dev
```

## Next steps

Add feature modules behind the existing API and UI boundaries as product requirements are defined. Keep cross-cutting concerns in `backend/app/core` and avoid coupling the frontend directly to backend internals.
