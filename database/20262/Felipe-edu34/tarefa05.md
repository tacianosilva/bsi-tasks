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
