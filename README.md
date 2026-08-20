# Bancada — API de projetos, tarefas e membros

Uma API pequena e rodável: pessoas entram em projetos, projetos têm tarefas, e
quem não participa não enxerga. Uns 500 linhas de Python, sobe com um comando.

**Este repositório existe para ser revisado.** Cada pull request aqui é
analisado automaticamente pelo [Veredito](https://github.com/marianocho/hack2l),
e o parecer volta como comentário no próprio PR.

### 👉 [Comece pelos pull requests](../../pulls?q=is%3Apr)

É lá que está a demonstração. Abra qualquer um e leia o comentário — ele diz o
que foi verificado, o que foi descartado, e com que evidência.

---

## As três palavras que o parecer usa

| | |
|---|---|
| **provado** | existe artefato reproduzível: um teste que **passa** no commit base e **falha** com a mudança do PR, ou chamadas HTTP registradas contra o app rodando |
| **descartado** | a suspeita foi levantada e a verificação a derrubou. **Não é um problema no seu PR** — é ruído que já foi filtrado |
| **inconclusivo** | não deu para decidir, e a causa está dita |

O terceiro é o que quase nenhuma ferramenta entrega. Sem ele, "não consegui
verificar" vira "está tudo certo", e é assim que um defeito real passa.

## Rodar local

```bash
docker compose up -d --build
docker compose run --rm seed
curl -s localhost:8100/health
```

A API sobe na **8100** e o Postgres na **5433** — portas deslocadas porque 8000
e 5432 costumam estar ocupadas.

### As contas de exemplo

Quatro, e o número não é arbitrário: testar se alguém enxerga o que não é dela
exige **pelo menos três** — dono, participante e alguém de fora.

| conta | tem |
|---|---|
| `ana@bancada.dev` | 2 projetos |
| `bruno@bancada.dev` | 1 projeto |
| `clara@bancada.dev` | participa do projeto do bruno, não é dona de nada |
| `davi@bancada.dev` | nada — entrou agora |

As senhas saem de variáveis de ambiente, declaradas por **nome** em
`veredito.yml`. O arquivo é commitado e mora na raiz: senha literal ali seria
senha em controle de versão.

```bash
export VEREDITO_SENHA_ANA=ana-senha
export VEREDITO_SENHA_BRUNO=bruno-senha
export VEREDITO_SENHA_CLARA=clara-senha
export VEREDITO_SENHA_DAVI=davi-senha
```

## O que o serviço promete

Está em [`docs/REGRAS.md`](docs/REGRAS.md), com número de linha — porque o
parecer cita a regra **de onde ela está escrita**, e regra sem procedência é
opinião.

## Apontar o Veredito para o seu repositório

Duas coisas:

1. **`veredito.yml` na raiz** — como o app sobe, como se autentica nele, onde
   fica o código, qual banco é descartável. O [deste repositório](veredito.yml)
   serve de exemplo comentado.
2. **O workflow** em [`.github/workflows/veredito.yml`](.github/workflows/veredito.yml),
   mais um secret `ANTHROPIC_API_KEY`.

Sem o `veredito.yml` ele ainda roda, com leitura e busca — e o pré-voo **diz o
que deixou de conseguir provar** em vez de fingir cobertura. Com ele, o app sobe
de verdade e a prova passa a ser executável.

---

<sub>Ferramenta: <a href="https://github.com/marianocho/hack2l">github.com/marianocho/hack2l</a> · <a href="https://veredito.dev">veredito.dev</a> · Apache-2.0</sub>
