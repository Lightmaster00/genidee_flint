import datetime as dt
import hashlib
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session

from app import domain, engine as engine_mod, models, schemas, specgen
from app.db import Base, SessionLocal, engine

app = FastAPI(title="Genidee Flint - MVP Maturation & Standardisation")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(models.User).first():
            db.add(models.User(id=secrets.token_hex(8), email="demo@genidee.fr", name="Demo", password_hash="demo"))
            db.commit()
    finally:
        db.close()


@app.on_event("startup")
def startup():
    init_db()


def hash_password(password: str) -> str:
    salt_hex = secrets.token_hex(8)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100_000).hex()
    return f"{salt_hex}:{digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest = stored.split(":", 1)
        expected = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100_000).hex()
        return secrets.compare_digest(expected, digest)
    except Exception:
        return False


def create_session(db, user_id):
    token = secrets.token_urlsafe(16)
    db.add(models.Session(token=token, user_id=user_id, expires_at=dt.datetime.utcnow() + dt.timedelta(days=7)))
    db.commit()
    return token


def user_from_token(db, token: str):
    if not token:
        return None
    s = db.query(models.Session).filter_by(token=token).first()
    if not s or s.expires_at < dt.datetime.utcnow():
        return None
    return db.query(models.User).get(s.user_id)


def get_current_user(token: str = Header(alias="Authorization")) -> models.User:
    db = SessionLocal()
    try:
        user = user_from_token(db, token.replace("Bearer ", "")) if token else None
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Non authentifie")
        return user
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def to_project_out(state):
    maturity = engine_mod.compute_maturity(state)
    return schemas.ProjectOut(
        id=state.get("id") or "",
        name=state.get("name") or "",
        module=state.get("module") or "logiciel",
        brief=state.get("brief") or "",
        client_name=state.get("client_name") or "",
        maturity_score=maturity.get("score") or 0.0,
        blocks=state.get("blocks") or [],
        answers=state.get("answers") or {},
        alerts=state.get("alerts") or [],
        share_token=state.get("share_token"),
        share_mode=state.get("share_mode"),
    )


@app.post("/api/auth/register")
def register(payload: schemas.RegisterIn, db: Session = Depends(get_db)):
    if not payload.email or "@" not in payload.email:
        raise HTTPException(status_code=422, detail="Email invalide")
    existing = db.query(models.User).filter_by(email=payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Cet email est deja utilise")
    user = models.User(id=secrets.token_hex(8), email=payload.email, name=payload.name or payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    token = create_session(db, user.id)
    return {"token": token, "user": schemas.UserOut(id=user.id, email=user.email, name=user.name)}


@app.post("/api/auth/login")
def login(payload: schemas.LoginIn, db: Session = Depends(get_db)):
    user = db.query(models.User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Identifiants invalides")
    token = create_session(db, user.id)
    return {"token": token, "user": schemas.UserOut(id=user.id, email=user.email, name=user.name)}


@app.get("/api/auth/me")
def me(user: models.User = Depends(get_current_user)):
    return {"id": user.id, "email": user.email, "name": user.name}


@app.get("/api/projects")
def list_projects(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    projects = db.query(models.Project).filter_by(owner_id=user.id).order_by(models.Project.updated_at.desc()).all()
    return [to_project_out(engine_mod.load_state(p)) for p in projects]


@app.post("/api/projects")
def create_project(payload: schemas.ProjectCreateIn, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    module = payload.module or domain.detect_domain(payload.brief) or "logiciel"
    p = models.Project(
        id=secrets.token_hex(8),
        owner_id=user.id,
        name=payload.name,
        module=module,
        brief_raw=payload.brief or "",
        constraints_json={},
        answers_json={},
        blocks_json=domain.init_blocks(module),
        alerts_json=[],
    )
    db.add(p)
    db.commit()
    state = engine_mod.load_state(p)
    if payload.brief and payload.brief.strip():
        b = engine_mod.get_block(state, "b_intention_objectif")
        if b is not None:
            b["content"] = b.get("content") or {}
            b["content"]["objectif"] = payload.brief.strip()
    engine_mod.run_checks(state)
    db.add(p)
    db.commit()
    return to_project_out(state)


@app.get("/api/projects/{project_id}")
def get_project(project_id: str, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(id=project_id, owner_id=user.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return to_project_out(engine_mod.load_state(p))


@app.delete("/api/projects/{project_id}")
def delete_project(project_id: str, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(id=project_id, owner_id=user.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    db.delete(p)
    db.commit()
    return {"ok": True}


@app.post("/api/projects/{project_id}/answers")
def answer_question(project_id: str, payload: schemas.AnswerIn, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(id=project_id, owner_id=user.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    state = engine_mod.load_state(p)
    engine_mod.apply_answer(state, payload.qid, payload.value)
    engine_mod.run_checks(state)
    maturity = engine_mod.compute_maturity(state)
    next_q = engine_mod.next_questions(state, limit=3)
    p.answers_json = state.get("answers") or {}
    p.blocks_json = state.get("blocks") or []
    p.alerts_json = state.get("alerts") or []
    p.updated_at = dt.datetime.utcnow()
    db.add(p)
    db.commit()
    return {"state": state, "maturity": maturity, "next_questions": next_q}


@app.post("/api/projects/{project_id}/generate")
def generate_specifications(project_id: str, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(id=project_id, owner_id=user.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    state = engine_mod.load_state(p)
    generated = specgen.generate_blocks(state)
    blocks = list(state.get("blocks") or []) + generated
    p.blocks_json = blocks
    p.updated_at = dt.datetime.utcnow()
    db.add(p)
    db.commit()
    return {"blocks": generated}


@app.get("/api/projects/{project_id}/maturity")
def get_maturity(project_id: str, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(id=project_id, owner_id=user.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    return engine_mod.compute_maturity(engine_mod.load_state(p))


@app.get("/api/projects/{project_id}/next")
def next_question(project_id: str, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(id=project_id, owner_id=user.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    state = engine_mod.load_state(p)
    return {"next_questions": engine_mod.next_questions(state, limit=3)}


@app.post("/api/projects/{project_id}/share")
def share_project(project_id: str, mode: str = "private", user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(id=project_id, owner_id=user.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    token = p.share_token or secrets.token_urlsafe(12)
    p.share_token = token
    p.share_mode = mode
    p.updated_at = dt.datetime.utcnow()
    db.add(p)
    db.commit()
    return {"token": token, "share_url": f"/s/{token}", "mode": mode}


@app.get("/api/projects/{project_id}/export")
def export_project(project_id: str, format: str = "markdown", user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(id=project_id, owner_id=user.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    state = engine_mod.load_state(p)
    maturity = engine_mod.compute_maturity(state)
    fmt = (format or "markdown").lower()
    if fmt == "markdown":
        return JSONResponse(content={"filename": "cahier-des-charges.md", "content": specgen.build_markdown(state, state.get("blocks") or [], maturity)})
    if fmt == "json":
        return JSONResponse(content=specgen.build_json(state, state.get("blocks") or [], maturity))
    if fmt == "pdf":
        pdf_bytes = specgen.render_pdf(state, state.get("blocks") or [], maturity)
        tmp_path = "/tmp/genidee_export.pdf"
        with open(tmp_path, "wb") as f:
            f.write(pdf_bytes)
        return FileResponse(path=tmp_path, media_type="application/pdf", filename=f"{project_id}.pdf")
    raise HTTPException(status_code=400, detail="Format non supporte")


@app.post("/api/share/{token}/create")
def create_share_link(token: str, mode: str = "private"):
    return {"token": token, "share_url": f"/s/{token}", "mode": mode}


@app.get("/api/share/{token}")
def get_shared_project(token: str, db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(share_token=token).first()
    if not p:
        raise HTTPException(status_code=404, detail="Lien invalide")
    state = engine_mod.load_state(p)
    maturity = engine_mod.compute_maturity(state)
    comments = db.query(models.Comment).filter_by(token=token).all()
    return {
        "project": to_project_out(state),
        "blocks": state.get("blocks") or [],
        "maturity": maturity,
        "comments": [{"id": c.id, "block_id": c.block_id, "author": c.author, "text": c.text, "created_at": str(c.created_at)} for c in comments],
    }


@app.post("/api/share/{token}/comments")
def add_comment(token: str, payload: schemas.CommentIn, db: Session = Depends(get_db)):
    p = db.query(models.Project).filter_by(share_token=token).first()
    if not p:
        raise HTTPException(status_code=404, detail="Lien invalide")
    db.add(models.Comment(id=secrets.token_hex(8), token=token, block_id=payload.block_id, author=payload.author, text=payload.text))
    db.commit()
    return {"ok": True}


@app.post("/api/spaces")
def create_space(name: str, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = models.Space(id=secrets.token_hex(8), owner_id=user.id, name=name or "Espace B2B")
    db.add(s)
    db.commit()
    return {"id": s.id, "name": s.name}


@app.get("/api/spaces")
def list_spaces(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [{"id": s.id, "name": s.name} for s in db.query(models.Space).filter_by(owner_id=user.id).all()]


@app.post("/api/spaces/{space_id}/projects")
def create_client_project(space_id: str, payload: schemas.ProjectCreateIn, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(models.Space).filter_by(id=space_id, owner_id=user.id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Espace introuvable")
    module = payload.module or domain.detect_domain(payload.brief) or "logiciel"
    p = models.Project(id=secrets.token_hex(8), owner_id=user.id, space_id=s.id, name=payload.name, module=module, brief_raw=payload.brief or "", client_name=payload.brief and payload.brief[:80] or "")
    db.add(p)
    db.commit()
    return {"id": p.id}
