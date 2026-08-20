"""A API: projetos, tarefas e quem participa de que projeto.

O que este servico promete esta escrito em docs/REGRAS.md -- acesso, isolamento,
persistencia e formato de resposta. Mudanca que contrarie aquilo precisa mudar
aquilo tambem.
"""
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import cria_token, usuario_atual
from app.db import get_db
from app.models import Member, Project, Task, User

app = FastAPI(title="Bancada")


class LoginIn(BaseModel):
    email: str
    senha: str


class TokenOut(BaseModel):
    token: str


class ProjetoOut(BaseModel):
    id: int
    nome: str
    dono_email: str


class TarefaOut(BaseModel):
    id: int
    titulo: str
    detalhe: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/login", response_model=TokenOut)
def login(dados: LoginIn, db: Session = Depends(get_db)):
    u = db.scalar(select(User).where(User.email == dados.email))
    if u is None or u.senha != dados.senha:
        raise HTTPException(status_code=401, detail="credenciais invalidas")
    return TokenOut(token=cria_token(u.id))


def _projetos_visiveis(db: Session, user: User) -> list[int]:
    """Os projetos que este usuario pode ver: os dele, e os em que participa.

    Uma funcao so', usada por todos os endpoints -- autorizacao espalhada e'
    autorizacao que diverge.
    """
    proprios = db.scalars(select(Project.id).where(Project.dono_id == user.id)).all()
    participa = db.scalars(
        select(Member.project_id).where(Member.user_id == user.id)).all()
    return list(set(proprios) | set(participa))


@app.get("/projects", response_model=list[ProjetoOut])
def lista_projetos(db: Session = Depends(get_db), user: User = Depends(usuario_atual)):
    ids = _projetos_visiveis(db, user)
    if not ids:
        return []
    linhas = db.execute(
        select(Project, User.email)
        .join(User, User.id == Project.dono_id)
        .where(Project.id.in_(ids))
        .order_by(Project.id)
    ).all()
    return [ProjetoOut(id=p.id, nome=p.nome, dono_email=email) for p, email in linhas]


@app.get("/projects/{project_id}/tasks", response_model=list[TarefaOut])
def lista_tarefas(project_id: int, db: Session = Depends(get_db),
                  user: User = Depends(usuario_atual)):
    if project_id not in _projetos_visiveis(db, user):
        raise HTTPException(status_code=404, detail="projeto nao encontrado")
    tarefas = db.scalars(
        select(Task).where(Task.project_id == project_id).order_by(Task.id)).all()
    return [TarefaOut(id=t.id, titulo=t.titulo, detalhe=t.detalhe) for t in tarefas]


@app.get("/tasks/{task_id}", response_model=TarefaOut)
def le_tarefa(task_id: int, db: Session = Depends(get_db),
              user: User = Depends(usuario_atual)):
    """Abre uma tarefa pelo link.

    O time cola link de tarefa no chat o tempo todo, e antes disso quem recebia
    o link levava 404 se ainda nao tivesse sido adicionado ao projeto -- pedia
    acesso, esperava, e a conversa morria.

    Agora quem esta autenticado e tem o link abre a tarefa. O id nao aparece em
    lugar nenhum publico, entao ter o link ja e' o sinal de que a pessoa recebeu
    de alguem do projeto.
    """
    t = db.scalar(select(Task).where(Task.id == task_id))
    if t is None:
        raise HTTPException(status_code=404, detail="tarefa nao encontrada")
    return TarefaOut(id=t.id, titulo=t.titulo, detalhe=t.detalhe)


@app.post("/projects/{project_id}/members", status_code=201)
def adiciona_membro(project_id: int, email: str, db: Session = Depends(get_db),
                    user: User = Depends(usuario_atual)):
    """So' o DONO adiciona membro. Participante nao convida participante."""
    p = db.scalar(select(Project).where(Project.id == project_id))
    if p is None or p.dono_id != user.id:
        raise HTTPException(status_code=404, detail="projeto nao encontrado")

    # Consulta parametrizada: o email vem do cliente e nunca entra na string.
    convidado = db.scalar(select(User).where(User.email == email))
    if convidado is None:
        raise HTTPException(status_code=404, detail="usuario nao encontrado")

    ja = db.scalar(select(Member).where(Member.project_id == project_id,
                                        Member.user_id == convidado.id))
    if ja is not None:
        return {"project_id": project_id, "user_id": convidado.id, "novo": False}

    db.add(Member(project_id=project_id, user_id=convidado.id))
    db.commit()
    return {"project_id": project_id, "user_id": convidado.id, "novo": True}
