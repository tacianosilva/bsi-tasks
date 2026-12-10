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

---



### Padrão Arquitetural: Data Mapper

O SQLAlchemy, utilizado nesta atividade, adota principalmente o padrão arquitetural *Data Mapper* por meio de seu sistema ORM.

Esse padrão separa as classes que representam os dados da lógica responsável pela comunicação com o banco de dados. Assim, as classes `Autor` e `Livro` representam as entidades da aplicação, enquanto o SQLAlchemy realiza o mapeamento e a persistência dos objetos nas tabelas correspondentes.

Essa abordagem foi identificada na implementação porque as classes não precisam conter métodos próprios para realizar operações diretamente no banco. A inserção e a consulta dos registros são realizadas por meio da `Session`, responsável por intermediar a comunicação entre os objetos Python e o banco de dados.
