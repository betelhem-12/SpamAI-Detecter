<<<<<<< HEAD
# SpamGuard AI

AI-powered spam detection web app (React + Vite frontend, Django + DRF backend) with a real scikit-learn ML pipeline (TF-IDF + trained classifiers).

## Features (current)

- **Spam Detection API**: `POST /api/detect/` returns real model predictions (label, probabilities, confidence, explanation when available). No fake/hardcoded results.
- **Model training** (admin): compare MultinomialNB, LogisticRegression, Calibrated LinearSVM; select best by CV macro F1; save artifacts under `models/`.
- **History, dashboard, analytics, model performance** endpoints backed by the database and saved metadata.
- **Dataset upload/validation/training** via admin APIs (UCI SMS format).

## Repo layout (high level)

```
backend/        Django + DRF API
frontend/       Vite + React (JS)
data/           Local datasets (gitignored files) — see data/README.md
models/         Saved model artifacts (gitignored *.joblib)
```

## Prerequisites

- Python 3.10+ recommended (project tested in practice with modern Python)
- Node.js 18+ recommended

## Backend setup

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then edit DJANGO_SECRET_KEY etc.
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Backend default: `http://localhost:8000`

### Key env vars (`backend/.env`)

- `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`
- `CORS_ALLOWED_ORIGINS` (e.g. `http://localhost:5173`)
- `MODEL_ARTIFACT_DIR` (default `../models` from backend)
- `UPLOAD_DATA_DIR`

## Frontend setup

```bash
cd frontend
npm install
cp .env.example .env   # set VITE_API_BASE_URL if needed
npm run dev
```

Frontend default: `http://localhost:5173`

## Train the model (UCI SMS Spam Collection)

1. Download: https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip and extract `SMSSpamCollection` (tab-separated `label\tmessage`, often latin-1).
2. From `backend/`:

```bash
python manage.py train_model --dataset "C:\path\to\SMSSpamCollection"
```

Or use the **Admin Login** + **Datasets** page in the UI (upload file, then train). Admin endpoints require a token from `POST /api/auth/token/`.

## API (selected)

- `GET /api/health/`
- `POST /api/auth/token/` (admin login; returns token)
- `POST /api/detect/` (public) — body `{ "message": "..." }`
- `GET /api/model/status/`, `GET /api/model/performance/`
- `GET /api/dashboard/`
- `GET /api/dashboard/trends/` (query: `start_date`, `end_date`, `granularity=day|week|month`, `label=SPAM|NOT_SPAM`)
- `GET /api/dashboard/trends/export/` (CSV export with same filters)
- `GET /api/history/` (query: `page`, `page_size`, `label`, `search`, `ordering`) (+ delete/clear admin)
- `POST /api/datasets/upload/`, `GET /api/datasets/`, `POST /api/datasets/train/` (admin)

Interactive API docs (when backend is running): `http://localhost:8000/api/docs/` (Swagger UI), `http://localhost:8000/api/redoc/`, schema at `/api/schema/`.

## Testing

**Backend (Django):**
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py test
```

**Frontend (Vitest):**
```bash
cd frontend
npm install
npm test
```

## Notes

- **No fake predictions or fabricated metrics.** If no model is trained, `POST /api/detect/` returns `503` with `MODEL_UNAVAILABLE`.
- Probabilities/confidence are model estimates; the UI states they are not guarantees.
- See `data/README.md` for dataset notes.

## Legacy

Earlier Streamlit prototype files may exist in git history; the active app is the Django + React stack above.
=======
# SpamAI-Detecter
>>>>>>> cbfcb5fc55a378c400cf3391154566abbe5a39d2
