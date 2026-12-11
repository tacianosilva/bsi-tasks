# Tarefa 05 — Acesso a Dados: Driver Direto (DB-API) e ORM

## 1. Identificação

| Campo | Valor |
|---|---|
| **Discente** | Daniel Mariz da Silva |
| **Matrícula** | 20240061296 |
| **Username GitHub** | `danielmrz7` |
| **Repositório pessoal** | https://github.com/danielmrz7/tarefa05-bd |
| **Issue** | [#645](https://github.com/tacianosilva/bsi-tasks/issues/645) |
| **Disciplina** | DCT2201 — Banco de Dados (2026.2) |

**Stack utilizada:**

- **Linguagem:** Python 3.11
- **SGBD:** MariaDB 11 (contêiner Docker, porta host 3307)
- **Driver direto (Parte A):** `mysql-connector-python` 9.1
- **ORM (Parte B):** SQLAlchemy 2.0.36 (padrão Data Mapper)

---

## 2. Resumo Conceitual

### 2.1 O que é o Object-Relational Impedance Mismatch

O **Object-Relational Impedance Mismatch** (incompatibilidade de impedância objeto-relacional) é o descompasso estrutural entre o modelo de objetos de uma linguagem de programação (classes, atributos, referências em memória, herança, identidade por referência) e o modelo relacional de um SGBD (tabelas, colunas, chaves estrangeiras, tuplas, identidade por chave primária). Os principais pontos de atrito são:

- **Granularidade:** uma classe pode agregar vários conceitos; uma tabela representa apenas um.
- **Herança:** linguagens orientadas a objetos têm herança; o modelo relacional não tem (é simulado por tabelas extras ou colunas discriminadoras).
- **Identidade:** em objetos, dois objetos distintos são diferentes mesmo com dados iguais (identidade por referência); em tabelas, duas linhas só são diferentes se a chave primária diferir.
- **Navegação:** em objetos, um `livro.autor.nome` percorre referências em memória; em SQL, é preciso `JOIN` explícito.
- **Associações N:M:** exigem tabela intermediária no relacional; viram listas de objetos no OO.

O **ORM** existe para **amortecer** esse atrito: ele traduz automaticamente objetos em linhas e vice-versa, gera o SQL de INSERT/UPDATE/DELETE a partir da manipulação de objetos e reconstrói a malha de referências ao ler do banco — sem que o programador escreva `INSERT`/`SELECT` à mão.

### 2.2 Driver direto vs. Framework ORM

| Aspecto | Driver direto (DB-API) | Framework ORM |
|---|---|---|
| **Abstração** | Baixa: o programador escreve SQL | Alta: o programador manipula objetos |
| **Controle** | Total sobre a query | Parcial (o ORM decide o SQL) |
| **Produtividade** | Baixa para CRUD repetitivo | Alta para CRUD, menor para consultas complexas |
| **Portabilidade de SGBD** | Baixa (SQL específico do dialeto) | Média (o ORM abstrai parte do dialeto) |
| **Curva de aprendizado** | Baixa (só SQL + API do driver) | Alta (mapeamento, sessão, lazy/eager loading) |
| **Risco de N+1** | Inexistente (o programador controla) | Presente por padrão (lazy loading) |
| **Erros comuns** | SQL Injection se não parametrizar | Objetos "órfãos", sessão mal gerenciada |

**Driver direto** (ex.: `mysql-connector-python`, `psycopg`, JDBC, ODBC) expõe a API do SGBD quase crua: o programador chama `cursor.execute(sql, params)` e recebe tuplas. É o caminho mais direto e previsível.

**ORM** (ex.: SQLAlchemy, Hibernate, Prisma) atua como **camada de mapeamento**: define classes que correspondem a tabelas e traduz operações de objeto em SQL. Traz ganhos de produtividade e legibilidade, mas introduz complexidade (sessão, transação, cache de identidade, estratégias de carregamento).

### 2.3 Padrão arquitetural adotado: **Data Mapper**

O **SQLAlchemy 2.0** segue o padrão **Data Mapper**, não o **Active Record**. A diferença:

| Active Record (ex.: Django ORM, Rails AR) | Data Mapper (SQLAlchemy) |
|---|---|
| A classe do modelo **sabe como se salvar** | A classe do modelo **não sabe se salvar** |
| Métodos como `.save()`, `.delete()` na entidade | A persistência é mediada pela `Session` |
| Entidade e tabela são fortemente acopladas | Entidade (domínio) e tabela (persistência) são separadas |
| Simples para CRUD trivial | Melhor para domínios ricos e testes unitários |

**Justificativa da escolha:** o SQLAlchemy foi escolhido justamente porque **separa o domínio da persistência**. Em `models.py`, as classes `Autor` e `Livro` são POJOs (Plain Old Python Objects) que herdam de `DeclarativeBase` mas **não têm métodos de persistência**. A gravação é feita via `session.add(...)` + `session.commit()`. Isso facilita testes (posso instanciar `Autor(...)` sem banco), permite trocar a estratégia de persistência sem tocar no domínio e — didaticamente — **expõe melhor o SQL gerado**, já que a `Session` funciona como um "ponto único" onde o SQL pode ser inspecionado (`echo=True`).

---

## 3. Códigos Desenvolvidos

### 3.1 Parte A — Driver direto (`parte_a/acesso_direto.py`)

Conexão com **usuário de aplicação** (não `root`), INSERT parametrizado e consulta com `INNER JOIN`:

```python
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def conectar() -> mysql.connector.MySQLConnection:
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3307)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def main() -> None:
    conn = conectar()
    cur = conn.cursor()
    try:
        # 1) INSERT parametrizado (protege contra SQL Injection)
        cur.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)",
            ("Clarice Lispector", "Brasileira"),
        )
        autor_id = cur.lastrowid

        cur.execute(
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (%s, %s, %s)",
            ("A Hora da Estrela", 1977, autor_id),
        )
        conn.commit()
        print(f"[Parte A] Autor id={autor_id} e livro inseridos com sucesso.\n")

        # 2) Consulta com INNER JOIN
        cur.execute(
            """
            SELECT l.titulo, l.ano, a.nome
              FROM livros l
              INNER JOIN autores a ON a.id = l.autor_id
             ORDER BY l.titulo
            """
        )
        print("Titulo | Ano | Autor")
        print("-" * 60)
        for titulo, ano, nome in cur.fetchall():
            print(f"{titulo} | {ano} | {nome}")
    except mysql.connector.Error:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
```

**Saída real da execução:**

```
[Parte A] Autor id=2 e livro inseridos com sucesso.

Titulo | Ano | Autor
------------------------------------------------------------
A Hora da Estrela | 1977 | Clarice Lispector
```

**Evidência no banco (consulta direta via cliente MariaDB):**

```
titulo            ano     nome
A Hora da Estrela 1977    Clarice Lispector
```

### 3.2 Parte B — ORM (`parte_b/models.py` + `parte_b/com_orm.py`)

**`models.py`** — mapeamento declarativo com relacionamento 1:N:

```python
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Autor(Base):
    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    nacionalidade: Mapped[str | None] = mapped_column(String(80), nullable=True)

    livros: Mapped[list["Livro"]] = relationship(
        back_populates="autor", cascade="all, delete-orphan"
    )


class Livro(Base):
    __tablename__ = "livros"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(180))
    ano: Mapped[int] = mapped_column(Integer)
    autor_id: Mapped[int] = mapped_column(
        ForeignKey("autores.id", ondelete="CASCADE")
    )

    autor: Mapped[Autor] = relationship(back_populates="livros")
```

**`com_orm.py`** — inserção vinculada de objetos + Eager Loading + log de SQL:

```python
import os
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, joinedload
from dotenv import load_dotenv

from models import Autor, Livro

load_dotenv()

URL = (
    f"mysql+mysqlconnector://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

# echo=True -> imprime no console todo SQL gerado pelo ORM
engine = create_engine(URL, echo=True, future=True)


def main() -> None:
    with Session(engine) as session:
        # 1) Insercao vinculada de objetos (1:N)
        autor = Autor(nome="Machado de Assis", nacionalidade="Brasileira")
        autor.livros.append(Livro(titulo="Dom Casmurro", ano=1899))
        session.add(autor)
        session.commit()
        print(
            f"\n[Parte B] Autor '{autor.nome}' (id={autor.id}) "
            f"com {len(autor.livros)} livro(s) inserido(s).\n"
        )

        # 2) Eager Loading com joinedload -> resolve N+1
        stmt = (
            select(Livro)
            .options(joinedload(Livro.autor))
            .order_by(Livro.titulo)
        )
        livros = session.scalars(stmt).all()

        print("Titulo | Ano | Autor")
        print("-" * 60)
        for livro in livros:
            print(f"{livro.titulo} | {livro.ano} | {livro.autor.nome}")


if __name__ == "__main__":
    main()
```

**Log real da execução** (recortado do `echo=True`):

```
INSERT INTO autores (nome, nacionalidade) VALUES (%(nome)s, %(nacionalidade)s)
  [generated in 0.00423s] {'nome': 'Machado de Assis', 'nacionalidade': 'Brasileira'}
INSERT INTO livros (titulo, ano, autor_id) VALUES (%(titulo)s, %(ano)s, %(autor_id)s)
  [generated in 0.00703s] {'titulo': 'Dom Casmurro', 'ano': 1899, 'autor_id': 3}
COMMIT

[Parte B] Autor 'Machado de Assis' (id=3) com 1 livro(s) inserido(s).

SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
       autores_1.id AS id_1, autores_1.nome, autores_1.nacionalidade
FROM livros
LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id
ORDER BY livros.titulo

Titulo | Ano | Autor
------------------------------------------------------------
A Hora da Estrela | 1977 | Clarice Lispector
Dom Casmurro | 1899 | Machado de Assis
```

**Links do repositório pessoal:**

- `parte_a/acesso_direto.py` — https://github.com/danielmrz7/tarefa05-bd/blob/main/parte_a/acesso_direto.py
- `parte_b/models.py` — https://github.com/danielmrz7/tarefa05-bd/blob/main/parte_b/models.py
- `parte_b/com_orm.py` — https://github.com/danielmrz7/tarefa05-bd/blob/main/parte_b/com_orm.py

---

## 4. Análise Comparativa

### 4.1 SQL manual (Parte A) vs. SQL gerado pelo ORM (Parte B)

**Consulta de junção, versão manual (Parte A):**

```sql
SELECT l.titulo, l.ano, a.nome
  FROM livros l
  INNER JOIN autores a ON a.id = l.autor_id
 ORDER BY l.titulo
```

**Consulta equivalente gerada pelo ORM (Parte B, após `joinedload`):**

```sql
SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
       autores_1.id AS id_1, autores_1.nome, autores_1.nacionalidade
  FROM livros
  LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id
 ORDER BY livros.titulo
```

**Observações a partir do log real:**

1. **Semântica do JOIN:** o programador escreveu `INNER JOIN` (não traz livros sem autor); o ORM gerou `LEFT OUTER JOIN` (preserva livros sem autor — semântica conservadora padrão do `relationship`). Para o cenário atual (todos os livros têm autor), o resultado é idêntico, mas a diferença importa em dados incompletos.

2. **Projeção:** a query manual trouxe 3 colunas (`titulo`, `ano`, `nome`); o ORM trouxe **todas** as colunas de `livros` + **todas** de `autores` com aliases (`id_1`, `autores_1.nome`). Isso é típico de Eager Loading: o ORM precisa materializar os objetos completos.

3. **Parametrização:** no INSERT manual, os parâmetros são posicionais (`%s`); no INSERT gerado pelo ORM, são nomeados (`%(nome)s`, `%(nacionalidade)s`). Ambos são parametrizados e seguros.

4. **`RETURNING`:** o MariaDB **não suporta** a cláusula `RETURNING`, então o ORM usa `cursor.lastrowid` internamente. Por isso o log **não mostra** `RETURNING autores.id` (apareceria no PostgreSQL). Isso é uma limitação do dialeto, não do ORM.

### 4.2 Prós e contras observados na prática

**Parte A — driver direto:**

| Prós | Contras |
|---|---|
| Controle total sobre o SQL executado | SQL Injection se não parametrizar (`%s` é obrigatório) |
| Nenhuma "surpresa" de query — você vê tudo | Repetição: cada operação CRUD vira ~5 linhas de código |
| Curva de aprendizado quase zero (só SQL + API do cursor) | Montagem manual de JOINs e tratamento de `NULL` |
| Debugging trivial (o SQL é o que está no código) | Refatoração custosa: mudar uma coluna quebra strings SQL |

**Parte B — ORM (SQLAlchemy):**

| Prós | Contras |
|---|---|
| Modelagem declarativa próxima do domínio | Curva de aprendizado alta (`Session`, `relationship`, `joinedload`) |
| Inserção vinculada por navegação de objetos (`autor.livros.append(...)`) | **N+1 "por padrão"**: lazy loading dispara queries extras em loops |
| SQL gerado parametrizado automaticamente | Debugging exige ativar `echo=True` e interpretar o log |
| Portabilidade parcial de SGBD (troca o dialeto na URL) | Sobrecarga conceitual (identidade de sessão, `expire_on_commit`) |

**Conclusão:** para **CRUD trivial**, o ORM entrega **muito mais produtividade**. Para **consultas analíticas complexas** (múltiplos `JOIN`s, agregações com `HAVING`, window functions), o **driver direto** ainda dá mais controle e previsibilidade. A escolha ideal em projeto real costuma ser **híbrida**: ORM para o domínio, SQL manual para relatórios.

---

## 5. Prevenção do Problema N+1

### 5.1 O que é o N+1

O **N+1** ocorre quando, para listar N registros e acessar um relacionamento em cada um, o ORM dispara **1 consulta para a lista** + **N consultas extras** (uma por item). Em um loop `for livro in livros: print(livro.autor.nome)`, com lazy loading padrão, o SQLAlchemy executaria:

```sql
SELECT * FROM livros;                          -- 1 consulta
SELECT * FROM autores WHERE id = ?;            -- repetida N vezes
```

Em uma tabela com 1000 livros, seriam **1001 consultas** ao banco.

### 5.2 Como o código evitou o problema

O `com_orm.py` usa **`joinedload`** na consulta principal:

```python
stmt = (
    select(Livro)
    .options(joinedload(Livro.autor))
    .order_by(Livro.titulo)
)
livros = session.scalars(stmt).all()
```

O `joinedload` instrui o ORM a resolver o relacionamento **na mesma consulta**, via `LEFT OUTER JOIN`. O log real comprova:

```sql
SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
       autores_1.id AS id_1, autores_1.nome, autores_1.nacionalidade
  FROM livros
  LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id
 ORDER BY livros.titulo
```

**Um único `SELECT` com `JOIN`** — quando o `for` acessa `livro.autor.nome`, o dado já está em memória; **nenhuma query adicional é disparada**.

### 5.3 Evidência empírica do N+1 "latente"

O log do `echo=True` mostrou **dois SELECTs adicionais** logo após o `COMMIT`:

```sql
SELECT autores.id, autores.nome, autores.nacionalidade FROM autores WHERE autores.id = 3
SELECT livros.id, livros.titulo, livros.ano, livros.autor_id FROM livros WHERE 3 = livros.autor_id
```

Esses SELECTs **não** vieram do loop final — vieram dos acessos `autor.nome` e `len(autor.livros)` no `print` de confirmação da inserção. Isso ocorre porque o SQLAlchemy, por padrão, **expira** os atributos após `commit()` (parâmetro `expire_on_commit=True`). Cada acesso pós-commit **recarrega** o objeto do banco. **É exatamente o mesmo mecanismo que dispara o N+1** — a diferença é que, na consulta principal, o `joinedload` neutraliza o problema.

**Conclusão:** sem `joinedload`, o loop `for livro in livros` teria disparado **1 SELECT adicional por livro** para resolver `livro.autor.nome`. Com `joinedload`, a consulta principal já traz tudo — e o N+1 é eliminado na origem.