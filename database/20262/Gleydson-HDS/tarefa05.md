# Tarefa 05 — Acesso a Dados: Driver Direto e ORM

## 1. Identificação Completa

- **Nome:** Gleydson Henrique Dantas da Silva
- **Matrícula:** 20250030954
- **GitHub:** [Gleydson-HDS](https://github.com/Gleydson-HDS)
- **Repositório pessoal:** [dct2201-banco-de-dados](https://github.com/Gleydson-HDS/dct2201-banco-de-dados)
- **Disciplina:** DCT2201 — Banco de Dados
- **Instituição:** UFRN — CERES
---
## 2. Resumo Conceitual

### Object-Relational Impedance Mismatch

O *Object-Relational Impedance Mismatch* (incompatibilidade objeto-relacional) representa a diferença entre a forma como os dados são organizados em bancos de dados relacionais e a maneira como são representados na programação orientada a objetos.

Enquanto os bancos relacionais utilizam tabelas, colunas, registros e chaves estrangeiras, a programação orientada a objetos trabalha com classes, atributos e relacionamentos entre objetos. Essa diferença pode dificultar a comunicação entre as duas estruturas, exigindo a conversão de dados durante o desenvolvimento.

O ORM (*Object-Relational Mapping*) busca resolver esse problema realizando o mapeamento entre as classes da aplicação e as tabelas do banco de dados, permitindo manipular os registros por meio de objetos Python, sem precisar escrever manualmente todas as instruções SQL.

### Diferença entre Driver Direto e ORM

O acesso direto por meio de um driver, como o MySQL Connector/Python, permite estabelecer uma conexão com o banco de dados e executar instruções SQL diretamente. Nesse modelo, o desenvolvedor possui maior controle sobre as consultas, mas precisa escrever manualmente comandos como `INSERT`, `SELECT`, `UPDATE` e `DELETE`, além de gerenciar os resultados retornados.

Já o ORM, como o SQLAlchemy, oferece uma camada de abstração que permite representar as tabelas do banco de dados por meio de classes Python. Dessa forma, operações de inserção, consulta e relacionamento entre registros podem ser realizadas utilizando objetos e métodos da biblioteca, que gera as instruções SQL correspondentes.

### Padrão Arquitetural: Data Mapper

O SQLAlchemy, utilizado nesta atividade, adota principalmente o padrão arquitetural *Data Mapper* por meio de seu sistema ORM.

Esse padrão separa as classes que representam os dados da lógica responsável pela comunicação com o banco de dados. Assim, as classes `Autor` e `Livro` representam as entidades da aplicação, enquanto o SQLAlchemy realiza o mapeamento e a persistência dos objetos nas tabelas correspondentes.

Essa abordagem foi identificada na implementação porque as classes não precisam conter métodos próprios para realizar operações diretamente no banco. A inserção e a consulta dos registros são realizadas por meio da `Session`, responsável por intermediar a comunicação entre os objetos Python e o banco de dados.

---

## 3. Códigos Desenvolvidos

Os códigos desenvolvidos nesta atividade estão disponíveis no repositório pessoal [dct2201-banco-de-dados](https://github.com/Gleydson-HDS/dct2201-banco-de-dados/tree/main/tarefa05), na pasta `tarefa05/`.

### 3.1. Parte A — Acesso Direto com MySQL Connector/Python

Na primeira parte da atividade, foi utilizado o MySQL Connector/Python para estabelecer uma conexão direta com o banco de dados MariaDB. As configurações de conexão são carregadas por meio do arquivo `.env`, utilizando a biblioteca `python-dotenv`.

**Trecho de conexão:**

```python
load_dotenv()

try:
    conexao = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = conexao.cursor()
```

Após estabelecer a conexão, foram executadas instruções SQL parametrizadas para inserir um autor e um livro associado a ele. O identificador do autor é recuperado por meio de `cursor.lastrowid` e utilizado na inserção do livro, garantindo o relacionamento entre os registros.

**Trecho de inserção:**

```python
sql_autor = """
    INSERT INTO autores (nome, nacionalidade)
    VALUES (%s, %s)
"""

dados_autor = ("Machado de Assis", "Brasileira")

cursor.execute(sql_autor, dados_autor)

autor_id = cursor.lastrowid

sql_livro = """
    INSERT INTO livros (titulo, ano, autor_id)
    VALUES (%s, %s, %s)
"""

dados_livro = ("Dom Casmurro", 1899, autor_id)

cursor.execute(sql_livro, dados_livro)

conexao.commit()
```

Para recuperar os dados, foi utilizada uma consulta SQL com `INNER JOIN`, relacionando as tabelas `livros` e `autores` por meio de suas chaves.

**Trecho da consulta:**

```python
sql_consulta = """
    SELECT livros.titulo, livros.ano, autores.nome
    FROM livros
    INNER JOIN autores
        ON livros.autor_id = autores.id
"""

cursor.execute(sql_consulta)

resultados = cursor.fetchall()
```

O código completo está disponível no arquivo [`acesso_direto.py`](https://github.com/Gleydson-HDS/dct2201-banco-de-dados/blob/main/tarefa05/acesso_direto.py).

### 3.2. Parte B — Mapeamento Objeto-Relacional com SQLAlchemy

Na segunda parte, foi utilizado o SQLAlchemy para realizar o mapeamento objeto-relacional. Inicialmente, a conexão com o banco de dados foi configurada por meio de `URL.create()` e `create_engine()`. A opção `echo=True` foi habilitada para registrar as instruções SQL executadas.

**Trecho de configuração da conexão:**

```python
url = URL.create(
    "mysql+mysqlconnector",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(url, echo=True)
```

As tabelas do banco de dados foram representadas pelas classes `Autor` e `Livro`, que herdam da classe base `Base`. Os atributos foram definidos utilizando `Mapped` e `mapped_column`, enquanto o relacionamento entre as entidades foi estabelecido com `relationship` e `back_populates`.

**Definição das entidades:**

```python
class Base(DeclarativeBase):
    pass

class Autor(Base):
    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    nome: Mapped[str] = mapped_column(
        String(120), nullable=False
    )

    nacionalidade: Mapped[str | None] = mapped_column(
        String(80)
    )

    livros: Mapped[list["Livro"]] = relationship(
        back_populates="autor"
    )

class Livro(Base):
    __tablename__ = "livros"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    titulo: Mapped[str] = mapped_column(
        String(180), nullable=False
    )

    ano: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    autor_id: Mapped[int] = mapped_column(
        ForeignKey("autores.id"), nullable=False
    )

    autor: Mapped["Autor"] = relationship(
        back_populates="livros"
    )
```

A inserção dos registros foi realizada por meio de objetos Python. O livro foi associado diretamente ao objeto `Autor`, e a sessão do SQLAlchemy ficou responsável por persistir os registros no banco de dados.

**Trecho de inserção:**

```python
with Session(engine) as session:

    novo_autor = Autor(
        nome="Clarice Lispector",
        nacionalidade="Brasileira"
    )

    novo_livro = Livro(
        titulo="A Hora da Estrela",
        ano=1977,
        autor=novo_autor
    )

    session.add(novo_autor)
    session.commit()
```

Por fim, foi realizada uma consulta utilizando `select()` e `joinedload()`, permitindo recuperar os livros juntamente com seus respectivos autores.

**Trecho da consulta:**

```python
consulta = select(Livro).options(
    joinedload(Livro.autor)
)

livros = session.scalars(consulta).all()

for livro in livros:
    print(f"Título: {livro.titulo}")
    print(f"Ano: {livro.ano}")
    print(f"Autor: {livro.autor.nome}")
```

O código completo, incluindo a configuração da conexão, as entidades e a execução das operações, está disponível no arquivo [`com_orm.py`](https://github.com/Gleydson-HDS/dct2201-banco-de-dados/blob/main/tarefa05/com_orm.py).

---

## 4. Análise Comparativa

A implementação das duas abordagens permitiu observar diferenças na forma de interagir com o banco de dados. Na Parte A, utilizando MySQL Connector/Python, as instruções SQL foram escritas manualmente pelo desenvolvedor. Já na Parte B, utilizando SQLAlchemy, as operações foram realizadas por meio de objetos Python, e as instruções SQL correspondentes foram geradas automaticamente pelo ORM.

### 4.1. Comparação entre o SQL Manual e o SQL Gerado pelo ORM

Na implementação com acesso direto, foi necessário escrever explicitamente os comandos SQL para inserir os registros nas tabelas `autores` e `livros`. Também foi necessário recuperar o identificador do autor por meio de `cursor.lastrowid`, para utilizá-lo na inserção do livro.

Na consulta dos dados, foi utilizado um `INNER JOIN` para relacionar as duas tabelas:

```sql
SELECT livros.titulo, livros.ano, autores.nome
FROM livros
INNER JOIN autores
    ON livros.autor_id = autores.id;
```

Na implementação com SQLAlchemy, essas operações foram realizadas por meio das classes `Autor` e `Livro`, utilizando objetos Python e a sessão do ORM. O relacionamento entre as entidades permitiu associar um livro diretamente ao objeto do autor, sem precisar recuperar e informar manualmente sua chave estrangeira.

A opção `echo=True` foi utilizada na criação do mecanismo de conexão para permitir a visualização das instruções SQL geradas pelo SQLAlchemy. Durante a execução, foi possível observar comandos `INSERT` para cadastrar os registros e uma consulta `SELECT` com `LEFT OUTER JOIN` para recuperar os livros e seus respectivos autores.

Embora a consulta da Parte A utilize `INNER JOIN` e a consulta gerada pelo ORM utilize `LEFT OUTER JOIN`, ambas permitem recuperar os livros e seus autores no cenário implementado. A diferença está na forma como a consulta é construída e no tipo de junção utilizado.

### 4.2. Vantagens e Desvantagens Observadas

**Acesso direto com MySQL Connector/Python:**

- **Produtividade:** exige mais trabalho manual, pois o desenvolvedor precisa escrever as instruções SQL e controlar a execução das operações.
- **Clareza:** permite visualizar diretamente os comandos enviados ao banco de dados, facilitando a compreensão do que está sendo executado.
- **Curva de aprendizado:** exige conhecimento de SQL e de conceitos relacionados à conexão, execução de consultas e manipulação dos resultados.
- **Controle sobre as consultas:** oferece maior controle sobre as instruções SQL, permitindo definir precisamente os comandos e os relacionamentos utilizados.

**Mapeamento objeto-relacional com SQLAlchemy:**

- **Produtividade:** facilita o desenvolvimento, pois permite realizar operações por meio de objetos Python, reduzindo a necessidade de escrever SQL manualmente.
- **Clareza:** permite representar as entidades e seus relacionamentos diretamente por meio de classes e atributos.
- **Curva de aprendizado:** exige compreender os conceitos do ORM, como mapeamento de entidades, relacionamentos, sessões e estratégias de carregamento.
- **Controle sobre as consultas:** oferece abstração e praticidade, mas pode exigir configurações adicionais quando se deseja controlar detalhadamente o SQL gerado.

### 4.3. Considerações Finais

Com a realização da atividade, foi possível perceber que as duas abordagens atendem à necessidade de comunicação com bancos de dados relacionais, mas apresentam características diferentes.

O acesso direto proporciona maior controle sobre as instruções SQL, sendo uma alternativa interessante quando é necessário definir precisamente as consultas executadas. Por outro lado, o ORM oferece maior abstração e produtividade, principalmente em aplicações que possuem diversas entidades e relacionamentos.

Na prática, o SQLAlchemy facilitou a manipulação dos registros por meio de objetos Python, enquanto o MySQL Connector/Python proporcionou uma compreensão mais direta das operações SQL executadas no banco de dados. Dessa forma, a escolha entre as abordagens depende das necessidades da aplicação e do nível de controle desejado pelo desenvolvedor.

---

### 5. Prevenção do Problema N+1

O problema N+1 ocorre quando uma consulta inicial recupera vários registros e, posteriormente, o sistema executa uma nova consulta ao banco de dados para cada registro, a fim de obter informações relacionadas.

Para evitar esse comportamento, foi utilizado o recurso `joinedload()` do SQLAlchemy:

```python
consulta = select(Livro).options(
    joinedload(Livro.autor)
)

livros = session.scalars(consulta).all()
