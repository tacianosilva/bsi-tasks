# Tarefa 05 - ODBC e ORM

**Disciplina:** DCT2201 - Banco de Dados  
**Aluno:** Isabelle Cavalcanti da Silva  
**Usuário GitHub:** Isabellecavalcant

## 1. Objetivo

Implementar o acesso a um banco de dados relacional utilizando um driver e desenvolver o mapeamento objeto-relacional (ORM), aplicando os conceitos de inserção parametrizada, consultas com junção, relacionamentos entre entidades e carregamento antecipado de dados.

## 2. Tecnologias utilizadas

- Python;
- MariaDB 11.8;
- MySQL Connector/Python;
- SQLAlchemy;
- Docker.

## 3. Implementação

### Parte A - Acesso ao banco de dados por driver

Foi utilizado o MySQL Connector/Python para conectar a aplicação Python ao banco de dados MariaDB.

A implementação realiza operações de inserção com parâmetros, evitando a concatenação direta de valores nas instruções SQL. Também executa consultas utilizando `INNER JOIN` para relacionar livros e autores.

O código contempla o gerenciamento da conexão, confirmação das transações e tratamento de erros com rollback.

### Parte B - Mapeamento objeto-relacional

Foi utilizado o SQLAlchemy para mapear as entidades `Autor` e `Livro`, estabelecendo um relacionamento de um para muitos: um autor pode possuir vários livros.

O relacionamento foi configurado com `relationship` e `back_populates`. Para evitar o problema de consultas N+1, foi utilizado o carregamento antecipado com `selectinload`.

A opção `echo=True` foi habilitada para registrar as instruções SQL executadas e permitir a observação do comportamento do ORM.

## 4. Estrutura do banco de dados

O banco de dados utilizado foi `biblioteca`, contendo as tabelas:

- `autores`: identificador, nome, país e ano de nascimento;
- `livros`: identificador, título, ano de publicação, preço e identificador do autor.

A tabela `livros` possui uma chave estrangeira que referencia `autores`.

Foram utilizados 16 autores e 32 livros para os testes.

## 5. Testes realizados

Foram realizados testes de compilação dos arquivos Python, verificação das dependências e execução dos programas de driver e ORM.

Os testes de execução foram concluídos com sucesso. No ORM, os registros relacionados foram carregados utilizando `selectinload`, evitando consultas individuais para cada autor.

## 6. Repositório da implementação

O código-fonte, as dependências e as instruções de execução estão disponíveis no repositório pessoal:

https://github.com/Isabellecavalcant/dct2201-banco-de-dados/tree/main/tarefa05

## 7. Conclusão

A atividade permitiu aplicar duas formas de interação entre Python e um banco de dados relacional. A implementação com driver possibilitou executar instruções SQL diretamente, enquanto o SQLAlchemy permitiu trabalhar com entidades e relacionamentos por meio do mapeamento objeto-relacional.
