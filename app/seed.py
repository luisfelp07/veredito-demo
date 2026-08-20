"""Dados de exemplo para desenvolvimento. Apaga e recria, entao pode repetir.

As quatro contas cobrem os casos que aparecem em suporte: quem tem varios
projetos, quem tem um, quem so' participa do projeto de outra pessoa, e quem
acabou de entrar na empresa e ainda nao foi adicionado em nada.
"""
from sqlalchemy import select

from app.db import SessionLocal, engine
from app.models import Base, Member, Project, Task, User

CONTAS = [
    ("ana@bancada.dev", "ana-senha"),
    ("bruno@bancada.dev", "bruno-senha"),
    ("clara@bancada.dev", "clara-senha"),
    ("davi@bancada.dev", "davi-senha"),      # entrou agora, ainda sem projeto
]


def main() -> None:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    db = SessionLocal()

    users = {}
    for email, senha in CONTAS:
        u = User(email=email, senha=senha)
        db.add(u)
        users[email] = u
    db.flush()

    ana = users["ana@bancada.dev"]
    bruno = users["bruno@bancada.dev"]
    clara = users["clara@bancada.dev"]

    # ana tem 2 projetos, bruno tem 1, clara e davi nao tem nenhum.
    p1 = Project(nome="Migracao do faturamento", dono_id=ana.id)
    p2 = Project(nome="Retrospectiva do trimestre", dono_id=ana.id)
    p3 = Project(nome="Reforma do onboarding", dono_id=bruno.id)
    db.add_all([p1, p2, p3])
    db.flush()

    db.add_all([
        Task(project_id=p1.id, titulo="Levantar contratos",
             detalhe="Cliente Acme paga 40k/mes; contrato vence em marco."),
        Task(project_id=p1.id, titulo="Fechar escopo",
             detalhe="Nao prometer migracao de historico antes de abril."),
        Task(project_id=p2.id, titulo="Coletar numeros",
             detalhe="Churn do trimestre ficou em 4,1%."),
        Task(project_id=p3.id, titulo="Escrever roteiro",
             detalhe="Salario da nova contratacao: 14k. Nao vazar."),
    ])

    # clara participa do projeto de bruno, mas nao e' dona de nada.
    db.add(Member(project_id=p3.id, user_id=clara.id))

    db.commit()
    print(f"seed ok: {len(CONTAS)} contas, 3 projetos, 4 tarefas.")
    db.close()


if __name__ == "__main__":
    main()
