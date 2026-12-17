# Tarefa 05 - Acesso a Dados: Driver Direto (DB-API) e Mapeamento Objeto-Relacional (ORM)

**Disciplina:** DCT2201 - Banco de Dados (2026.2)
**Issue relacionada:** #643

---

## 1. Identificação

| Campo | Valor |
|---|---|
| Nome | Gabriel Samir Costa Uchôa Monteiro Oliveira |
| Matrícula | 20240026199 |
| Usuário GitHub | [`GabrielUchoa17`](https://github.com/GabrielUchoa17) |
| Repositório pessoal | https://github.com/GabrielUchoa17/tarefa05-odbc-orm |
| Linguagem | Python 3 |
| SGBD | MariaDB 11.4 (Docker Compose) |
| Parte A (driver) | `mysql-connector-python` (DB-API 2.0, PEP 249) |
| Parte B (ORM) | SQLAlchemy 2.x (mapeamento declarativo) |

---

## 2. Resumo Conceitual

### 2.1 Object-Relational Impedance Mismatch

É a incompatibilidade entre o modelo orientado a objetos da aplicação e o modelo relacional do banco. As principais diferenças aparecem em:

- **Estrutura:** objetos formam grafos com referências (`livro.autor`); o banco guarda tabelas planas ligadas por chaves estrangeiras (`livros.autor_id`).
- **Identidade:** no código, dois objetos são "o mesmo" pela referência em memória; no banco, pela chave primária.
- **Navegação:** o objeto percorre referências (`autor.livros`); o banco precisa de `JOIN`.
- **Associações:** coleções e herança não têm equivalente direto em tabelas.
- **Tipos:** `str`, `int` e `None` do Python precisam ser convertidos para `VARCHAR`, `INT` e `NULL`.

O ORM tenta resolver isso automatizando a tradução: ele mapeia classes para tabelas, atributos para colunas e referências para chaves estrangeiras. Também gera o SQL e converte linhas em objetos (e objetos em linhas).

### 2.2 Driver direto × Framework ORM

| Aspecto | Driver direto (DB-API / ODBC / JDBC) | ORM |
|---|---|---|
| Nível de abstração | Baixo: o programador escreve o SQL | Alto: o programador manipula objetos |
| Resultado da consulta | Tuplas ou dicionários | Instâncias de classes (`Livro`, `Autor`) |
| Chaves estrangeiras | Preenchidas à mão (`lastrowid`) | Inferidas pelo relacionamento |
| Transações | `commit()` / `rollback()` explícitos | Unit of Work (`session.begin()`) |
| Portabilidade | SQL pode ser específico do SGBD | O dialeto gera o SQL de cada SGBD |
| Controle/performance | Total, previsível | Depende de conhecer o SQL gerado |

Um ORM **não substitui** o driver; ele roda **em cima** dele. Neste trabalho, o SQLAlchemy usa o mesmo `mysql-connector-python` da Parte A (URL `mysql+mysqlconnector://...`).

### 2.3 Padrão adotado pelo SQLAlchemy: Data Mapper

O SQLAlchemy ORM segue o padrão **Data Mapper** (com **Unit of Work** e **Identity Map**), e não Active Record:

- As classes `Autor` e `Livro` **não têm** métodos como `save()` ou `delete()`. Quem persiste é a `Session`, uma camada separada.
- O **mapper** liga a classe à tabela. A **Session** acompanha os objetos alterados e, no `flush`/`commit`, emite os `INSERT`/`UPDATE`/`DELETE` na ordem correta.
- O **Identity Map** garante um único objeto por chave primária na sessão. Por isso, no teste N+1, cada autor foi buscado uma única vez.

Em contraste, no **Active Record** (Django ORM, Eloquent, Rails) o próprio objeto sabe se gravar (`livro.save()`). O Data Mapper desacopla mais o domínio da persistência, ao custo de um conceito a mais (a sessão).

---

## 3. Códigos Desenvolvidos

Repositório: https://github.com/GabrielUchoa17/tarefa05-odbc-orm

| Arquivo | Conteúdo |
|---|---|
| [`docker-compose.yml`](https://github.com/GabrielUchoa17/tarefa05-odbc-orm/blob/main/docker-compose.yml) | MariaDB 11.4 + usuário `biblioteca_app` |
| [`db/init/01_schema.sql`](https://github.com/GabrielUchoa17/tarefa05-odbc-orm/blob/main/db/init/01_schema.sql) | Esquema `autores` 1:N `livros` |
| [`config.py`](https://github.com/GabrielUchoa17/tarefa05-odbc-orm/blob/main/config.py) | Credenciais via `.env` |
| [`acesso_direto.py`](https://github.com/GabrielUchoa17/tarefa05-odbc-orm/blob/main/acesso_direto.py) | Parte A |
| [`models.py`](https://github.com/GabrielUchoa17/tarefa05-odbc-orm/blob/main/models.py) | Parte B: entidades |
| [`com_orm.py`](https://github.com/GabrielUchoa17/tarefa05-odbc-orm/blob/main/com_orm.py) | Parte B: inserção e eager loading |
| [`demo_n_mais_1.py`](https://github.com/GabrielUchoa17/tarefa05-odbc-orm/blob/main/demo_n_mais_1.py) | Contagem de consultas: lazy × eager |

### 3.1 Parte A — Driver direto (`acesso_direto.py`)

**Conexão** com o usuário da aplicação (sem `root`), credenciais vindas do `.env`:

```python
# config.py
DB_CONFIG = {
    "host": DB_HOST, "port": DB_PORT, "database": DB_NAME,
    "user": DB_USER,            # biblioteca_app
    "password": DB_PASSWORD,
    "charset": "utf8mb4", "collation": "utf8mb4_unicode_ci",
}

# acesso_direto.py
conn = mysql.connector.connect(**DB_CONFIG)
```

**Inserção parametrizada**, autor e livro na mesma transação:

```python
SQL_INSERIR_AUTOR = "INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)"
SQL_INSERIR_LIVRO = "INSERT INTO livros (titulo, ano, autor_id) VALUES (%s, %s, %s)"

def inserir_autor_e_livro(conn, nome, nacionalidade, titulo, ano):
    cursor = conn.cursor()
    try:
        cursor.execute(SQL_INSERIR_AUTOR, (nome, nacionalidade))
        autor_id = cursor.lastrowid          # id gerado pelo AUTO_INCREMENT
        cursor.execute(SQL_INSERIR_LIVRO, (titulo, ano, autor_id))
        livro_id = cursor.lastrowid
        conn.commit()
        return autor_id, livro_id
    except Error:
        conn.rollback()                      # tudo ou nada
        raise
    finally:
        cursor.close()
```

**Consulta com `INNER JOIN`**:

```python
SQL_LIVROS_COM_AUTOR = """
    SELECT l.id, l.titulo, l.ano, a.nome AS autor
    FROM livros AS l
    INNER JOIN autores AS a ON a.id = l.autor_id
    ORDER BY l.id
"""

cursor = conn.cursor(dictionary=True)
cursor.execute(SQL_LIVROS_COM_AUTOR)
for linha in cursor.fetchall():
    print(f"{linha['id']:>3} | {linha['titulo']:<34} | {linha['ano']:>4} | {linha['autor']}")
```

**Saída real:**

```
Conectado ao MariaDB 10.11.14-MariaDB-0ubuntu0.24.04.1 como 'biblioteca_app'

Inserido: autor id=4, livro id=5

Livros com autor (INNER JOIN):
 ID | Título                             |  Ano | Autor
----------------------------------------------------------------------
  1 | Dom Casmurro                       | 1899 | Machado de Assis
  2 | Memórias Póstumas de Brás Cubas    | 1881 | Machado de Assis
  3 | A Hora da Estrela                  | 1977 | Clarice Lispector
  4 | Ensaio sobre a Cegueira            | 1995 | José Saramago
  5 | Vidas Secas                        | 1938 | Graciliano Ramos

Busca por autor = "x' OR '1'='1" -> 0 linha(s)
```

**Proteção contra SQL Injection.** Os valores nunca são concatenados na string SQL. O driver os envia separados e os escapa. Por isso a entrada `x' OR '1'='1` foi tratada como um nome literal e retornou 0 linhas. Com concatenação (`f"... WHERE a.nome = '{nome}'"`), a mesma entrada viraria `WHERE a.nome = 'x' OR '1'='1'` e retornaria **todos** os livros.

### 3.2 Parte B — ORM SQLAlchemy

**Mapeamento declarativo** (`models.py`), relacionamento 1:N nos dois sentidos:

```python
class Base(DeclarativeBase):
    pass

class Autor(Base):
    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(120))
    nacionalidade: Mapped[str | None] = mapped_column(String(80))

    livros: Mapped[list["Livro"]] = relationship(
        back_populates="autor",
        cascade="all, delete-orphan",
        passive_deletes=True,       # respeita o ON DELETE CASCADE do banco
    )

class Livro(Base):
    __tablename__ = "livros"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    titulo: Mapped[str] = mapped_column(String(180))
    ano: Mapped[int]
    autor_id: Mapped[int] = mapped_column(
        ForeignKey("autores.id", name="fk_livros_autores", ondelete="CASCADE")
    )

    autor: Mapped[Autor] = relationship(back_populates="livros")
```

**Engine com log de SQL** (mesmo driver da Parte A):

```python
def criar_engine(echo: bool = True):
    url = URL.create("mysql+mysqlconnector", username=config.DB_USER,
                     password=config.DB_PASSWORD, host=config.DB_HOST,
                     port=config.DB_PORT, database=config.DB_NAME,
                     query={"charset": "utf8mb4", "collation": "utf8mb4_unicode_ci"})
    return create_engine(url, echo=echo)    # echo=True -> log de todo SQL
```

**Inserção de objetos vinculados e consulta com eager loading** (`com_orm.py`):

```python
# Inserção: só objetos, sem SQL e sem tratar autor_id
with Session(engine) as session, session.begin():
    autor = Autor(nome="Luís da Câmara Cascudo", nacionalidade="Brasileira")
    autor.livros.append(Livro(titulo="Dicionário do Folclore Brasileiro", ano=1954))
    session.add(autor)
    session.flush()          # envia os INSERTs e obtém os ids
# COMMIT automático ao sair do bloco

# Consulta: livros + autor em UMA consulta (Eager Loading)
with Session(engine) as session:
    stmt = (select(Livro)
            .options(joinedload(Livro.autor, innerjoin=True))
            .order_by(Livro.id))
    for l in session.scalars(stmt).all():
        print(f"{l.id:>3} | {l.titulo:<34} | {l.ano:>4} | {l.autor.nome}")

# Lado "1" do relacionamento: autores + coleção de livros
stmt = select(Autor).options(selectinload(Autor.livros)).order_by(Autor.id)
```

**Log real gerado pelo ORM (`echo=True`):**

```
INFO sqlalchemy.engine.Engine BEGIN (implicit)
INFO sqlalchemy.engine.Engine INSERT INTO autores (nome, nacionalidade) VALUES (%(nome)s, %(nacionalidade)s)
INFO sqlalchemy.engine.Engine [generated in 0.00040s] {'nome': 'Luís da Câmara Cascudo', 'nacionalidade': 'Brasileira'}
INFO sqlalchemy.engine.Engine INSERT INTO livros (titulo, ano, autor_id) VALUES (%(titulo)s, %(ano)s, %(autor_id)s)
INFO sqlalchemy.engine.Engine [generated in 0.00028s] {'titulo': 'Dicionário do Folclore Brasileiro', 'ano': 1954, 'autor_id': 5}
Inserido: autor id=5, livro id=6
INFO sqlalchemy.engine.Engine COMMIT

INFO sqlalchemy.engine.Engine BEGIN (implicit)
INFO sqlalchemy.engine.Engine SELECT livros.id, livros.titulo, livros.ano, livros.autor_id, autores_1.id AS id_1, autores_1.nome, autores_1.nacionalidade
FROM livros INNER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id ORDER BY livros.id
INFO sqlalchemy.engine.Engine [generated in 0.00025s] {}

 ID | Título                             |  Ano | Autor
----------------------------------------------------------------------
  1 | Dom Casmurro                       | 1899 | Machado de Assis
  2 | Memórias Póstumas de Brás Cubas    | 1881 | Machado de Assis
  3 | A Hora da Estrela                  | 1977 | Clarice Lispector
  4 | Ensaio sobre a Cegueira            | 1995 | José Saramago
  5 | Vidas Secas                        | 1938 | Graciliano Ramos
  6 | Dicionário do Folclore Brasileiro  | 1954 | Luís da Câmara Cascudo
INFO sqlalchemy.engine.Engine ROLLBACK

INFO sqlalchemy.engine.Engine SELECT autores.id, autores.nome, autores.nacionalidade
FROM autores ORDER BY autores.id
INFO sqlalchemy.engine.Engine SELECT livros.autor_id, livros.id, livros.titulo, livros.ano
FROM livros
WHERE livros.autor_id IN (%(primary_keys_1)s, %(primary_keys_2)s, %(primary_keys_3)s, %(primary_keys_4)s, %(primary_keys_5)s)
```

*(Timestamps removidos para leitura. O `ROLLBACK` final da consulta é normal: a sessão só leu dados e encerra a transação implícita sem gravar nada.)*

---

## 4. Análise Comparativa

### 4.1 SQL manual (Parte A) × SQL gerado (Parte B)

**Inserção**

| Parte A (manual) | Parte B (gerado) |
|---|---|
| `INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)` | `INSERT INTO autores (nome, nacionalidade) VALUES (%(nome)s, %(nacionalidade)s)` |
| `INSERT INTO livros (titulo, ano, autor_id) VALUES (%s, %s, %s)` | `INSERT INTO livros (titulo, ano, autor_id) VALUES (%(titulo)s, %(ano)s, %(autor_id)s)` |

- Os comandos são **equivalentes**. Ambos são parametrizados.
- O ORM usa parâmetros **nomeados** (`%(nome)s`); a Parte A usa **posicionais** (`%s`).
- Na Parte A, o `autor_id` foi lido manualmente de `cursor.lastrowid`. No ORM, o Unit of Work inseriu o autor primeiro, leu o id gerado e preencheu `autor_id` sozinho, só porque o livro foi anexado a `autor.livros`.

**Consulta**

| Parte A (manual) | Parte B (gerado com `joinedload(..., innerjoin=True)`) |
|---|---|
| `SELECT l.id, l.titulo, l.ano, a.nome AS autor` | `SELECT livros.id, livros.titulo, livros.ano, livros.autor_id, autores_1.id AS id_1, autores_1.nome, autores_1.nacionalidade` |
| `FROM livros AS l INNER JOIN autores AS a ON a.id = l.autor_id` | `FROM livros INNER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id` |
| `ORDER BY l.id` | `ORDER BY livros.id` |

- A estrutura é a mesma: um único `SELECT` com `INNER JOIN`.
- O ORM traz **todas as colunas** das duas entidades, pois precisa montar objetos `Livro` e `Autor` completos. A Parte A traz só as 4 colunas usadas.
- O ORM cria apelidos próprios (`autores_1`, `id_1`) para evitar conflito de nomes.
- Sem `innerjoin=True`, o `joinedload` gera `LEFT OUTER JOIN` por padrão. Como `autor_id` é `NOT NULL`, o `INNER JOIN` é seguro e equivale ao SQL manual.
- O ORM também envia consultas de inicialização do dialeto na primeira conexão (`SELECT DATABASE()`, `SELECT @@sql_mode`, `SELECT @@lower_case_table_names`) e abre/fecha transações explicitamente (`BEGIN`, `COMMIT`, `ROLLBACK`).

### 4.2 Prós e contras observados

| Critério | Driver direto (Parte A) | ORM (Parte B) |
|---|---|---|
| **Produtividade** | Mais código repetitivo: SQL, cursor, `lastrowid`, conversão de linhas | Menos código; inserção vinculada em 3 linhas |
| **Clareza** | O SQL está explícito, fácil de auditar | O código fala a língua do domínio (`livro.autor.nome`) |
| **Curva de aprendizado** | Baixa para quem sabe SQL | Maior: sessão, estratégias de carregamento, mapeamento |
| **Controle sobre a consulta** | Total: colunas, índices, hints | Indireto; é preciso ler o log para saber o SQL real |
| **Segurança (SQL Injection)** | Depende de o programador sempre parametrizar | Parametrização automática |
| **Riscos** | Erros de SQL só aparecem em tempo de execução | N+1 silencioso e consultas maiores que o necessário |
| **Manutenção** | Mudança no esquema exige revisar strings SQL | Mudança concentrada nas classes do modelo |

**Conclusão prática:** o ORM acelerou o CRUD e eliminou a gestão manual de chaves estrangeiras. Em troca, só foi possível garantir uma consulta eficiente olhando o log com `echo=True`. O driver direto continua sendo a melhor escolha para consultas analíticas complexas ou quando cada milissegundo importa. Os dois podem conviver: o SQLAlchemy permite executar SQL textual (`text()`) quando necessário.

---

## 5. Prevenção do Problema N+1

**O problema.** Por padrão, `Livro.autor` usa *lazy loading*: o autor só é buscado quando o atributo é acessado. Num laço sobre N livros, isso gera 1 consulta para os livros + até N consultas para os autores.

O script `demo_n_mais_1.py` conta os `SELECT`s com um *event listener* (`before_cursor_execute`):

```python
@event.listens_for(engine, "before_cursor_execute")
def registrar(conn, cursor, statement, parameters, context, executemany):
    if statement.lstrip().upper().startswith("SELECT"):
        consultas.append(" ".join(statement.split()))
```

**Resultado real:**

```
Lazy loading (N+1): 6 livros -> 6 SELECT(s)
   1. SELECT livros.id, livros.titulo, livros.ano, livros.autor_id FROM livros ORDER BY livros.id
   2. SELECT autores.id, autores.nome, autores.nacionalidade FROM autores WHERE autores.id = %(pk_1)s
   3. SELECT autores.id, autores.nome, autores.nacionalidade FROM autores WHERE autores.id = %(pk_1)s
   4. SELECT autores.id, autores.nome, autores.nacionalidade FROM autores WHERE autores.id = %(pk_1)s
   5. SELECT autores.id, autores.nome, autores.nacionalidade FROM autores WHERE autores.id = %(pk_1)s
   6. SELECT autores.id, autores.nome, autores.nacionalidade FROM autores WHERE autores.id = %(pk_1)s

Eager loading (joinedload): 6 livros -> 1 SELECT(s)
   1. SELECT livros.id, livros.titulo, livros.ano, livros.autor_id, autores_1.id AS id_1, autores_1.nome, ...
```

Observações:

- No modo lazy foram **1 + 5** consultas, não 1 + 6. Dois livros são de Machado de Assis, e o **Identity Map** da sessão reaproveitou o autor já carregado. Mesmo assim, o número de consultas cresce com o número de autores distintos.
- Com 1.000 livros de 1.000 autores, seriam **1.001** idas ao banco no modo lazy, contra **1** no modo eager.

**Como o código garantiu o carregamento sem consultas extras:**

1. **`joinedload(Livro.autor, innerjoin=True)`** (lado N → 1): o autor vem no mesmo `SELECT` via `INNER JOIN`. Ao acessar `livro.autor.nome` no laço, o objeto já está em memória. Resultado: **1 consulta**, independentemente de N.
2. **`selectinload(Autor.livros)`** (lado 1 → N, coleção): 1 `SELECT` para os autores + 1 `SELECT ... WHERE autor_id IN (...)` para todos os livros. Resultado: **2 consultas fixas**. Para coleções, ele evita a multiplicação de linhas que um `JOIN` causaria.
3. A estratégia é declarada **na consulta** (`.options(...)`), e não no modelo. Assim, cada caso de uso escolhe o que carregar.

Como proteção extra, seria possível usar `raiseload("*")` ou `relationship(..., lazy="raise")`. Nesse modo, qualquer acesso lazy esquecido gera uma exceção em vez de uma consulta silenciosa.

---

## 6. Como Executar

```bash
git clone https://github.com/GabrielUchoa17/tarefa05-odbc-orm.git
cd tarefa05-odbc-orm
cp .env.example .env
docker compose up -d                       # MariaDB + esquema + usuário biblioteca_app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python acesso_direto.py                    # Parte A
python com_orm.py                          # Parte B (log SQL)
python demo_n_mais_1.py                    # N+1: lazy x eager
```

---

## Referências

- PEP 249 – Python Database API Specification v2.0. https://peps.python.org/pep-0249/
- MySQL Connector/Python Developer Guide. https://dev.mysql.com/doc/connector-python/en/
- SQLAlchemy 2.0 – ORM Quick Start e Relationship Loading Techniques. https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html
- FOWLER, Martin. *Patterns of Enterprise Application Architecture*. Addison-Wesley, 2002 (Data Mapper, Active Record, Unit of Work, Identity Map).
- ELMASRI, R.; NAVATHE, S. *Sistemas de Banco de Dados*. 7. ed. Pearson, 2018.
