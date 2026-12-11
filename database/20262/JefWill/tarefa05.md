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
