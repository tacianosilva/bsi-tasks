# 1. Identificação e Repositório

**Discente:** Helena Dantas Mariano

**Usuário no GitHub:** [HelenaMariano2025](https://github.com/HelenaMariano2025)

**Repositório pessoal público:** [dct2201-banco-de-dados](https://github.com/HelenaMariano2025/dct2201-banco-de-dados)

**Diretório da implementação:** `tarefa05/`

**Issue:** [#633 - Tarefa 05 - ODBC e ORM](https://github.com/tacianosilva/bsi-tasks/issues/633)

# 2. Objetivo da Atividade

A atividade teve como objetivo comparar duas formas de interação entre uma aplicação Node.js e um banco de dados relacional: o acesso direto utilizando um driver e o acesso por meio de um ORM (Object-Relational Mapping).

Para realizar a comparação, foi utilizado o banco de dados `biblioteca`, composto pelas tabelas `autores` e `livros`, relacionadas por meio de uma associação de um para muitos (1:N). Um autor pode possuir vários livros, enquanto cada livro pode estar associado a um autor.

# 3. Tecnologias Utilizadas

- **Node.js:** ambiente de execução JavaScript.
- **MariaDB:** sistema gerenciador de banco de dados relacional utilizado no ambiente da disciplina.
- **mysql2:** driver utilizado para estabelecer a conexão e executar comandos SQL diretamente.
- **Prisma:** ORM utilizado para mapear as tabelas do banco em modelos JavaScript.
- **dotenv:** biblioteca utilizada para carregar as variáveis de ambiente.
- **Docker:** utilizado para executar o ambiente do banco de dados.

# 4. Parte A — Acesso Direto com Driver

## 4.1. Configuração da conexão

Para realizar o acesso direto, foi utilizada a biblioteca `mysql2/promise`, que permite executar operações assíncronas com o banco de dados.

A configuração da conexão foi centralizada no arquivo `config/conexao.js`. As informações de acesso são obtidas por meio de variáveis de ambiente carregadas com a biblioteca `dotenv`.

Também foi utilizada a criação de um pool de conexões, permitindo o gerenciamento das conexões com o banco de dados.

## 4.2. Inserção de dados com SQL parametrizado

No arquivo `driver-direto/inserir-dados.js`, foi implementada a inserção de um autor e de um livro associado a ele.

Primeiramente, foi executado um comando `INSERT` parametrizado para cadastrar o autor. Em seguida, o identificador gerado pelo banco (`insertId`) foi utilizado na inserção do livro, estabelecendo o relacionamento entre as tabelas.

Os valores foram enviados separadamente da instrução SQL, utilizando parâmetros `?`, evitando a concatenação direta de dados na consulta.

Também foi utilizada uma transação com `beginTransaction()`, `commit()` e `rollback()`, garantindo que as duas inserções fossem tratadas como uma única operação.

**Dados inseridos:**

- Autor: Carolina Maria de Jesus.
- Livro: Quarto de Despejo.
- Ano de publicação: 1960.
- Preço: R$ 45,90.

A execução foi concluída com sucesso, retornando o identificador do autor cadastrado.

## 4.3. Consulta utilizando INNER JOIN

No arquivo `driver-direto/consultar-livros.js`, foi implementada uma consulta utilizando `INNER JOIN` para combinar os dados das tabelas `livros` e `autores`.

A consulta utilizada foi:

```sql
SELECT
    livros.id,
    livros.titulo,
    livros.ano_publicacao,
    livros.preco,
    autores.nome AS autor
FROM livros
INNER JOIN autores
    ON livros.autor_id = autores.id
ORDER BY livros.id;
```

O resultado apresentou os livros acompanhados dos respectivos nomes de seus autores, demonstrando o funcionamento do relacionamento entre as tabelas.

# 5. Parte B — Acesso com ORM utilizando Prisma

## 5.1. Configuração e mapeamento das entidades

Para a segunda abordagem, foi utilizado o Prisma como ORM.

O mapeamento das tabelas foi realizado no arquivo `tarefa05/prisma/schema.prisma`, localizado no diretório `prisma/` da implementação.

Foram definidos dois modelos:

- `Autor`: representa a tabela `autores`.
- `Livro`: representa a tabela `livros`.

O relacionamento 1:N foi configurado utilizando uma lista de livros no modelo `Autor` e uma referência ao autor no modelo `Livro`.

Também foram utilizados os recursos `@map` e `@@map` para relacionar os nomes dos atributos e modelos do Prisma aos nomes das colunas e tabelas existentes no banco de dados.

O Prisma Client foi gerado a partir desse mapeamento e utilizado nas operações da aplicação.

## 5.2. Inserção de dados utilizando o ORM

No arquivo `orm-prisma/inserir-dados.js`, foi implementada a inserção de um autor e de um livro relacionado a ele utilizando os métodos do Prisma Client.

Foi utilizado o método `prisma.autor.create()` com a propriedade `livros` e a operação `create` aninhada, permitindo cadastrar o autor e seu livro relacionado na mesma operação. A opção `include` foi utilizada para retornar também os dados do livro associado ao autor.

**Dados inseridos:**

- Autor: Conceição Evaristo.
- Livro: Olhos d'Água.

A execução foi concluída com sucesso, retornando os dados do autor e do livro cadastrado.

## 5.3. Consulta com Eager Loading

No arquivo `orm-prisma/consultar-livros.js`, foi utilizada a consulta `prisma.autor.findMany()` com a opção `include: { livros: true }`.

Essa configuração permite recuperar os autores e seus respectivos livros antecipadamente, utilizando o recurso conhecido como Eager Loading.

Dessa forma, os livros relacionados são carregados junto à consulta dos autores, evitando a realização de uma consulta individual para cada autor.

## 5.4. Registro das consultas SQL

Para visualizar as consultas SQL executadas pelo Prisma, foi habilitado o registro de eventos no arquivo `orm-prisma/conexao.js`, utilizando:

```javascript
const prisma = new PrismaClient({
    log: ['query', 'info', 'warn', 'error']
});
```

Durante a execução da consulta com Eager Loading, foi possível observar no terminal que o Prisma realizou duas consultas SQL: uma para buscar os autores e outra para recuperar os livros relacionados.

A segunda consulta utilizou a condição `WHERE autor_id IN (...)`, buscando os livros de vários autores em uma única operação.

Esse resultado demonstra que a implementação evitou o problema de N+1 consultas, pois não realizou uma consulta separada para cada autor.

# 6. Comparação entre Driver e ORM

As duas abordagens permitiram realizar operações no mesmo banco de dados, mas apresentaram diferenças na forma de desenvolver e executar as consultas.

| Critério | Driver direto (mysql2) | ORM (Prisma) |
|---|---|---|
| Acesso ao banco | Comandos SQL escritos diretamente | Métodos e modelos do Prisma Client |
| Mapeamento | Manual, utilizando tabelas e colunas | Definido no schema do Prisma |
| Inserção | Comando `INSERT` parametrizado | Método `create()` |
| Consulta relacionada | `INNER JOIN` escrito em SQL | `include` no modelo |
| Controle das consultas | Maior controle direto sobre o SQL | SQL gerado pelo ORM |
| Abstração | Menor | Maior |

No acesso direto, foi necessário escrever explicitamente os comandos SQL e definir os parâmetros utilizados nas consultas. Essa abordagem oferece maior controle sobre as instruções executadas no banco.

Com o Prisma, as operações foram realizadas por meio de métodos associados aos modelos definidos no schema. Isso tornou o código mais abstrato e facilitou a manipulação dos relacionamentos entre as entidades.

A comparação também demonstrou a importância de observar as consultas SQL geradas pelo ORM, especialmente ao utilizar relacionamentos. O Eager Loading permitiu recuperar os dados relacionados sem realizar uma consulta individual para cada autor.

# 7. Conclusão

A atividade permitiu compreender, na prática, as diferenças entre utilizar um driver relacional diretamente e trabalhar com um ORM.

Com o `mysql2`, foi possível executar comandos SQL parametrizados, controlar transações e realizar consultas utilizando `INNER JOIN`. Essa abordagem exige maior conhecimento e escrita manual das instruções SQL, mas oferece controle direto sobre as operações realizadas.

Com o Prisma, foi possível mapear as tabelas em modelos, representar o relacionamento entre autores e livros e realizar operações utilizando métodos do ORM. O recurso de Eager Loading também demonstrou como recuperar dados relacionados evitando o problema de N+1 consultas.

Portanto, as duas abordagens são úteis no desenvolvimento de aplicações que utilizam bancos de dados relacionais. A escolha depende das necessidades do projeto, do nível de controle desejado sobre as consultas e da abstração oferecida pela ferramenta.

A implementação completa, incluindo os códigos-fonte e as instruções de execução, está disponível no [repositório pessoal da atividade](https://github.com/HelenaMariano2025/dct2201-banco-de-dados/tree/tarefa05/driver-direto-orm).
