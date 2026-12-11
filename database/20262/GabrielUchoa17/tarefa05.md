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
