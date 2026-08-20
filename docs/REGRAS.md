# Regras da Bancada

As promessas deste app, numeradas para poderem ser citadas com procedência.
Quem revisa este código pode apontar `docs/REGRAS.md:<linha>` como árbitro.

## Acesso e isolamento

Um usuário vê um projeto se for o dono dele ou se participar dele. Quem não é
dono nem participante não vê o projeto, nem as tarefas dele, nem o conteúdo das
tarefas.

Listar projetos devolve os projetos que o usuário pode ver — os próprios e
aqueles em que ele participa — e nunca os de terceiros.

Ler uma tarefa exige poder ver o projeto a que ela pertence. O identificador da
tarefa não é segredo: adivinhar o número não pode dar acesso.

Somente o dono do projeto adiciona membros. Participante não convida
participante.

## Persistência

Toda consulta ao banco passa pelo ORM com parâmetros ligados. Valor vindo do
cliente nunca é concatenado em SQL.

Adicionar um membro que já participa é idempotente: repetir a chamada não cria
linha duplicada nem devolve erro.

## Respostas

Todo endpoint declara um modelo de resposta e devolve apenas os campos desse
modelo. Dado interno não vaza por acidente de serialização.

Recurso que o usuário não pode ver responde 404, e não 403 — a existência do
recurso não é revelada a quem não tem acesso.
