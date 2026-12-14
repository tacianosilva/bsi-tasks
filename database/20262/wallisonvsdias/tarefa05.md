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

