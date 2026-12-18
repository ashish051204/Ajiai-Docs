# Architecture and product decisions

## Product slice
Ajaia Docs focuses on a reliable document lifecycle: create → write/format → autosave → reopen → share. The dashboard distinguishes documents owned by the current user from documents shared with them. A document can be shared with an existing account as either `editor` or `viewer`.

## System shape

```text
React + Vite
  ├── Login / registration
  ├── Workspace dashboard
  ├── Tiptap rich-text editor
  └── Axios API client + bearer token
          │ HTTPS / JSON + multipart upload
          ▼
FastAPI
  ├── Authentication and request validation
  ├── Document access policy
  ├── Document and sharing endpoints
  └── TXT / Markdown import
          │ SQLAlchemy ORM
          ▼
SQLite (local) / PostgreSQL (hosted)
  ├── users
  ├── documents (HTML content)
  └── document_shares (permission grant)
```

## Data model
- `User`: account identity and password hash.
- `Document`: title, Tiptap HTML content, owner, created/updated timestamps.
- `DocumentShare`: document/user pair and permission (`editor` or `viewer`). A database uniqueness constraint prevents duplicate grants.

## Access policy
1. Owner can read, edit, delete, and manage shares.
2. Editor can read and update title/content, but cannot delete or manage sharing.
3. Viewer can read only.
4. A user without an explicit share receives a 404 for the document, avoiding disclosure that an inaccessible document exists.

## Prioritization and tradeoffs
- **Rich text over a custom editor:** Tiptap gives a usable editing surface and accessible formatting controls without spending the timebox implementing selection, cursor, and document schema behavior from scratch.
- **SQLite for local review; PostgreSQL for hosted review:** zero-cost and zero-setup local persistence. For a hosted demo, use PostgreSQL because ephemeral filesystems are not durable.
- **Existing-account sharing:** avoids implementing email delivery and invitation lifecycle. The UI explains that the recipient must register first.
- **Debounced autosave instead of explicit save:** reduces interaction friction while limiting network traffic. A visible save state communicates persistence status.
- **No real-time collaboration:** simultaneous editing requires operational presence and conflict resolution (e.g. Yjs/CRDT). It was deliberately cut to protect core document and permission reliability.

## Known limitations / next 2–4 hours
- Sanitize editor HTML on the server before rendering or sharing with untrusted users.
- Add document version snapshots and restore.
- Add a robust deployment database, schema migrations, and rate limiting.
- Add real-time collaboration with Yjs and WebSocket awareness only after durable autosave and conflict policy are designed.
- Add DOCX import/export and PDF export if reviewer workflows require them.
