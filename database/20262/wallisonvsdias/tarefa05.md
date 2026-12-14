# Tarefa 05 — Acesso a Dados: Driver Direto (DB-API) e Mapeamento Objeto-Relacional (ORM)

## 1. Identificação Completa

- **Discente:** Wallison Valdemiro Silvino Dias
- **Matrícula:** 20250023771
- **Usuário no GitHub:** wallisonvsdias
- **E-mail acadêmico:** wallison.dias.711@ufrn.edu.br
- **Repositório pessoal (código-fonte da Tarefa 05):** [https://github.com/wallisonvsdias/dct2201-banco-de-dados/tree/main/tarefa05](https://github.com/wallisonvsdias/dct2201-banco-de-dados/tree/main/tarefa05)

---

## 2. Resumo Conceitual

### O que é o *Object-Relational Impedance Mismatch* e o papel do ORM
O *Object-Relational Impedance Mismatch* (incompatibilidade ou descasamento de impedância objeto-relacional) refere-se ao conjunto de diferenças estruturais e conceituais entre o paradigma **orientado a objetos** (usado em linguagens como Python, Java e TypeScript) e o paradigma **relacional** (usado em SGBDs como MariaDB e PostgreSQL). Entre os principais pontos de atrito estão:
- **Granularidade:** objetos podem compor múltiplos objetos aninhados ou tipos de valor, enquanto tabelas relacionais armazenam colunas atômicas (1FN).
- **Herança e polimorfismo:** modelos orientados a objetos usam hierarquias de classes, conceito sem representação nativa direta em tabelas SQL padrão.
- **Identidade:** no código, distingue-se identidade de referência em memória (`is`) e igualdade de valor (`==`); no banco, a identidade é dada pela chave primária (`PRIMARY KEY`).
- **Associações e navegação:** objetos navegam grafos por referências bidirecionais (`autor.livros`, `livro.autor`), enquanto o modelo relacional utiliza chaves estrangeiras (`autor_id`) e junções (`JOIN`).
- **Tipos de dados e manipulação:** tipos de linguagem (ex.: `list`, `bool`, `datetime`) precisam ser convertidos para tipos SQL (`VARCHAR`, `TINYINT`, `INT`).

O **ORM (*Object-Relational Mapping*)** atua como uma ponte entre esses dois mundos: permite mapear classes e atributos para tabelas e colunas, traduzindo operações sobre objetos em instruções SQL e convertendo linhas retornadas pelo banco em instâncias de classes prontas para uso pela aplicação.

### Diferença entre Driver Direto (ODBC/DB-API/JDBC) e Framework ORM

| Critério | Driver Direto (`mysql-connector-python` / DB-API 2.0) | Framework ORM (`SQLAlchemy 2.0`) |
| :--- | :--- | :--- |
| **Nível de abstração** | Baixo nível: trabalha diretamente com conexões, cursores, strings SQL e tuplas/dicionários. | Alto nível: trabalha com modelos declarativos, sessões, unidades de trabalho e objetos tipados. |
| **Construção de consultas** | SQL escrito manualmente pelo programador (com placeholders parametrizados como `%s`). | Consultas geradas via API Python (`select()`, `joinedload()`) ou automaticamente no `commit()`. |
| **Portabilidade entre SGBDs** | Menor: sintaxe de placeholders (`%s`, `?`, `$1`) e dialetos SQL variam conforme o driver/banco. | Maior: o dialeto do ORM adapta SQL, paginação e tipos entre MariaDB, PostgreSQL, SQLite, etc. |
| **Mapeamento de resultados** | Manual: desempacotamento de tuplas (`titulo, ano, autor`). | Automático: hidratando instâncias de `Autor` e `Livro` com relacionamentos navegáveis. |

### Padrão Arquitetural do ORM Escolhido (*Data Mapper* vs. *Active Record*)
O **SQLAlchemy** adota o padrão arquitetural **Data Mapper** (combinado com os padrões *Unit of Work* e *Identity Map* na `Session`), e não o padrão *Active Record* (como ocorre no Django ORM ou Eloquent).

- **Por que é *Data Mapper*:** As classes de domínio (`Autor` e `Livro`) herdam apenas de `DeclarativeBase` para descrever o mapeamento das colunas, **sem conter métodos de persistência** como `autor.save()` ou `Autor.find()`. Toda a coordenação de ciclo de vida, rastreamento de alterações (*dirty checking*), resolução de dependências de chaves estrangeiras e execução transacional fica isolada na camada de mapeamento/sessão (`Session`), promovendo maior desacoplamento entre regras de negócio e infraestrutura de banco de dados.

---

## 3. Códigos Desenvolvidos

Os arquivos completos, o script DDL ([`schema.sql`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa05/schema.sql)), as dependências ([`requirements.txt`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa05/requirements.txt)) e o modelo de ambiente ([`.env.example`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa05/.env.example)) estão disponíveis na pasta [`tarefa05/`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/tree/main/tarefa05) do repositório pessoal.

### Parte A — Acesso Direto com Driver (`acesso_direto.py`)
Arquivo: [`tarefa05/acesso_direto.py`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa05/acesso_direto.py)

```python
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Abre conexão autenticada com usuário restrito da aplicação."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "biblioteca"),
        user=os.getenv("DB_USER", "app_biblioteca"),
        password=os.environ["DB_PASSWORD"],
        autocommit=False,
    )


def main() -> None:
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1. Inserção parametrizada (previne SQL Injection)
        sql_autor = "INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)"
        cursor.execute(sql_autor, ("Conceição Evaristo", "Brasileira"))
        autor_id = cursor.lastrowid

        sql_livro = (
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (%s, %s, %s)"
        )
        cursor.execute(sql_livro, ("Ponciá Vicêncio", 2003, autor_id))
        conn.commit()
        print(f"Inseridos autor_id={autor_id} e livro 'Ponciá Vicêncio'.\n")

        # 2. Consulta relacional com INNER JOIN
        sql_consulta = """
            SELECT l.titulo, l.ano, a.nome AS autor
            FROM livros l
            INNER JOIN autores a ON l.autor_id = a.id
            ORDER BY l.ano
        """
        cursor.execute(sql_consulta)

        print("Livros cadastrados (Driver Direto):")
        for titulo, ano, autor in cursor.fetchall():
            print(f"- {titulo} ({ano}) — {autor}")
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    main()
```

### Parte B — Modelagem Declarativa e Script ORM (`models.py` e `com_orm.py`)

#### Definição das Entidades (`models.py`)
Arquivo: [`tarefa05/models.py`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa05/models.py)

```python
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Classe base declarativa para os modelos ORM."""


class Autor(Base):
    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    nacionalidade: Mapped[str | None] = mapped_column(String(80), nullable=True)

    livros: Mapped[list["Livro"]] = relationship(
        back_populates="autor",
        cascade="all, delete-orphan",
    )


class Livro(Base):
    __tablename__ = "livros"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    titulo: Mapped[str] = mapped_column(String(180), nullable=False)
    ano: Mapped[int] = mapped_column(Integer, nullable=False)
    autor_id: Mapped[int] = mapped_column(
        ForeignKey("autores.id", ondelete="CASCADE"),
        nullable=False,
    )

    autor: Mapped["Autor"] = relationship(back_populates="livros")
```

#### Execução com `echo=True` e *Eager Loading* (`com_orm.py`)
Arquivo: [`tarefa05/com_orm.py`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa05/com_orm.py)

```python
import os
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, select
from sqlalchemy.orm import Session, joinedload

from models import Autor, Livro

load_dotenv()


def build_engine():
    """Cria engine SQLAlchemy com log de instruções SQL ativado (echo=True)."""
    db_url = URL.create(
        drivername="mysql+mysqlconnector",
        username=os.getenv("DB_USER", "app_biblioteca"),
        password=os.environ["DB_PASSWORD"],
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "biblioteca"),
    )
    return create_engine(db_url, echo=True)


def main() -> None:
    engine = build_engine()

    with Session(engine) as session:
        # 1. Inserção vinculada em grafo de objetos
        novo_autor = Autor(
            nome="Clarice Lispector",
            nacionalidade="Brasileira",
            livros=[Livro(titulo="A Hora da Estrela", ano=1977)],
        )
        session.add(novo_autor)
        session.commit()

        # 2. Consulta com Eager Loading (joinedload) para evitar problema N+1
        stmt = (
            select(Livro)
            .options(joinedload(Livro.autor))
            .order_by(Livro.ano)
        )
        livros = session.scalars(stmt).all()

        print("\nLivros cadastrados (ORM com Eager Loading):")
        for livro in livros:
            print(f"- {livro.titulo} ({livro.ano}) — {livro.autor.nome}")


if __name__ == "__main__":
    main()
```

---

## 4. Análise Comparativa

### SQL Manual (Parte A) vs. SQL Gerado pelo SQLAlchemy com `echo=True` (Parte B)

1. **Na inserção (`INSERT`):**
   - **Driver direto:** foi necessário gerenciar explicitamente a ordem das inserções, capturar `cursor.lastrowid` após inserir o autor e passá-lo manualmente como terceiro argumento do `INSERT INTO livros`.
   - **ORM (`echo=True`):** ao executar `session.commit()`, a *Unit of Work* do SQLAlchemy emite automaticamente a sequência parametrizada em ordem topológica:
     ```sql
     INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)
     -- parâmetros: ('Clarice Lispector', 'Brasileira')
     INSERT INTO livros (titulo, ano, autor_id) VALUES (%s, %s, %s)
     -- parâmetros: ('A Hora da Estrela', 1977, <id_gerado>)
     COMMIT
     ```
     O desenvolvedor apenas vinculou `Livro(...)` dentro de `Autor.livros` na memória, sem manipular chaves estrangeiras manualmente.

2. **Na consulta com junção (`SELECT`):**
   - **Driver direto:** escreveu-se uma projeção enxuta apenas das três colunas necessárias:
     ```sql
     SELECT l.titulo, l.ano, a.nome AS autor
     FROM livros l
     INNER JOIN autores a ON l.autor_id = a.id
     ORDER BY l.ano
     ```
   - **ORM (`echo=True` com `joinedload`):** o SQLAlchemy gera aliases qualificados para hidratar todas as colunas mapeadas de ambas as entidades e utiliza `LEFT OUTER JOIN` por padrão no `joinedload`:
     ```sql
     SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
            autores_1.id AS id_1, autores_1.nome, autores_1.nacionalidade
     FROM livros
     LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id
     ORDER BY livros.ano
     ```
   - **Diferença observada:** o ORM traz todas as colunas das entidades mapeadas (para manter a integridade do objeto em memória) e usa aliases automáticos (`autores_1`), enquanto a query manual permite selecionar exatamente as colunas desejadas com menor tráfego de rede quando o objetivo é apenas exibição simples.

### Prós e Contras Observados na Prática

| Dimensão | Driver Direto (`mysql-connector-python`) | ORM (`SQLAlchemy 2.0`) |
| :--- | :--- | :--- |
| **Produtividade** | Menor para CRUDs e grafos de objetos: exige escrever cada `INSERT`/`SELECT` e extrair `lastrowid` manualmente. | Alta: `Session` ordena inserções, propaga FKs e hidrata objetos relacionados automaticamente. |
| **Clareza e Manutenibilidade** | Código misturado com strings SQL literais; mudanças de coluna exigem revisão manual das queries. | Modelos tipados (`Mapped[...]`) com autocomplete na IDE e refatoração centralizada nas classes. |
| **Segurança** | Segura **se** o dev usar sempre placeholders (`%s`); há risco de erro humano ao concatenar strings. | Segurança nativa: todas as operações de `Session` e `select()` usam *bind parameters* por padrão. |
| **Curva de Aprendizado** | Baixa para quem já domina SQL e DB-API 2.0. | Média/Alta: exige entender sessão, estados de objetos, estratégias de carregamento (*lazy* vs *eager*) e Unit of Work. |
| **Controle sobre a Consulta** | Total: ideal para relatórios analíticos, CTEs complexas, *bulk operations* e tuning fino. | Bom (especialmente no SQLAlchemy Core), mas consultas mal configuradas podem gerar *over-fetching* ou N+1. |

---

## 5. Prevenção do Problema N+1

### O que é o Problema N+1
Por padrão, relacionamentos em ORMs costumam usar carregamento preguiçoso (*Lazy Loading*). Se executarmos apenas `select(Livro)` sem opções de carregamento e, em seguida, iterarmos em um laço `for livro in livros: print(livro.autor.nome)`, o ORM executará:
- **1 consulta inicial** para buscar todos os `N` livros (`SELECT ... FROM livros`);
- **N consultas adicionais** (uma para cada iteração do loop ao acessar `livro.autor`) do tipo `SELECT ... FROM autores WHERE autores.id = %s`.

Em uma lista com 1.000 livros, isso resultaria em **1.001 viagens (*round-trips*) ao banco de dados**, degradando severamente a latência da aplicação.

### Como o código em `com_orm.py` preveniu o N+1
No script [`com_orm.py`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa05/com_orm.py), o problema N+1 foi eliminado utilizando **carregamento antecipado (*Eager Loading*)** através de `joinedload(Livro.autor)`:

```python
stmt = (
    select(Livro)
    .options(joinedload(Livro.autor))
    .order_by(Livro.ano)
)
livros = session.scalars(stmt).all()
```

Com essa instrução, o SQLAlchemy instrui o gerador de SQL a incluir `LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id` na **única consulta inicial**. Assim, ao acessar `livro.autor.nome` dentro do loop `for livro in livros`, os objetos `Autor` já estão carregados e indexados no *Identity Map* da `Session` em memória, resultando em **apenas 1 consulta SQL no log (`echo=True`)** e zero consultas extras no laço. *(Para o sentido inverso `1:N`, ao listar autores e suas coleções `autor.livros`, a estratégia recomendada no SQLAlchemy seria `selectinload(Autor.livros)`, que resolve todos os filhos em apenas 2 consultas com `WHERE autor_id IN (...)`, evitando produto cartesiano no `JOIN`.)*
