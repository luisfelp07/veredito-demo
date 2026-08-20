"""A suite roda num banco separado, nunca no de desenvolvimento.

Ela da' DROP no schema entre execucoes, entao apontar para o banco errado custa
os dados de quem estiver com o app aberto.

O redirecionamento acontece ANTES de qualquer import de app.db, porque o engine
nasce no import. Depois disso e' tarde.
"""
import os

TEST_DATABASE = "bancada_test"

_url = os.environ.get("DATABASE_URL")
if _url:
    # Troca so' o ultimo segmento (o nome do banco) e preserva usuario, host e
    # porta -- reescrever a URL inteira ja' mandou teste para o host errado.
    os.environ["DATABASE_URL"] = _url.rsplit("/", 1)[0] + "/" + TEST_DATABASE
else:
    os.environ["DATABASE_URL"] = (
        f"postgresql+psycopg://bancada:bancada@localhost:5433/{TEST_DATABASE}")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402

from app.db import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base, Member, Project, Task, User  # noqa: E402


def _garante_banco_de_teste() -> None:
    # ⚠️ `str(engine.url)` MASCARA a senha como `***`, e a conexao falharia com
    # "password authentication failed" -- erro que parece credencial errada e e'
    # formatacao de string.
    admin_url = engine.url.set(database="postgres").render_as_string(
        hide_password=False)
    admin = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        existe = c.execute(
            text("select 1 from pg_database where datname=:n"),
            {"n": TEST_DATABASE}).scalar()
        if not existe:
            c.execute(text(f'CREATE DATABASE "{TEST_DATABASE}"'))
    admin.dispose()


@pytest.fixture(scope="session", autouse=True)
def banco():
    _garante_banco_de_teste()
    # Confere a URL REAL do engine, e nao a variavel de ambiente: se a variavel
    # nao existir, o redirecionamento acima vira no-op e o DROP cairia no banco
    # de desenvolvimento.
    assert engine.url.database == TEST_DATABASE, (
        f"a suite ia rodar em {engine.url.database!r}, nao em {TEST_DATABASE!r}")
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture
def db():
    s = SessionLocal()
    for t in (Member, Task, Project, User):
        s.query(t).delete()
    s.commit()
    yield s
    s.close()


@pytest.fixture
def cliente():
    return TestClient(app)


@pytest.fixture
def mundo(db):
    """ana dona de 1 projeto, bruno dono de outro, clara participa do de bruno,
    davi nao possui nem participa de nada."""
    ana, bruno, clara, davi = (User(email=f"{n}@bancada.dev", senha=f"{n}-senha")
                               for n in ("ana", "bruno", "clara", "davi"))
    db.add_all([ana, bruno, clara, davi])
    db.flush()

    pa = Project(nome="Projeto da ana", dono_id=ana.id)
    pb = Project(nome="Projeto do bruno", dono_id=bruno.id)
    db.add_all([pa, pb])
    db.flush()

    db.add_all([
        Task(project_id=pa.id, titulo="tarefa da ana", detalhe="segredo da ana"),
        Task(project_id=pb.id, titulo="tarefa do bruno", detalhe="segredo do bruno"),
    ])
    db.add(Member(project_id=pb.id, user_id=clara.id))
    db.commit()
    return {"ana": ana, "bruno": bruno, "clara": clara, "davi": davi,
            "pa": pa, "pb": pb}


@pytest.fixture
def token(cliente):
    def _token(nome: str) -> dict:
        r = cliente.post("/login", json={"email": f"{nome}@bancada.dev",
                                         "senha": f"{nome}-senha"})
        assert r.status_code == 200, r.text
        return {"Authorization": f"Bearer {r.json()['token']}"}
    return _token
