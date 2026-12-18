import os
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from .database import Base, engine, get_db
from .models import User, Document, DocumentShare
from .schemas import RegisterIn, LoginIn, TokenOut, UserOut, DocumentCreate, DocumentUpdate, DocumentOut, ShareIn, ShareOut
from .security import hash_password, verify_password, create_access_token
from .deps import get_current_user

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Ajaia Docs API", version="1.0.0", description="Lightweight collaborative document workspace")
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in origins], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "ajaia-docs-api"}

@app.post("/api/auth/register", response_model=TokenOut, status_code=201)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "An account with this email already exists")
    user = User(name=payload.name.strip(), email=email, password_hash=hash_password(payload.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_access_token(user.id), "user": user}

@app.post("/api/auth/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_access_token(user.id), "user": user}

@app.get("/api/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


def serialize_document(doc: Document, access: str):
    return {"id": doc.id, "title": doc.title, "content": doc.content, "owner_id": doc.owner_id,
            "owner_name": doc.owner.name, "access": access, "updated_at": doc.updated_at}

def accessible_document(db: Session, doc_id: int, user: User):
    doc = db.query(Document).options(joinedload(Document.owner)).filter(Document.id == doc_id).first()
    if not doc: raise HTTPException(404, "Document not found")
    if doc.owner_id == user.id: return doc, "owner"
    share = db.query(DocumentShare).filter_by(document_id=doc_id, user_id=user.id).first()
    if not share: raise HTTPException(404, "Document not found")
    return doc, share.permission

@app.get("/api/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    owned = db.query(Document).options(joinedload(Document.owner)).filter(Document.owner_id == user.id).all()
    shares = db.query(DocumentShare).filter(DocumentShare.user_id == user.id).all()
    shared_ids = [s.document_id for s in shares]
    shared = db.query(Document).options(joinedload(Document.owner)).filter(Document.id.in_(shared_ids)).all() if shared_ids else []
    result = [serialize_document(d, "owner") for d in owned]
    result += [serialize_document(d, next(s.permission for s in shares if s.document_id == d.id)) for d in shared]
    return sorted(result, key=lambda x: x["updated_at"], reverse=True)

@app.post("/api/documents", response_model=DocumentOut, status_code=201)
def create_document(payload: DocumentCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = Document(title=payload.title.strip() or "Untitled document", content="<p></p>", owner_id=user.id)
    db.add(doc); db.commit(); db.refresh(doc); doc.owner = user
    return serialize_document(doc, "owner")

@app.get("/api/documents/{doc_id}", response_model=DocumentOut)
def get_document(doc_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc, access = accessible_document(db, doc_id, user)
    return serialize_document(doc, access)

@app.patch("/api/documents/{doc_id}", response_model=DocumentOut)
def update_document(doc_id: int, payload: DocumentUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc, access = accessible_document(db, doc_id, user)
    if access == "viewer": raise HTTPException(403, "You have view-only access")
    if payload.title is not None: doc.title = payload.title.strip() or "Untitled document"
    if payload.content is not None:
        if len(payload.content) > 1_000_000: raise HTTPException(413, "Document content exceeds 1 MB")
        doc.content = payload.content
    db.commit(); db.refresh(doc)
    return serialize_document(doc, access)

@app.delete("/api/documents/{doc_id}", status_code=204)
def delete_document(doc_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found")
    if doc.owner_id != user.id: raise HTTPException(403, "Only the owner can delete this document")
    db.delete(doc); db.commit()

@app.post("/api/documents/{doc_id}/share", response_model=ShareOut, status_code=201)
def share_document(doc_id: int, payload: ShareIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found")
    if doc.owner_id != user.id: raise HTTPException(403, "Only the owner can manage sharing")
    target = db.query(User).filter(User.email == payload.email.lower()).first()
    if not target: raise HTTPException(404, "No user found with that email. Ask them to create an account first.")
    if target.id == user.id: raise HTTPException(400, "You already own this document")
    share = db.query(DocumentShare).filter_by(document_id=doc_id, user_id=target.id).first()
    if share: share.permission = payload.permission
    else:
        share = DocumentShare(document_id=doc_id, user_id=target.id, permission=payload.permission); db.add(share)
    db.commit(); db.refresh(share)
    return {"id": share.id, "user": target, "permission": share.permission}

@app.get("/api/documents/{doc_id}/shares", response_model=list[ShareOut])
def list_shares(doc_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found")
    if doc.owner_id != user.id: raise HTTPException(403, "Only the owner can view sharing settings")
    shares = db.query(DocumentShare).options(joinedload(DocumentShare.user)).filter_by(document_id=doc_id).all()
    return [{"id": s.id, "user": s.user, "permission": s.permission} for s in shares]

@app.delete("/api/documents/{doc_id}/share/{user_id}", status_code=204)
def revoke_share(doc_id: int, user_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    doc = db.get(Document, doc_id)
    if not doc: raise HTTPException(404, "Document not found")
    if doc.owner_id != user.id: raise HTTPException(403, "Only the owner can manage sharing")
    share = db.query(DocumentShare).filter_by(document_id=doc_id, user_id=user_id).first()
    if share: db.delete(share); db.commit()

@app.post("/api/documents/import", response_model=DocumentOut, status_code=201)
async def import_file(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".txt", ".md"}: raise HTTPException(415, "Only .txt and .md files are supported")
    raw = await file.read(1_000_001)
    if len(raw) > 1_000_000: raise HTTPException(413, "File must be smaller than 1 MB")
    try: content = raw.decode("utf-8")
    except UnicodeDecodeError: raise HTTPException(400, "File must use UTF-8 encoding")
    import html
    # Small, dependency-free Markdown subset: headings, unordered/ordered lists,
    # bold and italic. Unsupported Markdown syntax is retained as readable text.
    lines = content.splitlines()
    rendered = []
    list_type = None
    def close_list():
        nonlocal list_type
        if list_type:
            rendered.append(f"</{list_type}>")
            list_type = None
    for line in lines:
        stripped = line.strip()
        if not stripped:
            close_list()
            continue
        heading = len(stripped) - len(stripped.lstrip("#"))
        if heading and heading <= 3 and stripped[heading:heading+1] == " ":
            close_list()
            rendered.append(f"<h{heading}>{html.escape(stripped[heading:].strip())}</h{heading}>")
            continue
        if stripped.startswith("- ") or stripped.startswith("* "):
            if list_type != "ul":
                close_list(); list_type = "ul"
                rendered.append("<ul>")
            rendered.append(f"<li>{html.escape(stripped[2:])}</li>")
            continue
        if len(stripped) > 2 and stripped[0].isdigit() and stripped[1:3] == ". ":
            if list_type != "ol":
                close_list(); list_type = "ol"
                rendered.append("<ol>")
            rendered.append(f"<li>{html.escape(stripped[3:])}</li>")
            continue
        close_list()
        escaped = html.escape(stripped)
        import re
        escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
        escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
        rendered.append(f"<p>{escaped}</p>")
    close_list()
    title = Path(file.filename).stem[:200] or "Imported document"
    doc = Document(title=title, content="".join(rendered) or "<p></p>", owner_id=user.id)
    db.add(doc); db.commit(); db.refresh(doc); doc.owner = user
    return serialize_document(doc, "owner")
