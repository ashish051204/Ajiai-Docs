# Submission contents

1. `backend/` — FastAPI application, SQLAlchemy models, JWT authentication, document/share/upload endpoints, seed script, and pytest suite.
2. `frontend/` — React + Vite application, Tiptap editor, dashboard, authentication, import, and sharing UI.
3. `README.md` — setup, run, testing, deployment, demo account, and API instructions.
4. `docs/ARCHITECTURE.md` — architecture, data model, permissions, prioritization, and known limitations.
5. `docs/AI_WORKFLOW.md` — AI tools, acceleration, review decisions, and verification plan.
6. `docs/WALKTHROUGH_SCRIPT.md` — 3–5 minute video outline.
7. `render.yaml` and `frontend/vercel.json` — deployment starting configurations.
8. `WALKTHROUGH_URL.txt` — placeholder to replace with the recorded video URL.

## Reviewer access

- Alex: `alex@ajaia.demo` / `DemoPass123!`
- Sam: `sam@ajaia.demo` / `DemoPass123!`

Run `python -m app.seed` from `backend/` to create these accounts.

## URLs

- Live product: NOT DEPLOYED — deploy using the README instructions and paste the actual URL here.
- Google Drive folder: NOT CREATED — upload this project folder to Drive and paste the share URL here.
- Walkthrough video: NOT RECORDED — replace the contents of `WALKTHROUGH_URL.txt`.

## Working vs incomplete

Working in source: authentication, CRUD, rich text, autosave, persistence, TXT/MD import, editor/viewer sharing, revoke access, responsive UI, and automated tests.

Not yet completed outside source: live hosting, Google Drive upload, and recorded walkthrough. These require the submitter's own hosting/Google/recording accounts and a final smoke test.

Next 2–4 hours: deploy against persistent PostgreSQL, run a production smoke test, sanitize stored HTML, add version history, then record the walkthrough and update all URLs.
