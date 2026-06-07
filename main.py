import os
import shutil
import hashlib

from datetime import datetime, timedelta

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    UploadFile,
    File,
    Form
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from fastapi.responses import FileResponse

from jose import jwt

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    ForeignKey
)

from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    Session
)

# =========================================================
# CONFIG
# =========================================================

SECRET_KEY = "SUPER_SECRET_KEY"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

DATABASE_URL = "sqlite:///./securevault.db"

# =========================================================
# DATABASE
# =========================================================

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

# =========================================================
# MODELS
# =========================================================


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String, unique=True)
    password = Column(String)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    description = Column(String)
    category = Column(String)
    size = Column(Integer)
    author = Column(String)
    created_at = Column(String)
    file_path = Column(String)


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    document_id = Column(Integer, ForeignKey("documents.id"))

# =========================================================
# AUTH
# =========================================================


security = HTTPBearer()


def hash_password(password: str):

    return hashlib.sha256(
        password.encode()
    ).hexdigest()


def verify_password(plain, hashed):

    return (
        hashlib.sha256(
            plain.encode()
        ).hexdigest()
        == hashed
    )


def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("user_id")

        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return user

    except:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

# =========================================================
# APP
# =========================================================

app = FastAPI(
    title="SecureVault API",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

os.makedirs("uploads", exist_ok=True)

# =========================================================
# CREATE DUMMY FILES
# =========================================================

dummy_files = [
    "uploads/contrato_q1.pdf",
    "uploads/financeiro.pdf"
]

for file_path in dummy_files:

    if not os.path.exists(file_path):

        with open(file_path, "wb") as f:
            f.write(b"SecureVault Fake PDF File")

# =========================================================
# SEED
# =========================================================


def create_seed():

    db = SessionLocal()

    user_exists = db.query(User).first()

    if user_exists:
        db.close()
        return

    user = User(
        name="João Silva",
        email="usuario@empresa.com",
        password=hash_password("senha123")
    )

    db.add(user)

    docs = [
        Document(
            title="Contrato Q1",
            description="Contrato do primeiro trimestre",
            category="Contratos",
            size=204800,
            author="Ana Lima",
            created_at="2025-03-01",
            file_path="uploads/contrato_q1.pdf"
        ),
        Document(
            title="Financeiro Anual",
            description="Relatório financeiro anual",
            category="Financeiro",
            size=102400,
            author="Carlos Souza",
            created_at="2025-04-10",
            file_path="uploads/financeiro.pdf"
        )
    ]

    db.add_all(docs)

    db.commit()
    db.close()


create_seed()

# =========================================================
# STATUS
# =========================================================


@app.get("/status")
def status():

    return {
        "status": "ok",
        "version": "1.0.0"
    }

# =========================================================
# LOGIN
# =========================================================


@app.post("/auth/login")
def login(
    body: dict,
    db: Session = Depends(get_db)
):

    email = body.get("email")
    password = body.get("password")

    user = db.query(User).filter(
        User.email == email
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    if not verify_password(
        password,
        user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    token = create_access_token({
        "user_id": user.id
    })

    return {
        "token": token,
        "expires_in": 3600,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }

# =========================================================
# REFRESH TOKEN
# =========================================================


@app.post("/auth/refresh")
def refresh(
    user=Depends(get_current_user)
):

    token = create_access_token({
        "user_id": user.id
    })

    return {
        "token": token,
        "expires_in": 3600
    }

# =========================================================
# DOCUMENTS
# =========================================================


@app.get("/documents")
def documents(
    page: int = 1,
    limit: int = 20,
    category: str = None,
    search: str = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    query = db.query(Document)

    if category:
        query = query.filter(
            Document.category == category
        )

    if search:
        query = query.filter(
            Document.title.contains(search)
        )

    total = query.count()

    docs = query.offset(
        (page - 1) * limit
    ).limit(limit).all()

    return {
        "data": [
            {
                "id": d.id,
                "title": d.title,
                "category": d.category,
                "size": d.size,
                "created_at": d.created_at
            }
            for d in docs
        ],
        "total": total,
        "page": page
    }

# =========================================================
# DOCUMENT DETAILS
# =========================================================


@app.get("/documents/{id}")
def document_details(
    id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    doc = db.query(Document).filter(
        Document.id == id
    ).first()

    if not doc:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "id": doc.id,
        "title": doc.title,
        "description": doc.description,
        "category": doc.category,
        "size": doc.size,
        "author": doc.author,
        "created_at": doc.created_at,
        "download_url": f"/documents/{doc.id}/file"
    }

# =========================================================
# DOWNLOAD FILE
# =========================================================


@app.get("/documents/{id}/file")
def download_file(
    id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    doc = db.query(Document).filter(
        Document.id == id
    ).first()

    if not doc:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not os.path.exists(doc.file_path):
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    return FileResponse(
        path=doc.file_path,
        filename=os.path.basename(doc.file_path)
    )

# =========================================================
# UPLOAD
# =========================================================


@app.post("/upload")
def upload(
    file: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form(...),
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    allowed_types = [
        "application/pdf",
        "image/jpeg",
        "image/png"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=422,
            detail="Invalid file type"
        )

    filename = f"{datetime.now().timestamp()}_{file.filename}"

    file_path = f"uploads/{filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    size = os.path.getsize(file_path)

    doc = Document(
        title=title,
        description="Uploaded document",
        category=category,
        size=size,
        author=user.name,
        created_at=str(datetime.now().date()),
        file_path=file_path
    )

    db.add(doc)

    db.commit()

    db.refresh(doc)

    return {
        "id": doc.id,
        "title": doc.title,
        "message": "Upload realizado com sucesso"
    }

# =========================================================
# FAVORITES
# =========================================================


@app.post("/favorites")
def add_favorite(
    body: dict,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    document_id = body.get("document_id")

    existing = db.query(Favorite).filter(
        Favorite.user_id == user.id,
        Favorite.document_id == document_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Already in favorites"
        )

    favorite = Favorite(
        user_id=user.id,
        document_id=document_id
    )

    db.add(favorite)

    db.commit()

    db.refresh(favorite)

    return {
        "message": "Adicionado aos favoritos",
        "favorite_id": favorite.id
    }


@app.delete("/favorites/{id}")
def remove_favorite(
    id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    favorite = db.query(Favorite).filter(
        Favorite.id == id
    ).first()

    if not favorite:
        raise HTTPException(
            status_code=404,
            detail="Favorite not found"
        )

    db.delete(favorite)

    db.commit()

    return {
        "message": "Removido dos favoritos"
    }

# =========================================================
# DOWNLOADS
# =========================================================


@app.get("/downloads")
def downloads(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    docs = db.query(Document).all()

    return [
        {
            "id": d.id,
            "document_id": d.id,
            "title": d.title,
            "downloaded_at": d.created_at,
            "local_path": d.file_path
        }
        for d in docs
    ]

# =========================================================
# ROOT
# =========================================================


@app.get("/")
def root():

    return {
        "message": "SecureVault API Running"
    }

# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )