# Tarefa 05 — Acesso a Dados: Driver Direto (DB-API 2.0) e Mapeamento Objeto-Relacional (ORM)

## 1. Identificação Completa

- **Disciplina:** DCT2201 — Banco de Dados (2026.2)
- **Docente:** Prof. Taciano Silva
- **Discente:** Felipe Eduardo Silva Fernandes
- **Matrícula:** `20250037964`
- **Usuário GitHub:** [`Felipe-edu34`](https://github.com/Felipe-edu34)
- **Repositório Pessoal (Códigos-Fonte e Infraestrutura):** [`https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm)

---

## 2. Resumo Conceitual

### 2.1. Incompatibilidade de Impedância Objeto-Relacional (*Object-Relational Impedance Mismatch*)

O termo *Object-Relational Impedance Mismatch* descreve o conjunto de dificuldades conceituais e técnicas decorrentes da integração entre dois paradigmas distintos: o **modelo relacional** (fundamentado na álgebra relacional e teoria dos conjuntos, estruturado em tabelas, tuplas, atributos escalares e chaves estrangeiras) e o **paradigma orientado a objetos** (baseado em grafos de objetos em memória, encapsulamento, identidade por referência, polimorfismo e herança). Na prática, essa dissonância manifesta-se em cinco dimensões principais:

1. **Granularidade:** Um modelo de domínio orientado a objetos frequentemente decompõe conceitos em classes finas (ex.: objeto `Autor` contendo objetos de valor), enquanto o esquema relacional tende a consolidar ou normalizar atributos em tabelas com granularidade distinta.
2. **Subtipos e Herança:** Linguagens orientadas a objetos suportam hierarquias de herança nativamente, ao passo que SGBDs relacionais tradicionais exigem estratégias físicas de mapeamento (*Single Table*, *Joined Table* ou *Table per Concrete Class*).
3. **Identidade:** No banco relacional, a identidade de uma linha é definida pelo valor da sua chave primária (`id = 1`); em Python, objetos possuem identidade de endereço em memória (`is`) independente de igualdade estrutural (`==`).
4. **Associações e Navegação:** Objetos navegam unidirecional ou bidirecionalmente por referências diretas em memória (`livro.autor.nome` ou `autor.livros`), enquanto o modelo relacional representa vínculos exclusivamente por valores escalares de chaves estrangeiras (`livros.autor_id = autores.id`), exigindo operações explícitas de junção (`JOIN`).
5. ** Acesso a Dados:** A navegação ingênua por atributos em memória pode induzir padrões ineficientes de acesso linha a linha (como o problema `N+1`), enquanto o SGBD opera de forma otimizada sobre conjuntos (*set-based operations*).

Um framework **ORM (*Object-Relational Mapping*)** atua como camada intermediária de tradução bidirecional entre esses dois mundos: hidrata tuplas relacionais em grafos de objetos tipados da aplicação e converte mutações realizadas sobre os objetos em instruções SQL parametrizadas seguras e transacionalmente consistentes.

### 2.2. Diferença Prática entre Driver Direto (ODBC / DB-API / JDBC) e Framework ORM

- **Driver Direto (`mysql-connector-python` — PEP 249 / DB-API 2.0):** Fornece o canal de baixo nível para comunicação de rede e protocolo binário/textual com o SGBD (MariaDB). O desenvolvedor detém controle total sobre as instruções SQL escritas manualmente, mas assume a responsabilidade direta por abrir/fechar cursores, parametrizar valores (`%s`), capturar chaves geradas (`cursor.lastrowid`), coordenar transações (`commit`/`rollback`) e converter manualmente as tuplas brutas (`tuple`) retornadas por `fetchall()` para estruturas de dados do domínio.
- **Framework ORM (`SQLAlchemy 2.0`):** Opera **sobre** o driver DB-API 2.0 (utilizando o `mysql-connector-python` como dialeto de transporte `mariadb+mysqlconnector`), adicionando abstrações de alto nível: mapeamento declarativo de classes Python para tabelas, gerenciamento de pool de conexões, rastreamento automático de estado de entidades (*Identity Map*), geração automática de SQL compatível com o dialeto do SGBD e carregamento estruturado de relacionamentos (*Lazy* ou *Eager Loading*).

### 2.3. Padrão Arquitetural Adotado pelo SQLAlchemy: *Data Mapper* + *Unit of Work*

Os frameworks ORM dividem-se majoritariamente em dois padrões arquiteturais catalogados por Martin Fowler (*Patterns of Enterprise Application Architecture*):

- **Active Record** (adotado por Django ORM, Ruby on Rails ActiveRecord, Eloquent): A própria classe de domínio acopla tanto os atributos/regras de negócio quanto os métodos diretos de persistência (ex.: `livro.save()`, `Autor.objects.filter(...)`), fazendo cada objeto corresponder diretamente a uma linha da tabela com acesso ativo ao banco.
- **Data Mapper** (adotado pelo **SQLAlchemy**, Hibernate/JPA e Doctrine): Separa estritamente as entidades de domínio (`Autor`, `Livro`) da lógica de persistência. As classes de modelo permanecem declarativas e não possuem métodos `.save()` ou `.delete()` próprios; quem coordena a sincronização entre os objetos em memória e o banco de dados é um componente mediador externo — no SQLAlchemy, a **`Session`**, que implementa o padrão ***Unit of Work*** (Unidade de Trabalho) aliado a um ***Identity Map***.

**Justificativa da escolha do SQLAlchemy 2.0 (*Data Mapper*):**
1. **Desacoplamento e Responsabilidade Única (SRP/SOLID):** As entidades [`Autor`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/models.py) e [`Livro`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/models.py) representam apenas a estrutura e os relacionamentos do domínio, sem conhecer detalhes de conexão ou SQL.
2. **Consistência Transacional via *Unit of Work*:** Ao registrar um grafo de objetos na `Session` (`session.add(autora)`), o SQLAlchemy rastreia todas as alterações pendentes, calcula automaticamente a ordenação topológica das dependências (inserindo `Autor` antes de `Livro`, propagando a PK gerada para `autor_id`) e efetiva tudo em uma única transação atômica.
3. **Tipagem Estática Moderna (SQLAlchemy 2.0):** O uso de `DeclarativeBase`, `Mapped[T]` e `mapped_column()` integra-se nativamente ao sistema de tipos do Python 3 (`typing`), aumentando a segurança em tempo de desenvolvimento e evitando consultas implícitas acidentais.

---

## 3. Códigos Desenvolvidos

Todos os arquivos de código-fonte, configuração de contêiner Docker (`MariaDB 11`) e esquema SQL estão disponíveis no repositório pessoal público:

- **Esquema DDL do Banco (`biblioteca`):** [`init.sql`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/init.sql)
- **Infraestrutura Docker (`MariaDB 11` com usuário dedicado `app_biblioteca`):** [`docker-compose.yml`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/docker-compose.yml)
- **Parte A — Driver Direto (DB-API 2.0):** [`acesso_direto.py`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/acesso_direto.py)
- **Parte B — Mapeamento Declarativo 1:N (ORM):** [`models.py`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/models.py)
- **Parte B — Persistência, Log SQL e Eager Loading (ORM):** [`com_orm.py`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/com_orm.py)

### 3.1. Parte A — Acesso Direto com Driver Relacional ([`acesso_direto.py`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/acesso_direto.py))

Conexão utilizando o usuário dedicado `app_biblioteca` (carregado via `.env` e bloqueando o uso de `root`), inserção transacional com **SQL parametrizado (`%s`)**, captura de `cursor.lastrowid`, consulta relacional com `INNER JOIN` e tratamento de exceções com `rollback()` e fechamento seguro no bloco `finally`:

```python
def executar_acesso_direto() -> None:
    """Conecta ao MariaDB via driver direto, insere registros com SQL parametrizado e consulta com INNER JOIN."""
    config = obter_configuracao_banco()
    conn = None
    cursor = None

    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()

        # 1. Inserção parametrizada do autor (prevenção contra SQL Injection)
        sql_inserir_autor = (
            "INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)"
        )
        dados_autor = ("Machado de Assis", "Brasileira")
        cursor.execute(sql_inserir_autor, dados_autor)
        autor_id = cursor.lastrowid

        # 2. Inserção parametrizada do livro vinculado pela chave estrangeira autor_id
        sql_inserir_livro = (
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (%s, %s, %s)"
        )
        dados_livro = ("Dom Casmurro", 1899, autor_id)
        cursor.execute(sql_inserir_livro, dados_livro)
        livro_id = cursor.lastrowid

        # Confirma a transação atômica (autor + livro)
        conn.commit()

        # 3. Consulta relacional com INNER JOIN
        sql_consulta_join = """
            SELECT
                l.id,
                l.titulo,
                l.ano,
                a.nome AS autor_nome
            FROM livros AS l
            INNER JOIN autores AS a
                ON l.autor_id = a.id
            ORDER BY l.id ASC
        """
        cursor.execute(sql_consulta_join)
        registros = cursor.fetchall()

        for reg_id, titulo, ano, autor_nome in registros:
            print(f"{reg_id:<4} | {titulo:<28} | {ano:<6} | {autor_nome}")

    except Error as erro_db:
        if conn is not None and conn.is_connected():
            conn.rollback()
        raise erro_db

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()
```

**Saída real obtida na execução de `acesso_direto.py`:**

```text
=== [Parte A] Conectando ao MariaDB via mysql-connector-python (DB-API 2.0) ===
[OK] Transação confirmada! Autor inserido (ID=1) e Livro inserido (ID=1).

=== Livros Cadastrados (Consulta Direta com INNER JOIN) ===
ID   | Título                       | Ano    | Autor
--------------------------------------------------------------------
1    | Dom Casmurro                 | 1899   | Machado de Assis
--------------------------------------------------------------------
Total de registros retornados: 1

=== Conexão encerrada com segurança (bloco finally). ===
```

### 3.2. Parte B — Mapeamento Declarativo 1:N ([`models.py`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/models.py))

Modelagem das entidades `Autor` e `Livro` utilizando a sintaxe tipada do SQLAlchemy 2.0 (`DeclarativeBase`, `Mapped`, `mapped_column` e `relationship` bidirecional com `back_populates` e integridade referencial `ondelete="CASCADE"`):

```python
from typing import Optional
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Autor(Base):
    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    nacionalidade: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)

    livros: Mapped[list["Livro"]] = relationship(
        back_populates="autor",
        cascade="all, delete-orphan",
        passive_deletes=True,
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

### 3.3. Parte B — Persistência e Consulta com Eager Loading ([`com_orm.py`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/com_orm.py))

Configuração da `Engine` com `echo=True`, inserção de `Autor` e `Livro` como objetos vinculados em uma única transação via `Session`, e consulta com carregamento antecipado via `joinedload(Livro.autor)`:

```python
url_conexao = URL.create(
    drivername="mariadb+mysqlconnector",
    username=usuario,
    password=os.getenv("DB_PASS", ""),
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "biblioteca"),
)
engine = create_engine(url_conexao, echo=True)

# 1. Persistência por grafo de objetos (Unit of Work)
with Session(engine) as session:
    with session.begin():
        autora = Autor(
            nome="Clarice Lispector",
            nacionalidade="Brasileira",
            livros=[
                Livro(titulo="A Hora da Estrela", ano=1977),
            ],
        )
        session.add(autora)

# 2. Consulta com Eager Loading (joinedload) evitando N+1
with Session(engine) as session:
    stmt = (
        select(Livro)
        .options(joinedload(Livro.autor))
        .order_by(Livro.id.asc())
    )
    livros = session.scalars(stmt).all()

    for livro in livros:
        print(f"{livro.id:<4} | {livro.titulo:<28} | {livro.ano:<6} | {livro.autor.nome}")
```

**Log completo e real obtido na execução de `com_orm.py` (`echo=True`):**

```text
=== [Parte B] Persistindo entidades vinculadas via SQLAlchemy 2.0 (Session) ===
2026-12-07 18:57:18,254 INFO sqlalchemy.engine.Engine SELECT DATABASE()
2026-12-07 18:57:18,255 INFO sqlalchemy.engine.Engine [raw sql] {}
2026-12-07 18:57:18,256 INFO sqlalchemy.engine.Engine SELECT @@sql_mode
2026-12-07 18:57:18,256 INFO sqlalchemy.engine.Engine [raw sql] {}
2026-12-07 18:57:18,257 INFO sqlalchemy.engine.Engine SELECT @@lower_case_table_names
2026-12-07 18:57:18,257 INFO sqlalchemy.engine.Engine [raw sql] {}
2026-12-07 18:57:18,258 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-12-07 18:57:18,259 INFO sqlalchemy.engine.Engine INSERT INTO autores (nome, nacionalidade) VALUES (%(nome)s, %(nacionalidade)s)
2026-12-07 18:57:18,259 INFO sqlalchemy.engine.Engine [generated in 0.00060s] {'nome': 'Clarice Lispector', 'nacionalidade': 'Brasileira'}
2026-12-07 18:57:18,263 INFO sqlalchemy.engine.Engine INSERT INTO livros (titulo, ano, autor_id) VALUES (%(titulo)s, %(ano)s, %(autor_id)s)
2026-12-07 18:57:18,263 INFO sqlalchemy.engine.Engine [generated in 0.00096s] {'titulo': 'A Hora da Estrela', 'ano': 1977, 'autor_id': 2}
2026-12-07 18:57:18,266 INFO sqlalchemy.engine.Engine COMMIT

=== [Parte B] Consultando livros com Eager Loading (joinedload) ===
2026-12-07 18:57:18,269 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-12-07 18:57:18,274 INFO sqlalchemy.engine.Engine SELECT livros.id, livros.titulo, livros.ano, livros.autor_id, autores_1.id AS id_1, autores_1.nome, autores_1.nacionalidade 
FROM livros LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id ORDER BY livros.id ASC
2026-12-07 18:57:18,275 INFO sqlalchemy.engine.Engine [generated in 0.00090s] {}

=== Livros Cadastrados (ORM + Eager Loading — Sem Consultas N+1 no Loop) ===
ID   | Título                       | Ano    | Autor
--------------------------------------------------------------------
1    | Dom Casmurro                 | 1899   | Machado de Assis
2    | A Hora da Estrela            | 1977   | Clarice Lispector
--------------------------------------------------------------------
Total de objetos hidratados: 2
2026-12-07 18:57:18,277 INFO sqlalchemy.engine.Engine ROLLBACK
```

---

## 4. Análise Comparativa

### 4.1. Comparação Lado a Lado: SQL Manual (Parte A) vs. SQL Gerado pelo ORM (Parte B)

#### A) Operações de Inserção (`INSERT`)

| Aspecto | Parte A — SQL Manual (`acesso_direto.py`) | Parte B — SQL Gerado pelo SQLAlchemy (`echo=True`) |
| :--- | :--- | :--- |
| **Comando SQL (`autores`)** | `INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)` | `INSERT INTO autores (nome, nacionalidade) VALUES (%(nome)s, %(nacionalidade)s)` |
| **Comando SQL (`livros`)** | `INSERT INTO livros (titulo, ano, autor_id) VALUES (%s, %s, %s)` | `INSERT INTO livros (titulo, ano, autor_id) VALUES (%(titulo)s, %(ano)s, %(autor_id)s)` |
| **Estilo de Parametrização** | Posicional (`format` / tupla): `('Dom Casmurro', 1899, 1)` | Nomeado (`pyformat` / dicionário): `{'titulo': 'A Hora da Estrela', 'ano': 1977, 'autor_id': 2}` |
| **Resolução da Chave Estrangeira** | Manual: captura explícita de `autor_id = cursor.lastrowid` entre os dois `cursor.execute()`. | Automática (*Unit of Work*): o ORM ordena os `INSERT`s topologicamente, captura a PK gerada (`2`) e popula `autor_id` antes do `COMMIT`. |

#### B) Operação de Consulta com Junção (`SELECT ... JOIN`)

**SQL Manual (Parte A):**
```sql
SELECT
    l.id,
    l.titulo,
    l.ano,
    a.nome AS autor_nome
FROM livros AS l
INNER JOIN autores AS a
    ON l.autor_id = a.id
ORDER BY l.id ASC
```

**SQL Real Gerado pelo ORM (Parte B — capturado via `echo=True`):**
```sql
SELECT
    livros.id,
    livros.titulo,
    livros.ano,
    livros.autor_id,
    autores_1.id AS id_1,
    autores_1.nome,
    autores_1.nacionalidade
FROM livros
LEFT OUTER JOIN autores AS autores_1
    ON autores_1.id = livros.autor_id
ORDER BY livros.id ASC
```

**Principais diferenças técnicas observadas na inspeção do log:**

1. **Projeção de Colunas:** Na Parte A, projetamos enxutamente apenas as **4 colunas** exigidas pela saída (`l.id`, `l.titulo`, `l.ano` e `a.nome`), reduzindo o tráfego de rede. Na Parte B, `select(Livro).options(joinedload(Livro.autor))` projetou todas as **7 colunas** das duas tabelas (`livros.*` e `autores.*`), pois o *Data Mapper* precisa hidratar objetos `Livro` e `Autor` completos e consistentes no *Identity Map* da `Session`.
2. **Tipo de `JOIN` (`INNER JOIN` vs. `LEFT OUTER JOIN`):** Na Parte A, escrevemos `INNER JOIN` sabendo que `livros.autor_id` é `NOT NULL`. O `joinedload()` do SQLAlchemy gera por padrão um `LEFT OUTER JOIN` para garantir semântica segura de carregamento de entidade raiz (nunca descartar instâncias da tabela principal caso uma relação seja opcional). No SQLAlchemy, é possível instruir explicitamente `joinedload(Livro.autor, innerjoin=True)` quando se deseja forçar `INNER JOIN`.
3. **Geração de Aliases:** Na Parte A, adotamos aliases curtos de domínio (`l`, `a`, `autor_nome`). Na Parte B, o compilador SQL do SQLAlchemy renomeou a tabela juntada para `autores AS autores_1` e desambiguou a chave primária repetida no conjunto de resultados como `autores_1.id AS id_1`, evitando colisão com `livros.id` e permitindo também auto-junções seguras.
4. **Sondagem Inicial do Dialeto e Ciclo de Vida da Transação:** O log do ORM revelou 3 consultas iniciais de metadados no primeiro checkout da conexão (`SELECT DATABASE()`, `SELECT @@sql_mode` e `SELECT @@lower_case_table_names`) e o encerramento limpo da transação somente-leitura via `ROLLBACK` ao fechar a `Session` (comportamento padrão PEP 249 para liberar locks antes de devolver a conexão ao *Connection Pool*).

### 4.2. Tabela Comparativa de Prós e Contras Observados na Prática

| Critério | Driver Direto (`mysql-connector-python`) | Framework ORM (`SQLAlchemy 2.0`) |
| :--- | :--- | :--- |
| **Produtividade** | **Menor em domínios grandes:** exige escrita manual de SQL, gerenciamento explícito de cursores, chaves geradas e mapeamento manual de tuplas. | **Alta:** persistência de grafos de objetos inteiros com `session.add()`, gerenciamento automático de FKs, transações e pool de conexões. |
| **Clareza e Manutenibilidade** | **Boa para queries isoladas**, mas espalha strings SQL pelo código e acopla índices posicionais de tuplas à ordem das colunas no `SELECT`. | **Excelente para regras de negócio:** código expressivo, fortemente tipado (`Mapped[T]`), autocompletar na IDE e refatoração centralizada em `models.py`. |
| **Curva de Aprendizado** | **Baixa:** basta dominar SQL padrão e os métodos essenciais da DB-API 2.0 (`connect`, `cursor`, `execute`, `fetchall`, `commit`). | **Moderada a Alta:** exige compreender ciclo de vida da `Session`, *Unit of Work*, estados de objetos (*Transient*, *Pending*, *Persistent*, *Detached*) e estratégias de *Loading*. |
| **Controle sobre o SQL e Performance** | **Total (máximo controle):** o SGBD executa exatamente as colunas, índices, `JOIN`s e otimizações escritas pelo engenheiro. | **Indireto:** requer inspeção de logs (`echo=True`) e ajuste explícito de opções (`joinedload`, `selectinload`, `load_only`) para evitar sobrecarga de colunas ou queries subótimas. |
| **Segurança e Portabilidade** | Segura **desde que** o desenvolvedor discipline-se a sempre usar parâmetros `%s` (nunca `f-strings`); SQL pode conter sintaxe específica do SGBD. | **Segurança nativa por padrão** (toda expressão gera *bind parameters* automaticamente) e alta portabilidade entre dialetos relacionais (MariaDB, PostgreSQL, SQLite). |

---

## 5. Prevenção do Problema N+1

### 5.1. O que é o Problema de Consultas N+1 no *Lazy Loading*

Em frameworks ORM, a estratégia padrão de carregamento de relacionamentos costuma ser o ***Lazy Loading*** (carregamento preguiçoso): quando executamos `select(Livro)` sem opções adicionais, o ORM busca inicialmente apenas os dados da tabela `livros` (**1 consulta inicial**, retornando $N$ livros).

Em seguida, ao iterar sobre os objetos em um laço `for livro in livros:` e acessar o atributo navegacional `livro.autor.nome`, o ORM detecta que o objeto `Autor` correspondente ainda não está em memória e dispara silenciosamente uma nova consulta individual (`SELECT ... FROM autores WHERE autores.id = %(pk_1)s`) para cada livro iterado (**mais $N$ consultas** — salvo apenas quando há repetição do mesmo autor já presente no *Identity Map* da sessão atual).

Em uma listagem com $N = 500$ livros de autores distintos, o *Lazy Loading* transformaria uma operação simples em **$1 + 500 = 501$ viagens de ida e volta (*round-trips*) de rede ao SGBD**, degradando severamente a latência e a vazão da aplicação.

### 5.2. Como o `joinedload(Livro.autor)` Eliminou o Problema N+1 na Prática

No script [`com_orm.py`](https://github.com/Felipe-edu34/dct2201-tarefa05-odbc-orm/blob/main/com_orm.py), aplicamos explicitamente a diretiva de **carregamento antecipado (*Eager Loading*)** via `.options(joinedload(Livro.autor))`:

```python
stmt = (
    select(Livro)
    .options(joinedload(Livro.autor))
    .order_by(Livro.id.asc())
)
livros = session.scalars(stmt).all()
```

Essa instrução alterou o plano de busca do SQLAlchemy para incluir um `LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id` na própria consulta principal, trazendo todas as colunas de `livros` e `autores` em **1 única ida ao banco de dados** ($O(1)$ consultas independentemente do valor de $N$).

A eliminação completa do problema `N+1` fica comprovada diretamente pelo **log real do `echo=True`** obtido na execução:

```text
2026-12-07 18:57:18,274 INFO sqlalchemy.engine.Engine SELECT livros.id, livros.titulo, livros.ano, livros.autor_id, autores_1.id AS id_1, autores_1.nome, autores_1.nacionalidade 
FROM livros LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id ORDER BY livros.id ASC
2026-12-07 18:57:18,275 INFO sqlalchemy.engine.Engine [generated in 0.00090s] {}

=== Livros Cadastrados (ORM + Eager Loading — Sem Consultas N+1 no Loop) ===
ID   | Título                       | Ano    | Autor
--------------------------------------------------------------------
1    | Dom Casmurro                 | 1899   | Machado de Assis
2    | A Hora da Estrela            | 1977   | Clarice Lispector
--------------------------------------------------------------------
Total de objetos hidratados: 2
2026-12-07 18:57:18,277 INFO sqlalchemy.engine.Engine ROLLBACK
```

Observa-se no registro de execução acima que, durante toda a iteração do laço `for` sobre os 2 livros de autores distintos (`Machado de Assis` e `Clarice Lispector`), ao avaliar `livro.autor.nome`, **nenhum comando `SELECT` adicional foi emitido pelo `sqlalchemy.engine.Engine`**: ambos os objetos `Autor` já haviam sido instanciados e vinculados em memória a partir da única consulta com `JOIN`.
