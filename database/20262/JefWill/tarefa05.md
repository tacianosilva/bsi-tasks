# Tarefa 05 — Acesso a Dados: Driver Direto (`mysql2`) e Mapeamento Objeto-Relacional (`TypeORM`)

## 1. Identificação Completa

- **Nome completo:** Jefferson Willame Sena de Medeiros
- **Matrícula:** 20250038504
- **Disciplina:** DCT2201 — Banco de Dados (T01 — 2026.2) — CERES/UFRN
- **Usuário do GitHub:** [JefWill](https://github.com/JefWill)
- **Repositório pessoal público:** [dct2201-banco-de-dados/tarefa05](https://github.com/JefWill/dct2201-banco-de-dados/tree/main/tarefa05)
- **Issue de referência:** [#641](https://github.com/tacianosilva/bsi-tasks/issues/641)

---

## 2. Resumo Conceitual

### 2.1. *Object-Relational Impedance Mismatch*
A **incompatibilidade de impedância objeto-relacional** (*Object-Relational Impedance Mismatch*) refere-se às diferenças estruturais e conceituais entre o paradigma orientado a objetos (usado na maior parte das linguagens de aplicação, como TypeScript, Java, Python e C#) e o modelo relacional dos SGBDs (baseado em tabelas, tuplas, chaves primárias/estrangeiras e junções). Enquanto objetos encapsulam estado e comportamento, navegam por referências em memória e suportam herança e coleções, o modelo relacional armazena dados normalizados em linhas e colunas sem ponteiros diretos.

O **ORM (Object-Relational Mapping)** busca resolver esse problema criando uma camada intermediária que mapeia classes para tabelas, instâncias para registros e associações entre objetos para chaves estrangeiras, reduzindo o código repetitivo (*boilerplate*) de conversão manual entre linhas SQL e objetos de domínio.

### 2.2. Driver Direto vs. Framework ORM
- **Driver direto (`mysql2/promise`):** fornece comunicação de baixo nível com o SGBD utilizando SQL explícito escrito pelo desenvolvedor. Oferece controle total sobre planos de execução, *joins*, índices e consultas específicas do banco, além de menor sobrecarga (*overhead*). Em contrapartida, exige que a aplicação monte manualmente as instruções SQL, trate transações e converta os resultados (`RowDataPacket`) para tipos da linguagem.
- **Framework ORM (`TypeORM`):** abstrai a escrita repetitiva de CRUD e o mapeamento de relacionamentos por meio de metadados declarativos (decoradores nas entidades). Gera consultas SQL automaticamente, facilita a manutenção quando o esquema evolui e oferece recursos como carregamento antecipado (*Eager Loading*) e registro de consultas (*logging*), ao custo de maior abstração e necessidade de atenção ao SQL gerado.

### 2.3. Padrão Arquitetural Adotado: *Data Mapper*
Neste trabalho foi adotado o padrão **Data Mapper** com o **TypeORM** (embora o TypeORM também suporte *Active Record* via `BaseEntity`). No padrão *Data Mapper*, as entidades (`Autor` e `Livro`) são classes simples de domínio que apenas descrevem atributos e relacionamentos por meio de decoradores, sem conter lógica de persistência em si. Toda a comunicação com o banco é delegada a repositórios separados (`AppDataSource.getRepository(Autor)` e `AppDataSource.getRepository(Livro)`).

**Justificativa:** o *Data Mapper* promove maior separação de responsabilidades, facilita testes unitários das entidades sem depender diretamente da conexão com o SGBD e mantém o código mais aderente a arquiteturas em camadas.

---

## 3. Códigos Desenvolvidos

Todos os arquivos estão versionados no repositório pessoal em [`tarefa05/`](https://github.com/JefWill/dct2201-banco-de-dados/tree/main/tarefa05), reutilizando o banco `biblioteca` e o usuário `app_biblioteca` criados na [Tarefa 03](https://github.com/JefWill/dct2201-banco-de-dados/tree/main/tarefa03).

### 3.1. Parte A — Acesso Direto com Driver (`mysql2`)

Arquivo: [`tarefa05/src/acesso_direto.ts`](https://github.com/JefWill/dct2201-banco-de-dados/blob/main/tarefa05/src/acesso_direto.ts)

```ts
const sqlInsertAutor =
  'INSERT INTO autores (nome, pais, ano_nascimento) VALUES (?, ?, ?)';
const [autorResult] = await connection.execute<ResultSetHeader>(sqlInsertAutor, [
  'Ariano Suassuna',
  'Brasil',
  1927,
]);
const novoAutorId = autorResult.insertId;

const sqlInsertLivro =
  'INSERT INTO livros (titulo, ano_publicacao, preco, autor_id) VALUES (?, ?, ?, ?)';
const [livroResult] = await connection.execute<ResultSetHeader>(sqlInsertLivro, [
  'Auto da Compadecida',
  1955,
  42.0,
  novoAutorId,
]);

await connection.commit();

const sqlJoin = `
  SELECT l.id, l.titulo, l.ano_publicacao, l.preco, a.nome AS autor, a.pais
  FROM livros l
  INNER JOIN autores a ON l.autor_id = a.id
  ORDER BY l.id DESC
  LIMIT 10
`;
const [rows] = await connection.execute<LivroComAutorRow[]>(sqlJoin);
```

### 3.2. Parte B — Mapeamento com Framework ORM (`TypeORM`)

Entidade `Autor` ([`tarefa05/src/entities/Autor.ts`](https://github.com/JefWill/dct2201-banco-de-dados/blob/main/tarefa05/src/entities/Autor.ts)):

```ts
@Entity('autores')
export class Autor {
  @PrimaryGeneratedColumn()
  id!: number;

  @Column({ type: 'varchar', length: 100, nullable: false })
  nome!: string;

  @Column({ type: 'varchar', length: 50, nullable: true })
  pais!: string | null;

  @Column({ type: 'int', nullable: true })
  ano_nascimento!: number | null;

  @OneToMany(() => Livro, (livro) => livro.autor)
  livros!: Livro[];
}
```

Entidade `Livro` ([`tarefa05/src/entities/Livro.ts`](https://github.com/JefWill/dct2201-banco-de-dados/blob/main/tarefa05/src/entities/Livro.ts)):

```ts
@Entity('livros')
export class Livro {
  @PrimaryGeneratedColumn()
  id!: number;

  @Column({ type: 'varchar', length: 150, nullable: false })
  titulo!: string;

  @Column({ type: 'int', nullable: true })
  ano_publicacao!: number | null;

  @Column({ type: 'decimal', precision: 10, scale: 2, nullable: true })
  preco!: string | null;

  @Column({ type: 'int', nullable: true })
  autor_id!: number | null;

  @ManyToOne(() => Autor, (autor) => autor.livros, { nullable: true })
  @JoinColumn({ name: 'autor_id' })
  autor!: Autor;
}
```

Configuração do `DataSource` com log de SQL habilitado ([`tarefa05/src/data-source.ts`](https://github.com/JefWill/dct2201-banco-de-dados/blob/main/tarefa05/src/data-source.ts)):

```ts
export const AppDataSource = new DataSource({
  type: 'mariadb',
  host: process.env.DB_HOST ?? 'localhost',
  port: Number(process.env.DB_PORT ?? 3306),
  username: process.env.DB_USER ?? 'app_biblioteca',
  password: process.env.DB_PASS ?? 'AppBib2026!',
  database: process.env.DB_NAME ?? 'biblioteca',
  entities: [Autor, Livro],
  synchronize: false,
  logging: true,
});
```

Script de execução ORM ([`tarefa05/src/com_orm.ts`](https://github.com/JefWill/dct2201-banco-de-dados/blob/main/tarefa05/src/com_orm.ts)):

```ts
const novoAutor = autorRepo.create({
  nome: 'Graciliano Ramos',
  pais: 'Brasil',
  ano_nascimento: 1892,
});
const autorSalvo = await autorRepo.save(novoAutor);

const novoLivro = livroRepo.create({
  titulo: 'Vidas Secas',
  ano_publicacao: 1938,
  preco: '38.50',
  autor: autorSalvo,
});
const livroSalvo = await livroRepo.save(novoLivro);

const livrosComAutores = await livroRepo.find({
  relations: { autor: true },
  order: { id: 'DESC' },
  take: 10,
});
```

---

## 4. Análise Comparativa

### 4.1. SQL Manual (Parte A) vs. SQL Gerado pelo ORM (Parte B)

- **Parte A (`mysql2/promise`):** o SQL é escrito manualmente de forma direta e concisa, com placeholders `?` (*prepared statements*) garantindo proteção contra *SQL Injection*:
  ```sql
  SELECT l.id, l.titulo, l.ano_publicacao, l.preco, a.nome AS autor, a.pais
  FROM livros l
  INNER JOIN autores a ON l.autor_id = a.id
  ORDER BY l.id DESC
  LIMIT 10
  ```
- **Parte B (`TypeORM` com `logging: true`):** ao executar `livroRepo.save(...)` e `livroRepo.find({ relations: { autor: true }, order: { id: 'DESC' }, take: 10 })` contra o contêiner MariaDB 11 (`lab-mariadb`), o TypeORM registrou os seguintes comandos SQL reais no console:
  ```sql
  query: SELECT version()
  query: START TRANSACTION
  query: INSERT INTO `autores`(`id`, `nome`, `pais`, `ano_nascimento`) VALUES (DEFAULT, ?, ?, ?) RETURNING `id` -- PARAMETERS: ["Graciliano Ramos","Brasil",1892]
  query: COMMIT
  query: START TRANSACTION
  query: INSERT INTO `livros`(`id`, `titulo`, `ano_publicacao`, `preco`, `autor_id`) VALUES (DEFAULT, ?, ?, ?, ?) RETURNING `id` -- PARAMETERS: ["Vidas Secas",1938,"38.50",16]
  query: COMMIT

  -- Consulta com Eager Loading (relations: { autor: true } + take: 10):
  query: SELECT DISTINCT `distinctAlias`.`Livro_id` AS `ids_Livro_id`, `distinctAlias`.`Livro_id` FROM (SELECT `Livro`.`id` AS `Livro_id`, ... FROM `livros` `Livro` LEFT JOIN `autores` `Livro__Livro_autor` ON `Livro__Livro_autor`.`id`=`Livro`.`autor_id`) `distinctAlias` ORDER BY `distinctAlias`.`Livro_id` DESC, `Livro_id` ASC LIMIT 10
  query: SELECT `Livro`.`id` AS `Livro_id`, `Livro`.`titulo` AS `Livro_titulo`, `Livro`.`ano_publicacao` AS `Livro_ano_publicacao`, `Livro`.`preco` AS `Livro_preco`, `Livro`.`autor_id` AS `Livro_autor_id`, `Livro__Livro_autor`.`id` AS `Livro__Livro_autor_id`, `Livro__Livro_autor`.`nome` AS `Livro__Livro_autor_nome`, `Livro__Livro_autor`.`pais` AS `Livro__Livro_autor_pais`, `Livro__Livro_autor`.`ano_nascimento` AS `Livro__Livro_autor_ano_nascimento` FROM `livros` `Livro` LEFT JOIN `autores` `Livro__Livro_autor` ON `Livro__Livro_autor`.`id`=`Livro`.`autor_id` WHERE `Livro`.`id` IN (37, 36, 35, 34, 33, 32, 31, 30, 29, 28) ORDER BY `Livro`.`id` DESC
  ```

Observa-se que, enquanto na Parte A o `INNER JOIN` com `LIMIT 10` foi expresso em uma única instrução enxuta e direta, o TypeORM adicionou uma consulta inicial `SELECT version()` para detectar recursos do MariaDB 11 (como `INSERT ... RETURNING id`), envolveu cada `save()` em sua própria transação e, ao combinar `relations` com `take: 10`, dividiu a leitura em duas consultas (`SELECT DISTINCT` dos IDs paginados + `SELECT ... LEFT JOIN ... WHERE id IN (...)`) para garantir paginação consistente sem cortar registros quando há múltiplos relacionamentos.

### 4.2. Evidências de Execução (MariaDB 11 / `lab-mariadb`)

- **Parte A (`npm run parte-a`):**
  ```text
  === PARTE A: ACESSO DIRETO VIA DRIVER (mysql2) ===
  Autor inserido com ID=15: Ariano Suassuna
  Livro inserido com ID=36: Auto da Compadecida (autor_id=15)

  --- Últimos 10 livros (INNER JOIN) ---
  [36] "Auto da Compadecida" (1955) - R$ 42.00 | Autor: Ariano Suassuna (Brasil)
  [35] "Americanah" (2013) - R$ 64.90 | Autor: Chimamanda Ngozi Adichie (Nigéria)
  ...
  ```
- **Parte B (`npm run parte-b`):**
  ```text
  Entidades persistidas via ORM: Autor(id=16, nome="Graciliano Ramos") e Livro(id=37, titulo="Vidas Secas")

  --- Últimos 10 livros carregados via ORM ---
  [37] "Vidas Secas" (1938) - R$ 38.50 | Autor: Graciliano Ramos (Brasil)
  [36] "Auto da Compadecida" (1955) - R$ 42.00 | Autor: Ariano Suassuna (Brasil)
  ...
  ```

### 4.3. Prós e Contras Observados

| Critério | Driver Direto (`mysql2`) | ORM (`TypeORM`) |
|---|---|---|
| **Produtividade** | Exige escrever SQL e mapear resultados manualmente para interfaces TS. | Alta para operações CRUD e relacionamentos, evitando *boilerplate*. |
| **Clareza** | SQL explícito deixa claro exatamente o que é enviado ao SGBD. | Código orientado a objetos mais legível na camada de aplicação. |
| **Curva de aprendizado** | Baixa para quem já domina SQL e DB-API/drivers. | Moderada: exige entender decoradores, ciclo de vida do `DataSource` e carregamento de relações. |
| **Controle sobre a consulta** | Total: escolha exata de `INNER JOIN`, colunas projetadas e índices. | Menor por padrão; `logging: true` é essencial para auditar o SQL gerado e ajustar quando necessário. |

---

## 5. Prevenção do Problema N+1

O **problema N+1** ocorre quando uma consulta inicial busca `N` registros (ex.: `1` `SELECT` para listar `10` livros) e, em seguida, o código acessa o relacionamento `livro.autor` dentro de um laço, disparando `N` consultas adicionais (`SELECT * FROM autores WHERE id = ?`), totalizando `N + 1` idas ao banco.

No script [`com_orm.ts`](https://github.com/JefWill/dct2201-banco-de-dados/blob/main/tarefa05/src/com_orm.ts), esse problema foi evitado utilizando **carregamento antecipado (*Eager Loading*)** explícito na consulta:

```ts
const livrosComAutores = await livroRepo.find({
  relations: { autor: true },
  order: { id: 'DESC' },
  take: 10,
});
```

Ao informar `relations: { autor: true }`, o TypeORM inclui a junção (`JOIN`) com a tabela `autores` na própria consulta de busca dos livros, hidratando `livro.autor` em memória antes mesmo do `for (const livro of livrosComAutores)` ser executado. Assim, toda a listagem com os dados do autor é resolvida sem disparar consultas extras em loop.
