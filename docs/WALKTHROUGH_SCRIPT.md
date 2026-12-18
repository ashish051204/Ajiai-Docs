# 3–5 minute walkthrough plan

1. **0:00–0:30 — Product framing.** Introduce Ajaia Docs as a focused team workspace. Explain that the goal was a dependable document lifecycle rather than a full Google Docs clone.
2. **0:30–1:20 — Document workflow.** Sign in as Alex, create a document, rename it, use bold/heading/list formatting, type a few lines, show the save state, refresh, and reopen.
3. **1:20–1:55 — File import.** Import a small UTF-8 `.md` or `.txt` file and show that it becomes an editable document. Mention the 1 MB/type limits.
4. **1:55–3:00 — Sharing and permissions.** Share with `sam@ajaia.demo` as editor, sign out, sign in as Sam, edit the document. Return as Alex and change Sam to viewer; show that viewer edits are disabled/rejected. Mention that sharing requires an existing account.
5. **3:00–3:45 — Engineering.** Show FastAPI Swagger, SQLite persistence, and the tests. Briefly explain owner/editor/viewer enforcement on the backend.
6. **3:45–4:20 — Tradeoffs and AI.** Explain why real-time editing, version history, and DOCX/PDF were deferred. Explain where AI helped scaffold and review, and how you verified behavior rather than trusting generated output.

Keep the recording under five minutes. Use a fresh browser session for the reviewer-facing flow and avoid showing secrets or local environment credentials.
