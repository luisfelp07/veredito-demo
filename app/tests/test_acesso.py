"""Cobertura do caminho feliz e do isolamento mais obvio.

TODO: falta cobrir leitura de tarefa por id, o teto de participantes e o que
acontece quando duas pessoas mexem no mesmo projeto ao mesmo tempo.
"""


def test_health(cliente):
    assert cliente.get("/health").json() == {"status": "ok"}


def test_login_com_senha_errada_falha(cliente, mundo):
    r = cliente.post("/login", json={"email": "ana@bancada.dev", "senha": "errada"})
    assert r.status_code == 401


def test_sem_token_nao_lista(cliente, mundo):
    assert cliente.get("/projects").status_code == 401


def test_dono_ve_o_proprio_projeto(cliente, mundo, token):
    r = cliente.get("/projects", headers=token("ana"))
    assert r.status_code == 200
    assert [p["nome"] for p in r.json()] == ["Projeto da ana"]


def test_participante_ve_o_projeto_em_que_participa(cliente, mundo, token):
    r = cliente.get("/projects", headers=token("clara"))
    assert [p["nome"] for p in r.json()] == ["Projeto do bruno"]


def test_quem_nao_tem_nada_ve_lista_vazia(cliente, mundo, token):
    assert cliente.get("/projects", headers=token("davi")).json() == []


def test_dono_le_as_tarefas_do_projeto(cliente, mundo, token):
    r = cliente.get(f"/projects/{mundo['pa'].id}/tasks", headers=token("ana"))
    assert r.status_code == 200
    assert r.json()[0]["titulo"] == "tarefa da ana"


def test_dono_adiciona_membro(cliente, mundo, token):
    r = cliente.post(f"/projects/{mundo['pa'].id}/members",
                     params={"email": "bruno@bancada.dev"}, headers=token("ana"))
    assert r.status_code == 201
    assert r.json()["novo"] is True
