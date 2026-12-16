# Tarefa 02 - MER e Projeto de Banco de Dados Relacional

**Aluno:** Ícaro Nonato de Freitas
**GitHub:** Icaro-Nonato
**Issue:** #656

## Q1. Elementos básicos do MER

Os três elementos básicos de um Modelo Entidade-Relacionamento são:

- Entidade, é algo do mundo real que pode ser identificada e sobre a qual queremos guardar informações. Pode ser algo concreto, como um cliente ou um funcionário, ou algo abstrato, como um projeto ou uma tarefa.

- Atributo, é uma característica que descreve uma entidade. Por exemplo, um cliente tem código, nome e e-mail. Entre os atributos, existe o identificador (ou chave), que é o atributo que nunca se repete e serve para diferenciar uma ocorrência da outra, como o código do cliente.

- Relacionamento, é a ligação entre duas ou mais entidades. Por exemplo, um cliente "possui" projetos. Os relacionamentos têm cardinalidade, que indica quantas ocorrências de uma entidade podem se ligar a outra, como 1:1, 1:N ou N:N.

## Q2. Notações de Diagramas ER

Existem várias notações para desenhar Diagramas ER. Todas representam os mesmos conceitos (entidade, atributo, relacionamento, cardinalidade), mas cada uma desenha de um jeito diferente. Algumas das principais são:

- Notação de Chen, é a notação original, criada por Peter Chen em 1976. Usa retângulos para entidades, elipses para atributos e losangos para relacionamentos, com a cardinalidade escrita como 1, N ou M.
- Notação Pé de Galinha (Crow's Foot), muito usada em ferramentas de modelagem. Os atributos ficam listados dentro do retângulo da entidade, e a cardinalidade é desenhada com símbolos na ponta da linha.
- Notação UML, vem do diagrama de classes da UML. As entidades parecem classes, e a cardinalidade (chamada de multiplicidade) é escrita como 1, 0..1, 0..* ou 1..*.
- Notação Min-Max, usada por autores como Elmasri e Navathe e por Heuser. Mostra o mínimo e o máximo de participação em pares, como (0,N) ou (1,1).
- Outras notações, como IDEF1X e Barker, também são usadas em ferramentas e empresas.

Exemplos de notações diferentes para o mesmo conceito:

| Conceito | Chen | Pé de Galinha | UML | Min-Max |
|---|---|---|---|---|
| Entidade | Retângulo | Retângulo com os atributos dentro | Retângulo (como uma classe) | Retângulo |
| Atributo | Elipse ligada à entidade | Listado dentro do retângulo | Listado dentro do retângulo | Elipse ou lista |
| Identificador | Atributo sublinhado | Marcado como PK | Marcado com {id} | Atributo sublinhado |
| Relacionamento | Losango | Linha com um verbo | Linha com um nome | Losango |
| Cardinalidade "um" | 1 | Dois tracinhos (\|\|) | 1 | (1,1) |
| Cardinalidade "zero ou muitos" | N | Bolinha + pé de galinha (o<) | 0..* | (0,N) |
| Entidade fraca (subordinada) | Retângulo duplo, com relacionamento em losango duplo | Relacionamento identificador com linha contínua (o não identificador é tracejado) | Composição (losango preenchido na ponta) | Retângulo duplo |

Por exemplo, a regra "um cliente possui vários projetos" é desenhada em Chen com um losango e as letras 1 e N, no Pé de Galinha com tracinhos de um lado e um "pé" do outro, e na UML escrevendo 1 e 0..*.

## Q3. Diagrama ER

```mermaid
erDiagram
    CLIENTE ||--o{ PROJETO : possui
    PROJETO ||--o{ TAREFA : contem
    PROJETO ||--o{ RELEASE : recebe
    FUNCIONARIO }|--|| SQUAD : compoe
    SQUAD ||--o{ TAREFA : resolve
    SQUAD ||--o{ SPRINT : organiza
    SQUAD ||--o{ RELEASE : planeja
    SPRINT |o--o{ TAREFA : inclui
    RELEASE |o--o{ TAREFA : agrupa
    RELEASE ||--o{ TESTE_VALIDACAO : "passa por"
    FUNCIONARIO ||--o{ TESTE_VALIDACAO : executa

    CLIENTE {
        int codigo PK
        string nome
        string email
    }
    PROJETO {
        int codigo PK
        string nome
        date data_inicio
    }
    SQUAD {
        int codigo PK
        string nome
    }
    FUNCIONARIO {
        int codigo PK
        string nome
        string email
        string papel
    }
    TAREFA {
        int codigo PK
        string descricao
        string prioridade
        string situacao
        float estimativa_horas
    }
    SPRINT {
        int codigo PK
        int numero
        date data_inicio
        date data_fim
    }
    RELEASE {
        int codigo PK
        string versao
        date data_prevista
    }
    TESTE_VALIDACAO {
        int codigo PK
        string descricao
        date data_execucao
        string resultado
    }
```

Decisões do modelo:

- Para não ter redundância, a tarefa não guarda o cliente, já que dá para descobrir o cliente pelo projeto da tarefa. Do mesmo jeito, a release fica ligada ao projeto, e por ele se chega ao cliente.
- Uma tarefa pode estar em nenhuma ou em uma sprint (|o), porque ela pode estar esperando no backlog. A mesma ideia vale para a release.
- Cada funcionário faz parte de uma squad, e cada squad tem pelo menos um funcionário (}|--||).
- O papel do funcionário é um atributo que só aceita: desenvolvedor, testador, líder técnico, supervisor ou gerente de produto.
- O modelo está no nível conceitual, então não tem chaves estrangeiras. Elas aparecem no mapeamento para o modelo relacional (Q4).

## Q4. Mapeamento para o Modelo Relacional

Para fazer o mapeamento, cada entidade do diagrama virou uma relação (tabela), e o identificador virou a chave primária. Nos relacionamentos 1:N, a chave estrangeira foi colocada no lado N. Quando o relacionamento é opcional, a chave estrangeira pode ficar vazia (nula).

Legenda: **PK** = chave primária, **FK** = chave estrangeira.

- CLIENTE (codigo, nome, email)
  - PK: codigo

- PROJETO (codigo, nome, data_inicio, codigo_cliente)
  - PK: codigo
  - FK: codigo_cliente → CLIENTE(codigo)

- SQUAD (codigo, nome)
  - PK: codigo

- FUNCIONARIO (codigo, nome, email, papel, codigo_squad)
  - PK: codigo
  - FK: codigo_squad → SQUAD(codigo)

- SPRINT (codigo, numero, data_inicio, data_fim, codigo_squad)
  - PK: codigo
  - FK: codigo_squad → SQUAD(codigo)

- RELEASE (codigo, versao, data_prevista, codigo_projeto, codigo_squad)
  - PK: codigo
  - FK: codigo_projeto → PROJETO(codigo)
  - FK: codigo_squad → SQUAD(codigo)

- TAREFA (codigo, descricao, prioridade, situacao, estimativa_horas, codigo_projeto, codigo_squad, codigo_sprint, codigo_release)
  - PK: codigo
  - FK: codigo_projeto → PROJETO(codigo)
  - FK: codigo_squad → SQUAD(codigo)
  - FK: codigo_sprint → SPRINT(codigo), pode ser nula, já que a tarefa pode estar no backlog
  - FK: codigo_release → RELEASE(codigo), pode ser nula, já que a tarefa pode ainda não estar em nenhuma release

- TESTE_VALIDACAO (codigo, descricao, data_execucao, resultado, codigo_release, codigo_funcionario)
  - PK: codigo
  - FK: codigo_release → RELEASE(codigo)
  - FK: codigo_funcionario → FUNCIONARIO(codigo)

## Q5. Restrições de integridade referencial

As restrições de integridade referencial garantem que toda chave estrangeira aponte para um registro que realmente existe no banco de dados. Por exemplo, se um projeto guarda o código de um cliente, esse cliente precisa estar cadastrado. Isso evita que uma tabela guarde o código de algo que não existe ou que foi apagado. No esquema projetado, as restrições são:

Ao cadastrar ou alterar:

- Um projeto só pode ser cadastrado com o código de um cliente que já existe.
- Um funcionário só pode ser cadastrado com o código de uma squad que já existe.
- Uma sprint só pode ser cadastrada com o código de uma squad que já existe.
- Uma release só pode ser cadastrada com o código de um projeto e de uma squad que já existem.
- Uma tarefa só pode ser cadastrada com o código de um projeto e de uma squad que já existem.
- Se uma tarefa estiver em uma sprint ou em uma release, o código dessa sprint ou release precisa existir. Se a tarefa ainda não estiver em nenhuma, esses campos podem ficar vazios.
- Um teste de validação só pode ser cadastrado com o código de uma release e de um funcionário que já existem.

Ao excluir:

- Um cliente não pode ser excluído enquanto tiver projetos cadastrados com o código dele, já que esses projetos ficariam apontando para um cliente que não existe mais.
- Um projeto não pode ser excluído enquanto tiver tarefas ou releases ligadas a ele.
- Uma squad não pode ser excluída enquanto tiver funcionários, tarefas, sprints ou releases ligadas a ela.
- Uma release não pode ser excluída enquanto tiver testes de validação ligados a ela.
- Se uma sprint for excluída, as tarefas dela não são apagadas. O campo da sprint nessas tarefas fica vazio, e elas ficam sem sprint até serem colocadas em outra.

Outras regras do negócio:

- Toda squad deve ter um, e apenas um, líder técnico.
- Uma tarefa só pode entrar em uma sprint da mesma squad que resolve a tarefa, e em uma release do mesmo projeto da tarefa.
- O funcionário que executa um teste de validação deve ter o papel de testador.

## Git e GitHub: branches, pull request, merge, rebase e conflitos