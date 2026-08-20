"""Login e o usuario da requisicao. JWT simples, sem refresh -- e' bancada."""
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User

JWT_SECRET = os.getenv("JWT_SECRET", "bancada-local-nao-e-segredo")
JWT_ALG = "HS256"


def cria_token(user_id: int) -> str:
    exp = datetime.now(timezone.utc) + timedelta(hours=12)
    return jwt.encode({"sub": str(user_id), "exp": exp}, JWT_SECRET, algorithm=JWT_ALG)


def usuario_atual(authorization: str = Header(default=""),
                  db: Session = Depends(get_db)) -> User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="sem token")
    try:
        dados = jwt.decode(authorization[7:], JWT_SECRET, algorithms=[JWT_ALG])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="token invalido")
    u = db.scalar(select(User).where(User.id == int(dados["sub"])))
    if u is None:
        raise HTTPException(status_code=401, detail="usuario nao existe")
    return u
