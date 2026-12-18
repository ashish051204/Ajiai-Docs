# AI-native workflow note

## Tools used
- ChatGPT was used as a planning and implementation assistant for decomposing the brief, scaffolding the FastAPI/React structure, drafting UI components, and reviewing edge cases.
- The developer remains responsible for running the application, inspecting the interface, validating API behavior, and making final product decisions.

## Where AI accelerated work
- Converted the open-ended brief into a narrow end-to-end product slice and prioritized document lifecycle, access control, import, and persistence.
- Accelerated repetitive scaffolding for SQLAlchemy models, Pydantic schemas, API routes, React screens, and setup documentation.
- Suggested test cases around shared editor access, viewer restrictions, and persistence after reopening.

## Output reviewed or constrained
- Avoided attempting a Google Docs clone or adding real-time collaboration without time to implement conflict resolution correctly.
- Kept sharing restricted to existing accounts instead of implying that email invitations are sent.
- Kept imports to UTF-8 TXT/Markdown and surfaced that limitation in product documentation.
- Treated deployment configuration as a starting point, not as evidence of a deployed service; a live URL must be created and tested by the submitter.
- Used Python standard-library PBKDF2-HMAC-SHA256 password hashing and HMAC-SHA256 signed JWTs to keep the authentication path dependency-light and avoid native bcrypt compatibility issues.

## Verification approach
- Run backend tests with `python -m pytest -q`.
- Run frontend production build with `npm run build`.
- Manually verify: register/login; create, rename, format, refresh, and reopen; import TXT/MD; share as editor and viewer; sign in as recipient; verify editor can edit, viewer cannot, and a stranger cannot read; revoke access.
- Inspect browser console and network responses for failed saves, CORS errors, and permission errors.

## Honest status
AI-assisted code generation is not a substitute for verification. Before submission, run the commands above, test the deployed URLs from a fresh browser session, record the walkthrough, and update `SUBMISSION.md` and `WALKTHROUGH_URL.txt` with the actual artifacts.
