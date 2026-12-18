# Tarefa 05 - Acesso a Dados: Driver Direto e Mapeamento Objeto-Relacional (ORM)

- **Disciplina:** DCT2201 - Banco de Dados (UFRN)
- **Discente:** Jaine Souza (`JaineSouz`)
- **Issue:** #638
- **Repositório Pessoal (códigos executáveis):** [JaineSouz/dct2201-banco-de-dados (pasta `Tarefa 05`)](https://github.com/JaineSouz/dct2201-banco-de-dados)

---

## 1. Cenário e Ambiente Utilizado

Para a prática, foi reutilizado o banco de dados **`biblioteca`** em execução no contêiner Docker **`lab-mariadb`** (`mariadb:11`, porta `3307` mapeada no host), contendo as tabelas **`autores`** e **`livros`** em relacionamento **1:N** com chave estrangeira (`livros.autor_id -> autores.id`).

- **Linguagem:** Python 3.14.4
- **Driver direto (Parte A):** `mysql-connector-python==26.10.0`
- **Framework ORM (Parte B):** `SQLAlchemy==2.1.10`
- **Gerenciamento de variáveis de ambiente:** `python-dotenv==1.2.4` (arquivo `.env` fora do controle de versão)

---

## 2. Parte A — Acesso Direto com Driver Relacional

Na Parte A (`parte_a_driver_direto.py`), a aplicação se conecta diretamente ao MariaDB usando `mysql.connector.connect(...)` com cursor em modo dicionário (`dictionary=True`) e controle explícito de transação (`commit()` em caso de sucesso e `rollback()` em caso de exceção).

### 2.1 Inserção com SQL Parametrizado (Prevenção contra SQL Injection)

Para inserir um novo autor e um livro vinculado, foram utilizados *placeholders* `%s`, permitindo que o driver faça o *binding* seguro dos valores sem interpolação direta de strings:

```python
sql_autor = (
    "INSERT INTO autores (nome, pais, ano_nascimento) "
    "VALUES (%s, %s, %s)"
)
dados_autor = ("Clarice Lispector", "Brasil", 1920)
cursor.execute(sql_autor, dados_autor)
autor_id = cursor.lastrowid

sql_livro = (
    "INSERT INTO livros (titulo, ano_publicacao, preco, autor_id) "
    "VALUES (%s, %s, %s, %s)"
)
dados_livro = ("A Hora da Estrela", 1977, 42.90, autor_id)
cursor.execute(sql_livro, dados_livro)
livro_id = cursor.lastrowid
```

### 2.2 Consulta Relacional com `INNER JOIN`

Em seguida, foi executada uma consulta relacionando `livros` e `autores`:

```sql
SELECT
    l.id AS livro_id,
    l.titulo,
    l.ano_publicacao,
    l.preco,
    a.nome AS autor_nome,
    a.pais AS autor_pais
FROM livros l
INNER JOIN autores a ON l.autor_id = a.id
ORDER BY l.id
```

### 2.3 Saída Observada na Execução

```text
Inserção concluída com sucesso! Autor ID=16, Livro ID=37

=== Catálogo de Livros (INNER JOIN - Driver Direto) ===
[1] Dom Casmurro (1899) - R$ 43.89 | Autor: Machado de Assis (Brasil)
[2] Memórias Póstumas de Brás Cubas (1881) - R$ 45.00 | Autor: Machado de Assis (Brasil)
[3] A Hora da Estrela (1977) - R$ 32.50 | Autor: Clarice Lispector (Brasil)
...
[35] O Homem que Ri (1869) - R$ 48.90 | Autor: Victor Hugo (França)
[37] A Hora da Estrela (1977) - R$ 42.90 | Autor: Clarice Lispector (Brasil)
```

---

## 3. Parte B — Mapeamento com Framework ORM (SQLAlchemy)

Na Parte B (`models.py` e `parte_b_orm.py`), as tabelas foram mapeadas declarativamente utilizando a API tipada do **SQLAlchemy 2.x** (`DeclarativeBase`, `Mapped`, `mapped_column` e `relationship`).

### 3.1 Mapeamento Declarativo 1:N (`Autor` ↔ `Livro`)

```python
class Autor(Base):
    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    pais: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    ano_nascimento: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    livros: Mapped[List["Livro"]] = relationship(
        back_populates="autor",
        cascade="all, delete-orphan",
    )


class Livro(Base):
    __tablename__ = "livros"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    titulo: Mapped[str] = mapped_column(String(150), nullable=False)
    ano_publicacao: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    preco: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2), nullable=True)
    autor_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("autores.id"),
        nullable=True,
    )

    autor: Mapped[Optional[Autor]] = relationship(back_populates="livros")
```

### 3.2 Inserção de Objetos Vinculados e Log de SQL (`echo=True`)

Ao criar a `engine` com `create_engine(url, echo=True)`, todo comando SQL gerado pelo ORM é impresso no terminal. Ao persistir um objeto `Autor` contendo uma lista de objetos `Livro` (`session.add(novo_autor)` + `session.commit()`), o SQLAlchemy resolveu automaticamente a chave estrangeira `autor_id=17` e realizou inserção em lote para os livros:

```text
INFO sqlalchemy.engine.Engine INSERT INTO autores (nome, pais, ano_nascimento) VALUES (%(nome)s, %(pais)s, %(ano_nascimento)s)
INFO sqlalchemy.engine.Engine [generated in 0.00400s] {'nome': 'Machado de Assis', 'pais': 'Brasil', 'ano_nascimento': 1839}
INFO sqlalchemy.engine.Engine INSERT INTO livros (titulo, ano_publicacao, preco, autor_id) VALUES (%(titulo__0)s, %(ano_publicacao__0)s, %(preco__0)s, %(autor_id__0)s), (%(titulo__1)s, %(ano_publicacao__1)s, %(preco__1)s, %(autor_id__1)s) RETURNING livros.id, livros.id AS id__1
INFO sqlalchemy.engine.Engine [generated in 0.00139s (insertmanyvalues) 1/1 (ordered)] {'autor_id__0': 17, 'ano_publicacao__0': 1899, 'preco__0': Decimal('39.90'), 'titulo__0': 'Dom Casmurro', 'autor_id__1': 17, 'ano_publicacao__1': 1881, 'preco__1': Decimal('44.50'), 'titulo__1': 'Memórias Póstumas de Brás Cubas'}
INFO sqlalchemy.engine.Engine COMMIT
```

### 3.3 Carregamento Antecipado (*Eager Loading*) evitando o Problema N+1

Sem *Eager Loading* (*Lazy Loading* padrão), iterar sobre $N$ livros acessando `livro.autor.nome` dispararia 1 consulta para listar os livros e $N$ consultas adicionais para buscar cada autor. Utilizando `joinedload(Livro.autor)`:

```python
stmt = (
    select(Livro)
    .options(joinedload(Livro.autor))
    .order_by(Livro.id)
)
livros = session.scalars(stmt).all()
```

O log do SQLAlchemy confirmou que todos os livros e seus respectivos autores foram recuperados em **apenas uma consulta SQL** com `LEFT OUTER JOIN`:

```sql
SELECT livros.id, livros.titulo, livros.ano_publicacao, livros.preco, livros.autor_id,
       autores_1.id AS id_1, autores_1.nome, autores_1.pais, autores_1.ano_nascimento
FROM livros LEFT OUTER JOIN autores AS autores_1 ON autores_1.id = livros.autor_id
ORDER BY livros.id
```

Saída obtida ao final da consulta:

```text
=== Catálogo de Livros (Eager Loading com joinedload - ORM) ===
[1] Dom Casmurro (1899) - R$ 43.89 | Autor: Machado de Assis (Brasil)
...
[37] A Hora da Estrela (1977) - R$ 42.90 | Autor: Clarice Lispector (Brasil)
[38] Dom Casmurro (1899) - R$ 39.90 | Autor: Machado de Assis (Brasil)
[39] Memórias Póstumas de Brás Cubas (1881) - R$ 44.50 | Autor: Machado de Assis (Brasil)
```

---

## 4. Comparação: Driver Direto vs. ORM

| Critério | Driver Direto (`mysql-connector-python`) | ORM (`SQLAlchemy`) |
|---|---|---|
| **Nível de abstração** | Baixo: trabalha diretamente com strings SQL e linhas/dicionários. | Alto: trabalha com classes, atributos e relacionamentos em objetos Python. |
| **Controle sobre o SQL** | Total e explícito sobre cada cláusula, índice e `JOIN`. | Abstrato, exigindo atenção a recursos como `joinedload`/`selectinload` e inspeção via `echo=True`. |
| **Produtividade em CRUD** | Exige escrita manual de `INSERT`, `SELECT`, `UPDATE` e mapeamento para objetos. | Alta: gerencia chaves estrangeiras, transações e mapeamento de objetos automaticamente. |
| **Segurança (SQL Injection)** | Segura quando se usa consultas parametrizadas (`%s`). | Segura por padrão, pois gera consultas parametrizadas internamente. |
| **Desempenho e N+1** | Sem risco oculto de N+1, pois cada consulta é escrita explicitamente. | Pode sofrer com N+1 em *Lazy Loading*; resolvido com *Eager Loading* (`joinedload`). |
| **Quando escolher** | Relatórios analíticos complexos, consultas muito otimizadas ou microserviços simples. | Aplicações de domínio rico com múltiplas entidades relacionadas e manutenção contínua. |
