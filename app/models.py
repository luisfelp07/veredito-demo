"""O modelo: usuarios, projetos, tarefas, e quem participa de que projeto."""
from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True)
    senha: Mapped[str] = mapped_column(String(200))


class Project(Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(200))
    dono_id: Mapped[int] = mapped_column(ForeignKey("users.id"))


class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    # index=True porque a listagem de projetos agrega tarefas por project_id.
    # Sem ele o outer join agregado varre a tabela inteira a cada GET /projects,
    # independente de quantos projetos o usuario enxerga.
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), index=True)
    titulo: Mapped[str] = mapped_column(String(200))
    # Conteudo que so' quem participa do projeto pode ler.
    detalhe: Mapped[str] = mapped_column(Text, default="")


class Member(Base):
    """Quem participa de qual projeto. O dono nao precisa de linha aqui."""
    __tablename__ = "members"
    __table_args__ = (UniqueConstraint("project_id", "user_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
