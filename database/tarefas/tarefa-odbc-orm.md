# Tarefa 05 - Acesso a Dados: Driver Direto (ODBC/DB-API/JDBC) e Mapeamento Objeto-Relacional (ORM)

Disciplina: DCT2201 - Banco de Dados  
Semestre: 2026.2  
Docente: Prof. Taciano Silva  

---

## 1. Identificação e Objetivos

Esta atividade prática tem como objetivo consolidar os conhecimentos adquiridos sobre a camada de persistência em aplicações reais, comparando duas abordagens fundamentais: o **acesso direto via driver relacional** (ODBC, DB-API, JDBC ou drivers nativos) e o **Mapeamento Objeto-Relacional (ORM)**.

### Objetivos de Aprendizagem
- Compreender na prática a incompatibilidade de impedância objeto-relacional (*Object-Relational Impedance Mismatch*).
- Conectar uma aplicação em qualquer linguagem de programação ao SGBD relacional (MariaDB ou PostgreSQL) via driver direto, escrevendo instruções SQL parametrizadas seguras.
- Utilizar um framework ORM moderno (ex.: SQLAlchemy, Django ORM, Prisma, TypeORM, Hibernate) para modelar entidades e mapear relacionamentos estruturais (1:1, 1:N ou N:M).
- Realizar operações de inserção (com integridade referencial) e consultas com junção (*Eager Loading*), comparando legibilidade, produtividade, segurança e geração de consultas SQL.
- Versionar scripts e programas em repositório pessoal público no GitHub e submeter o relatório técnico em Markdown via Pull Request no repositório da turma (`bsi-tasks`).

---

## 2. Cenário e Esquema Relacional

A atividade reutiliza o esquema do banco de dados `biblioteca` trabalhado na Tarefa 03 e nas Aulas 32 e 33 (ou um esquema equivalente com relacionamento `1:N` entre duas entidades relacionadas, como `autores` e `livros`):

```sql
CREATE DATABASE IF NOT EXISTS biblioteca CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE biblioteca;

CREATE TABLE IF NOT EXISTS autores (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  nome          VARCHAR(120) NOT NULL,
  nacionalidade VARCHAR(80)
);

CREATE TABLE IF NOT EXISTS livros (
  id       INT AUTO_INCREMENT PRIMARY KEY,
  titulo   VARCHAR(180) NOT NULL,
  ano      INT NOT NULL,
  autor_id INT NOT NULL,
  CONSTRAINT fk_livros_autores FOREIGN KEY (autor_id) 
    REFERENCES autores(id) 
    ON DELETE CASCADE
);
```

> **Dica de Infraestrutura:** Você pode reaproveitar o contêiner Docker do SGBD provisionado na Tarefa 03 (`docker compose up -d mariadb`).

---

## 3. Repositório Pessoal e Repositório da Turma

A entrega é dividida em dois locais:

1. **Repositório Pessoal Público (GitHub):**
   - Onde residem os arquivos de código-fonte (`.py`, `.ts`, `.js`, `.java`, etc.), arquivos de configuração do ORM (ex.: `schema.prisma` ou migrações) e instruções de execução no `README.md`.
2. **Repositório da Disciplina (`bsi-tasks`):**
   - No `bsi-tasks`, você abre um Pull Request contendo **exclusivamente o arquivo de relatório em Markdown** no caminho:  
     `database/20262/<username>/tarefa05.md`

---

## 4. Roteiro Prático da Atividade

Escolha uma linguagem de programação da sua preferência (ex.: Python, TypeScript, JavaScript, Java, C#, Go, PHP):

### Parte A — Acesso Direto com Driver (ODBC / DB-API / JDBC / Driver Nativo)
1. Escolha o driver de banco de dados da sua linguagem (ex.: `mysql-connector-python` ou `psycopg` em Python; `mysql2` ou `pg` em Node.js; `mysql-connector-j` em Java; `pyodbc` com ODBC).
2. Escreva um script (ex.: `acesso_direto.py` ou `direct.ts`) que:
   - Conecte ao banco de dados com usuário do banco (evite usar `root` diretamente na aplicação).
   - Insira 1 novo autor e 1 novo livro associado usando **SQL parametrizado** (proteção contra SQL Injection).
   - Realize uma consulta com `INNER JOIN` trazendo o título do livro, o ano e o nome do autor, imprimindo os resultados.

### Parte B — Mapeamento com Framework ORM
1. Escolha um framework ORM compatível com a linguagem escolhida (ex.: SQLAlchemy ou Django ORM em Python; Prisma ou TypeORM em TypeScript/JavaScript; Hibernate em Java; Entity Framework em C#).
2. Modele as entidades `Autor` e `Livro` com o relacionamento `1:N` mapeado declarativamente.
3. Escreva um script utilizando o ORM (ex.: `com_orm.py` ou `orm.ts`) que:
   - Insira 1 novo autor e 1 novo livro em uma operação vinculada de objetos.
   - Realize a consulta trazendo os livros e os dados do autor com carregamento antecipado (*Eager Loading* — ex.: `joinedload`, `select_related`, `include`), evitando o problema N+1.
   - Ative o modo de log de SQL do ORM (ex.: `echo=True` no SQLAlchemy ou `log: ['query']` no Prisma) para visualizar a consulta gerada.

---

## 5. Estrutura do Relatório (`tarefa05.md`)

O seu arquivo `database/20262/<username>/tarefa05.md` deve conter as seguintes seções estruturadas:

1. **Identificação Completa:** Nome, matrícula, usuário do GitHub e link do seu **repositório pessoal**.
2. **Resumo Conceitual:**
   - O que é o *Object-Relational Impedance Mismatch* e qual problema o ORM busca resolver.
   - A diferença entre o driver direto (ODBC/DB-API/JDBC) e o framework ORM.
   - O padrão arquitetural adotado pelo ORM escolhido (*Active Record* ou *Data Mapper*) com justificativa.
3. **Códigos Desenvolvidos (com blocos de código e links para o repositório pessoal):**
   - Trechos do código de conexão e execução direta (Parte A).
   - Definição das classes/esquema das entidades no ORM e o script de execução (Parte B).
4. **Análise Comparativa:**
   - Comparação do SQL manual escrito na Parte A com o SQL gerado automaticamente pelo ORM na Parte B (inspeção do log).
   - Prós e contras observados na prática (produtividade, clareza, curva de aprendizado, controle sobre a consulta).
5. **Prevenção do Problema N+1:**
   - Explicação de como o seu código no ORM garantiu que o autor fosse carregado sem disparar consultas extras em loop.

---

## 6. Fluxo de Entrega Git/GitHub (Obrigatório)

1. **Crie a issue** no repositório original `tacianosilva/bsi-tasks` com o título:  
   `"Tarefa 05 - ODBC e ORM - <username>"` e guarde o **ID da issue** (ex.: `#450`).
2. Atualize o seu fork a partir da `main` do repositório original (`git checkout main && git pull upstream main`).
3. Crie uma branch específica a partir da `main` atualizada:  
   `git checkout -b tarefa05/<username>`  
   *(Atenção: nunca ramifique a partir de branches de tarefas anteriores).*
4. Crie o arquivo `database/20262/<username>/tarefa05.md`.
5. Faça **commits pequenos e atômicos**, sempre incluindo o ID da issue na mensagem:  
   `git commit -m "docs(tarefa05): adiciona secoes de comparacao ODBC e ORM #<id_issue>"`
6. Envie a branch para o seu fork: `git push origin tarefa05/<username>`.
7. Abra o **Pull Request** no GitHub (`tarefa05/<username>` → `main` do `bsi-tasks`).
8. No **SIGAA**, submeta:
   - O link do Pull Request aberto no `bsi-tasks`.
   - O link do seu repositório pessoal público.
