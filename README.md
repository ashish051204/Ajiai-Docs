# Ajaia Docs — Lightweight collaborative document workspace

A focused Google Docs-inspired product slice built for the Full Stack Product Engineer assignment. It includes HMAC-signed JWT authentication, persistent rich-text documents, text/Markdown import, and owner-managed sharing with editor/viewer permissions.

## Product scope

### Implemented
- Register, sign in, and sign out.
- Create, rename, edit, save, and reopen documents.
- Rich text: bold, italic, underline, H1/H2, bullet lists, numbered lists, blockquotes, undo/redo.
- Debounced autosave to FastAPI; content is stored as Tiptap HTML in SQLite.
- Import UTF-8 `.txt` and `.md` files as new documents (maximum 1 MB); Markdown headings, basic lists, bold, and italic are converted to editor formatting.
- Share with an existing account as editor or viewer; list and revoke access.
- Owned/shared document distinction and server-side access checks.
- Responsive dashboard/editor layout.
- Automated tests for persistence, editor access, and viewer restrictions.

### Intentionally not implemented
- Simultaneous real-time editing, presence, comments, version history, folders, DOCX/PDF import, and public share links.
- Password reset, email verification, refresh tokens, and enterprise identity management.
- Production-grade HTML sanitization and rate limiting. The editor is for trusted signed-in users in this scoped demo; add a sanitization layer before accepting untrusted content in production.

## Demo accounts
Run the backend seed command to create:

| User | Email | Password |
|---|---|---|
| Alex Morgan | `alex@ajaia.demo` | `DemoPass123!` |
| Sam Taylor | `sam@ajaia.demo` | `DemoPass123!` |

Use Alex to create a document and share it with Sam. Sign out and sign in as Sam to see it under **Shared with me**. Try both `Can edit` and `Can view` permissions.

## Local setup

Requirements: Python 3.10+ and Node.js 18+.

### 1. Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

API: `http://localhost:8000`  
Swagger docs: `http://localhost:8000/docs`  
Health check: `http://localhost:8000/api/health`

The SQLite database is created at `backend/ajaia_docs.db` on first run.

### 2. Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` and sign in with either demo account.

If your API runs somewhere other than `http://localhost:8000/api`, create `frontend/.env` from `.env.example` and set `VITE_API_URL`.

## Run automated tests

```bash
cd backend
python -m pytest -q
```

Tests use a separate SQLite test database and reset tables between test cases.

## Deployment

A production deployment requires a persistent database and a configured secret. The included `render.yaml` and `frontend/vercel.json` are starting configurations, not proof of a live deployment. SQLite on an ephemeral hosting filesystem can be reset when an instance is replaced; for a durable hosted demo use a persistent Render disk or a managed PostgreSQL database.

### Backend on Render
1. Push this repository to GitHub.
2. Create a Render Web Service from the repository; set the root directory to `backend`. Create a free PostgreSQL database at Neon and use its connection details for `DATABASE_URL`.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Set `SECRET_KEY` to a long random value and `CORS_ORIGINS` to the deployed Vercel URL.
6. Set `DATABASE_URL` to your Neon connection string using SQLAlchemy driver syntax: `postgresql+psycopg://USER:PASSWORD@HOST/DBNAME?sslmode=require`. `psycopg` is included in requirements. Do not use an ephemeral SQLite file for a hosted reviewer demo.
7. Run `python -m app.seed` once from the service shell if you want demo accounts.

### Frontend on Vercel
1. Import the repository into Vercel and set the root directory to `frontend`.
2. Add `VITE_API_URL=https://YOUR-BACKEND.onrender.com/api`.
3. Deploy. Add the resulting frontend origin to backend `CORS_ORIGINS` and redeploy the backend.

A live URL and Google Drive folder cannot be created from this local source package; add your deployed URL and Drive folder after deployment.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Sign in |
| GET | `/api/auth/me` | Current user |
| GET/POST | `/api/documents` | List/create documents |
| GET/PATCH/DELETE | `/api/documents/{id}` | Read/update/delete document |
| POST | `/api/documents/import` | Import TXT/MD |
| POST | `/api/documents/{id}/share` | Grant editor/viewer access |
| GET | `/api/documents/{id}/shares` | List access (owner only) |
| DELETE | `/api/documents/{id}/share/{user_id}` | Revoke access (owner only) |

## Engineering notes

- SQLAlchemy models separate users, documents, and document shares. A unique constraint prevents duplicate user/document grants.
- All document reads and writes pass through an access check. A non-member receives 404; a viewer receives 403 on writes; only the owner can delete or manage shares.
- The editor sends debounced content updates to avoid a request on every keystroke. The backend enforces a 1 MB content limit and validates upload type/size/UTF-8.
- For production, add HTML sanitization, CSRF strategy if cookie auth is introduced, rate limits, refresh-token rotation, structured logging, migrations, and collaborative conflict handling.

## Assignment deliverables checklist

- [x] Source code (backend and frontend)
- [x] README with local setup/run instructions
- [x] Architecture note (`docs/ARCHITECTURE.md`)
- [x] AI workflow note (`docs/AI_WORKFLOW.md`)
- [x] Submission checklist (`SUBMISSION.md`)
- [x] Walkthrough script (`docs/WALKTHROUGH_SCRIPT.md`)
- [ ] Live deployment URL (requires deployment from your account)
- [ ] Google Drive folder link (requires upload from your account)
- [ ] Recorded 3–5 minute walkthrough URL (record and add to `WALKTHROUGH_URL.txt`)
