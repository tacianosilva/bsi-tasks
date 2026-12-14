# Tarefa 02 — MER e Projeto de Banco de Dados Relacional

- **Disciplina:** DCT2201 — Banco de Dados (2026.2)
- **Discente:** Wallison Valdemiro Silvino Dias
- **GitHub:** `wallisonvsdias`
- **E-mail:** `wallison.dias.ufrn@ufrn.edu.br`

---

## Fundamentos de Controle de Versão (Git e GitHub)

### Branches
São ramificações independentes da linha de desenvolvimento de um repositório. Ao criar uma branch a partir da `main`, o desenvolvedor isola novas funcionalidades, correções ou respostas de tarefas sem afetar o código estável principal, permitindo trabalho paralelo seguro entre várias pessoas.

### Pull Request (Merge Request)
É uma solicitação formal feita em plataformas como GitHub (Pull Request) ou GitLab (Merge Request) para que alterações de uma branch — local ou de um *fork* — sejam revisadas e integradas à branch de destino (por exemplo, `main` do repositório original). Ele centraliza revisão de código, comentários, histórico de commits e verificações automáticas antes da integração.

### Merge
Operação do Git que integra o histórico de duas branches. Quando há alterações divergentes, o Git cria um novo *merge commit* unindo as duas linhas de histórico e preservando exatamente o momento em que os ramos caminharam em paralelo e voltaram a se juntar.

### Rebase
Operação que move ou reaplica os commits de uma branch sobre a ponta mais recente de outra branch. Em vez de criar um *merge commit*, o `git rebase` reescreve os commits sobre a nova base, produzindo um histórico linear e mais limpo (devendo ser evitado em branches públicas já compartilhadas com outras pessoas).

### Conflitos
Ocorrem durante um `merge`, `rebase` ou `cherry-pick` quando duas branches modificam as mesmas linhas de um mesmo arquivo de maneiras incompatíveis (ou quando uma modifica um arquivo que a outra removeu). O Git interrompe a operação e marca os trechos conflitantes com delimitadores (`<<<<<<<`, `=======`, `>>>>>>>`) para que a pessoa desenvolvedora decida manualmente qual versão manter antes de concluir o commit.

---

## Q1. Os Três Elementos Básicos de um Modelo Entidade-Relacionamento (MER)

O Modelo Entidade-Relacionamento (MER), proposto por Peter Chen, descreve a estrutura conceitual de um banco de dados independentemente de implementação em um SGBD específico, apoiando-se em três elementos fundamentais:

### 1. Entidades
Representam objetos, pessoas, lugares, eventos ou conceitos do mundo real (minimundo) com existência própria e relevância para o sistema, sobre os quais se deseja armazenar dados.
- **Conjunto de entidades (tipo entidade):** agrupamento de entidades que compartilham a mesma estrutura de propriedades (ex.: `CLIENTE`, `FUNCIONARIO`, `TAREFA`).
- **Entidade forte (regular):** possui existência independente e um atributo (ou conjunto de atributos) identificador próprio capaz de distinguir unicamente cada instância.
- **Entidade fraca (subordinada):** não possui chave própria suficiente para identificação global e depende existencialmente de uma entidade proprietária (ex.: `PARCELA` identificada pelo número sequencial dentro de um `EMPRESTIMO`).

### 2. Atributos
São as propriedades ou características que descrevem cada entidade ou relacionamento. Classificam-se em:
- **Simples (atômico) vs. Composto:** simples não se subdivide (ex.: `cpf`, `estimativa_horas`); composto pode ser decomposto em subpartes com significado próprio (ex.: `endereco` dividido em `rua`, `numero`, `bairro` e `cep`).
- **Monovalorado vs. Multivalorado:** monovalorado aceita um único valor por instância (ex.: `nome`); multivalorado aceita zero, um ou vários valores simultâneos para a mesma instância (ex.: `telefones` ou `emails` de um cliente).
- **Armazenado vs. Derivado:** armazenado é gravado diretamente (ex.: `data_nascimento`); derivado é calculado a partir de outro dado (ex.: `idade` obtida da `data_nascimento`).
- **Identificador (chave):** atributo ou combinação mínima de atributos que identifica unicamente cada instância de uma entidade (ex.: `codigo` de um funcionário).

### 3. Relacionamentos
Representam associações semânticas significativas entre duas ou mais entidades (ou entre instâncias da mesma entidade, no caso de autorrelacionamento). Possuem propriedades estruturais importantes:
- **Grau:** número de entidades participantes — binário (grau 2, o mais comum), unário/recursivo (grau 1) ou ternário (grau 3).
- **Cardinalidade máxima (razão de cardinalidade):** define quantas instâncias de uma entidade podem se associar a uma instância da outra (`1:1`, `1:N` ou `N:M`).
- **Participação (cardinalidade mínima):** indica se a participação no relacionamento é **obrigatória/total** (mínimo `1`) ou **opcional/parcial** (mínimo `0`).
- **Atributos do relacionamento:** propriedades que pertencem à associação em si, e não isoladamente a uma das entidades envolvidas (ex.: `data_alocacao` em um relacionamento `N:M` entre funcionário e projeto).

---

## Q2. Notações para Diagramas Entidade-Relacionamento (DER)

Embora os conceitos do MER sejam os mesmos, existem diversas notações gráficas consolidadas na literatura e nas ferramentas CASE. A tabela abaixo compara exemplos equivalentes para os principais conceitos:

| Conceito | Notação de Peter Chen (1976) | Notação Pé de Galinha / Crow's Foot (Martin) | Notação Min-Max / Heuser / ISO | Notação UML (Diagrama de Classes conceituais) |
| :--- | :--- | :--- | :--- | :--- |
| **Entidade Forte** | Retângulo de borda simples (`CLIENTE`) | Retângulo dividido (nome no topo, atributos dentro) | Retângulo simples com o nome da entidade | Classe (retângulo com nome no compartimento superior) |
| **Entidade Fraca / Subordinada** | Retângulo de borda dupla | Retângulo de cantos arredondados ou com linha identificadora contínua | Retângulo com sublinhado/indicador ou dependência via relacionamento identificador `(1,1)` | Associação de composição (losango preto preenchido na entidade forte) |
| **Relacionamento** | Losango ligando os retângulos das entidades | Linha direta com verbo descritivo junto à aresta | Losango (ou quadrado pequeno no centro da linha) | Linha de associação com nome e seta de leitura |
| **Cardinalidade 1:1** | `1` em ambos os lados do losango | Traço duplo (`\|\|`) ou traço simples + círculo (`\|o`) | Pares `(0,1)` ou `(1,1)` nos dois extremos | Multiplicidade `1` ou `0..1` nas extremidades |
| **Cardinalidade 1:N** | `1` de um lado e `N` do outro | Traço (`\|`) no lado 1 e "pé de galinha" (`<`) no lado N | `(1,1)` / `(0,1)` de um lado e `(0,n)` / `(1,n)` do outro | `1` (ou `0..1`) de um lado e `*` (ou `1..*`) do outro |
| **Cardinalidade N:M** | `N` de um lado e `M` do outro | "Pé de galinha" (`<`) em ambas as extremidades | `(0,n)` ou `(1,n)` em ambos os lados | `*` (ou `0..*` / `1..*`) em ambos os lados |
| **Atributo Chave (Identificador)** | Elipse ligada à entidade com texto **sublinhado** | Prefixo `PK` ou ícone de chave dentro da caixa da entidade | Bolinha preenchida (`●`) ligada à entidade | Estereótipo `<<PK>>` ou anotação `{id}` |
| **Atributo Multivalorado** | Elipse de borda dupla | Não possui símbolo gráfico nativo padrão (em geral modelado como entidade auxiliar) | Par `(min, max)` junto à bolinha do atributo, ex.: `(1,n)` | Multiplicidade no atributo, ex.: `email[1..*]: string` |
| **Atributo Composto** | Elipse ligada a elipses menores componentes | Lista indentada dentro da caixa ou desmembrada em colunas | Árvore de atributos ligados ao atributo pai | Tipo estruturado (DataType) ou atributos agrupados |
| **Atributo Derivado** | Elipse com borda tracejada | Prefixado com `/` ou anotação textual | Bolinha tracejada ou anotação `/` | Barra antes do nome (`/idade`) |

> **Observação sobre o Mermaid.js:** o bloco `erDiagram` do Mermaid adota uma variação da notação **Crow's Foot (Pé de Galinha)** combinando cardinalidade mínima e máxima em cada ponta da aresta (`||` exatamente um, `|o` zero ou um, `|{` um ou mais, `o{` zero ou mais).

---

## Q3. Diagrama ER Conceitual — Empresa de Desenvolvimento de Software

Em conformidade com o enunciado, o diagrama abaixo está modelado em **nível conceitual** usando **Mermaid.js**, contendo entidades, atributos, identificadores (`PK`), relacionamentos e restrições de cardinalidade — **sem chaves estrangeiras** e sem redundância de dados.

```mermaid
erDiagram
    CLIENTE {
        int codigo PK
        string nome
        string email_contato
    }

    PROJETO {
        int codigo PK
        string nome
        string descricao
        date data_inicio
        date data_fim_prevista
        string status
    }

    SQUAD {
        int codigo PK
        string nome
        string descricao
    }

    FUNCIONARIO {
        int codigo PK
        string nome
        string email
        string papel
    }

    SPRINT {
        int codigo PK
        string nome
        date data_inicio
        date data_fim
        string objetivo
    }

    TAREFA {
        int codigo PK
        string descricao
        string prioridade
        string situacao
        decimal estimativa_horas
    }

    RELEASE {
        int codigo PK
        string versao
        date data_planejada
        date data_publicacao
        string status
    }

    TESTE_VALIDACAO {
        int codigo PK
        string descricao
        date data_execucao
        string resultado
        string observacoes
    }

    CLIENTE ||--o{ PROJETO : "contrata"
    PROJETO ||--o{ TAREFA : "possui"
    SQUAD ||--|{ FUNCIONARIO : "formada_por"
    FUNCIONARIO ||--o| SQUAD : "lidera_tecnicamente"
    SQUAD ||--o{ TAREFA : "resolve"
    SQUAD ||--o{ SPRINT : "executa"
    SPRINT |o--o{ TAREFA : "organiza"
    SQUAD ||--o{ RELEASE : "planeja"
    PROJETO ||--o{ RELEASE : "recebe"
    RELEASE |o--|{ TAREFA : "agrupa"
    RELEASE ||--|{ TESTE_VALIDACAO : "passa_por"
    FUNCIONARIO ||--o{ TESTE_VALIDACAO : "executa"
```

### Decisões de Modelagem (ausência de redundância)
1. **Vínculo com o cliente sem duplicação:** `TAREFA` e `RELEASE` associam-se diretamente a `PROJETO`, e `PROJETO` associa-se a `CLIENTE`. Desse modo, sabe-se exatamente a qual cliente cada tarefa ou release pertence por transitividade, evitando repetir atributos de cliente ou criar arestas redundantes entre `CLIENTE` e `TAREFA`.
2. **Papel e liderança técnica:** o atributo `papel` em `FUNCIONARIO` identifica sua função (`desenvolvedor`, `testador`, `líder técnico`, `supervisor` ou `gerente de produto`), enquanto o relacionamento dedicado `FUNCIONARIO ||--o| SQUAD : "lidera_tecnicamente"` garante conceitualmente que toda squad possua exatamente um líder técnico responsável.
3. **Iterações e entregas:** `TAREFA` pode ainda estar no *backlog* (sem `SPRINT` ou sem `RELEASE` atribuída, daí o mínimo `0` no lado de `SPRINT` e `RELEASE`), mas uma `RELEASE` agrupa pelo menos uma `TAREFA` (`|{`) e passa por pelo menos um `TESTE_VALIDACAO` (`|{`), executado por um `FUNCIONARIO`.

---

## Q4. Mapeamento para o Modelo Relacional

Aplicando as regras de transformação do MER para o Modelo Relacional (conversão de entidades em relações, mapeamento de relacionamentos `1:N` por propagação de chave estrangeira para o lado `N`, e tratamento de `1:1` na entidade `SQUAD` que tem participação obrigatória), obtém-se o seguinte esquema relacional:

### Representação Textual das Relações
- **CLIENTE** (<u>`codigo`</u>, `nome`, `email_contato`)
- **PROJETO** (<u>`codigo`</u>, `nome`, `descricao`, `data_inicio`, `data_fim_prevista`, `status`, *`cliente_codigo`*)
- **SQUAD** (<u>`codigo`</u>, `nome`, `descricao`, *`lider_tecnico_codigo`*)
- **FUNCIONARIO** (<u>`codigo`</u>, `nome`, `email`, `papel`, *`squad_codigo`*)
- **SPRINT** (<u>`codigo`</u>, `nome`, `data_inicio`, `data_fim`, `objetivo`, *`squad_codigo`*)
- **RELEASE** (<u>`codigo`</u>, `versao`, `data_planejada`, `data_publicacao`, `status`, *`squad_codigo`*, *`projeto_codigo`*)
- **TAREFA** (<u>`codigo`</u>, `descricao`, `prioridade`, `situacao`, `estimativa_horas`, *`projeto_codigo`*, *`squad_codigo`*, *`sprint_codigo`*, *`release_codigo`*)
- **TESTE_VALIDACAO** (<u>`codigo`</u>, `descricao`, `data_execucao`, `resultado`, `observacoes`, *`release_codigo`*, *`funcionario_codigo`*)

### Detalhamento de Tabelas, Chaves Primárias (PK) e Chaves Estrangeiras (FK)

| Relação (Tabela) | Atributos | Chave Primária (PK) | Chaves Estrangeiras (FK) e Referências |
| :--- | :--- | :--- | :--- |
| `CLIENTE` | `codigo`, `nome`, `email_contato` | `codigo` | — |
| `PROJETO` | `codigo`, `nome`, `descricao`, `data_inicio`, `data_fim_prevista`, `status`, `cliente_codigo` | `codigo` | `cliente_codigo` $\rightarrow$ `CLIENTE(codigo)` |
| `SQUAD` | `codigo`, `nome`, `descricao`, `lider_tecnico_codigo` | `codigo` | `lider_tecnico_codigo` $\rightarrow$ `FUNCIONARIO(codigo)` *(UNIQUE, NOT NULL)* |
| `FUNCIONARIO` | `codigo`, `nome`, `email`, `papel`, `squad_codigo` | `codigo` | `squad_codigo` $\rightarrow$ `SQUAD(codigo)` *(NOT NULL)* |
| `SPRINT` | `codigo`, `nome`, `data_inicio`, `data_fim`, `objetivo`, `squad_codigo` | `codigo` | `squad_codigo` $\rightarrow$ `SQUAD(codigo)` *(NOT NULL)* |
| `RELEASE` | `codigo`, `versao`, `data_planejada`, `data_publicacao`, `status`, `squad_codigo`, `projeto_codigo` | `codigo` | `squad_codigo` $\rightarrow$ `SQUAD(codigo)` *(NOT NULL)*<br>`projeto_codigo` $\rightarrow$ `PROJETO(codigo)` *(NOT NULL)* |
| `TAREFA` | `codigo`, `descricao`, `prioridade`, `situacao`, `estimativa_horas`, `projeto_codigo`, `squad_codigo`, `sprint_codigo`, `release_codigo` | `codigo` | `projeto_codigo` $\rightarrow$ `PROJETO(codigo)` *(NOT NULL)*<br>`squad_codigo` $\rightarrow$ `SQUAD(codigo)` *(NOT NULL)*<br>`sprint_codigo` $\rightarrow$ `SPRINT(codigo)` *(NULL permitido — backlog)*<br>`release_codigo` $\rightarrow$ `RELEASE(codigo)` *(NULL permitido antes de empacotar)* |
| `TESTE_VALIDACAO` | `codigo`, `descricao`, `data_execucao`, `resultado`, `observacoes`, `release_codigo`, `funcionario_codigo` | `codigo` | `release_codigo` $\rightarrow$ `RELEASE(codigo)` *(NOT NULL)*<br>`funcionario_codigo` $\rightarrow$ `FUNCIONARIO(codigo)` *(NOT NULL)* |

> **Nota técnica de implementação:** Como `SQUAD.lider_tecnico_codigo` referencia `FUNCIONARIO(codigo)` e `FUNCIONARIO.squad_codigo` referencia `SQUAD(codigo)` (dependência mútua obrigatória), a inserção inicial de uma nova squad e do seu primeiro funcionário deve ocorrer dentro de uma **transação atômica** com verificação de chave estrangeira postergada (*deferred constraint*, `DEFERRABLE INITIALLY DEFERRED` no PostgreSQL ou equivalente em transação controlada).

---

## Q5. Restrições de Integridade Referencial e Regras de Negócio

As seguintes restrições devem ser garantidas no esquema projetado para preservar a consistência dos dados:

1. **Vínculo de Projeto a Cliente:** Todo `PROJETO` só pode existir vinculado a um `CLIENTE` previamente cadastrado (`PROJETO.cliente_codigo` referencia `CLIENTE.codigo` e não pode ser nulo). Um cliente com projetos associados não deve ser excluído sem tratamento prévio.
2. **Alocação Obrigatória de Funcionário em Squad:** Todo `FUNCIONARIO` deve estar alocado a exatamente uma `SQUAD` existente (`FUNCIONARIO.squad_codigo` referencia `SQUAD.codigo` e é obrigatório).
3. **Líder Técnico Único por Squad:** Toda `SQUAD` deve possuir exatamente um líder técnico válido cadastrado na tabela `FUNCIONARIO` (`SQUAD.lider_tecnico_codigo` referencia `FUNCIONARIO.codigo`, é obrigatório e único entre as squads), cujo atributo `papel` seja `'líder técnico'` e que pertença à própria squad que lidera.
4. **Domínio do Papel do Funcionário:** O atributo `FUNCIONARIO.papel` só pode assumir um dos cinco valores permitidos: `desenvolvedor`, `testador`, `líder técnico`, `supervisor` ou `gerente de produto`.
5. **Vínculo de Sprint à Squad:** Toda `SPRINT` só pode ser criada associada a uma `SQUAD` existente (`SPRINT.squad_codigo` referencia `SQUAD.codigo`).
6. **Vínculo de Tarefa a Projeto e Squad:** Uma `TAREFA` só pode existir vinculada a um `PROJETO` existente (`TAREFA.projeto_codigo`) e sob responsabilidade de uma `SQUAD` existente (`TAREFA.squad_codigo`).
7. **Consistência Opcional entre Tarefa, Sprint e Release:** Caso uma `TAREFA` seja alocada a uma `SPRINT` (`sprint_codigo` não nulo), essa sprint deve existir e pertencer à mesma `SQUAD` responsável pela tarefa. Da mesma forma, caso uma `TAREFA` seja incluída em uma `RELEASE` (`release_codigo` não nulo), essa release deve existir e pertencer ao mesmo `PROJETO` e à mesma `SQUAD` da tarefa.
8. **Vínculo de Release a Squad e Projeto:** Toda `RELEASE` só pode ser planejada por uma `SQUAD` existente (`RELEASE.squad_codigo`) para um `PROJETO` existente (`RELEASE.projeto_codigo`), devendo agrupar ao menos uma `TAREFA` na fase de fechamento da entrega.
9. **Vínculo de Teste de Validação a Release e Funcionário:** Todo `TESTE_VALIDACAO` só pode existir associado a uma `RELEASE` existente (`TESTE_VALIDACAO.release_codigo`) e deve registrar um `FUNCIONARIO` existente como executor (`TESTE_VALIDACAO.funcionario_codigo`). Uma release não deve ser marcada como validada/publicada sem possuir pelo menos um teste de validação registrado com resultado aprovado.
