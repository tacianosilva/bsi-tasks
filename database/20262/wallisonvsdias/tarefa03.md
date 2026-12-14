# Tarefa 03 — Docker Compose, MariaDB e Administração de SGBD

## 1. Identificação e Repositório

- **Discente:** Wallison Valdemiro Silvino Dias
- **Matrícula:** 20250023771
- **Usuário no GitHub:** wallisonvsdias
- **E-mail acadêmico:** wallison.dias.711@ufrn.edu.br
- **Repositório pessoal público (DCT2201):** [https://github.com/wallisonvsdias/dct2201-banco-de-dados](https://github.com/wallisonvsdias/dct2201-banco-de-dados)
- **Artefatos da Tarefa 03 no repositório pessoal:**
  - [README.md](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/README.md)
  - [tarefa03/docker-compose.yml](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa03/docker-compose.yml)
  - [tarefa03/.env.example](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa03/.env.example)
  - [.gitignore](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/.gitignore)
  - [tarefa03/povoamento.sql](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa03/povoamento.sql)
  - [tarefa03/setup.sql](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa03/setup.sql)

---

## 2. Respostas às Perguntas Discursivas dos Passos Práticos

### Pergunta Discursiva 1
*Explique com suas palavras a diferença entre criar uma tabela (DDL) e inserir registros nessa tabela (DML). Se apagarmos uma tabela com um comando DDL (`DROP TABLE`), o que acontece com os dados que estavam dentro dela?*

**Resposta:**  
Criar uma tabela com **DDL** (*Data Definition Language*, como `CREATE TABLE`) define a **estrutura** do esquema relacional no catálogo do SGBD: nome da tabela, colunas, tipos de dados (`INT`, `VARCHAR`, `DECIMAL`), nulidade (`NOT NULL`), chaves primárias e chaves estrangeiras. Já inserir registros com **DML** (*Data Manipulation Language*, como `INSERT INTO`) atua sobre o **conteúdo** armazenado dentro dessa estrutura já existente, gravando tuplas (linhas) que obedecem às regras definidas na DDL.

Se executarmos `DROP TABLE nome_tabela`, o comando DDL remove **tanto a definição estrutural da tabela quanto todos os registros (linhas), índices e restrições** contidos nela. Diferentemente de um `DELETE` (que apenas remove linhas mantendo a estrutura intacta e pode ser revertido dentro de uma transação), o `DROP TABLE` realiza commit implícito no MariaDB e elimina a tabela e seus dados de forma permanente (salvo restauração por backup).

---

### Pergunta Discursiva 2
*Descreva com suas palavras o que aconteceu quando você tentou executar o comando `DROP TABLE autores` com a conta `app_biblioteca`. Por que o MariaDB recusou a operação com o erro 1142? De que forma essa restrição protege a integridade do banco de dados caso a aplicação web sofra uma invasão ou falha de programação?*

**Resposta:**  
Ao tentar executar `DROP TABLE autores` conectado como `app_biblioteca`, o MariaDB bloqueou imediatamente a instrução e retornou o erro:

```text
SQL Error [1142] [42000]: DROP command denied to user 'app_biblioteca'@'...' for table 'autores'
```

O erro **1142** ocorre porque a conta `'app_biblioteca'@'%'` recebeu apenas privilégios de manipulação de dados (`SELECT`, `INSERT`, `UPDATE`, `DELETE` em `biblioteca.*`), sem nenhum privilégio DDL (`DROP`, `ALTER`, `CREATE`).

Essa aplicação prática do **princípio do menor privilégio** protege a integridade estrutural do banco: mesmo que a aplicação web sofra uma vulnerabilidade (como *SQL Injection*) ou um bug grave que tente apagar ou alterar tabelas inteiras, a conta usada pela aplicação não tem autorização no SGBD para destruir o esquema, truncar/dropar tabelas ou criar novos usuários administrativos. O raio de impacto de um incidente fica contido às operações normais de dados.

---

### Pergunta Discursiva 3
*Por que os usuários foram criados com o host `'%'` em vez de `'localhost'`? Qual é o papel da rede interna do Docker nessa decisão técnica?*

**Resposta:**  
No MariaDB e no MySQL, a identidade de uma conta é composta pelo par `'usuario'@'host'`. Quando um usuário é restrito a `'localhost'`, o SGBD aceita conexões apenas por *socket UNIX* local ou pela interface de *loopback* (`127.0.0.1`) de dentro do próprio sistema onde o servidor `mariadbd` roda.

Na arquitetura com Docker Compose, o **MariaDB** e o **CloudBeaver** (ou uma aplicação web) executam em **contêineres isolados**, cada qual com seu próprio namespace de rede e seu próprio endereço IP dentro da rede *bridge* virtual criada pelo Docker Compose. Quando o CloudBeaver se conecta ao serviço `mariadb`, o tráfego chega ao contêiner do banco com o IP privado da sub-rede virtual do contêiner cliente — e nunca como `localhost`. Por isso, utiliza-se o curinga `'%'` (ou a máscara da sub-rede Docker, como `'172.%'`), autorizando conexões TCP originadas de outros contêineres na rede interna do Docker.

---

### Pergunta Discursiva 4
*Quantos autores e livros no total ficaram cadastrados na sua base após a execução da carga expandida? O que aconteceria se você tentasse inserir um livro cujo `autor_id` fosse 999 (um autor inexistente)? Qual regra do banco impede essa ação?*

**Resposta:**  
Após a carga inicial (4 autores e 5 livros) somada à carga expandida do arquivo `povoamento.sql` (10 novos autores e 26 novos livros), ficaram cadastrados no total **14 autores** e **31 livros**.

Se tentarmos inserir um livro com `autor_id = 999` (valor que não existe na coluna `autores.id`), o MariaDB **recusará a inserção** com o erro de violação de chave estrangeira (`SQL Error [1452] [23000]: Cannot add or update a child row: a foreign key constraint fails`). A regra que impede essa ação é a **restrição de integridade referencial** implementada pela `FOREIGN KEY (autor_id) REFERENCES autores(id)`, garantindo que não existam livros "órfãos" apontando para autores inexistentes.

---

### Pergunta Discursiva 5
*Analise as Consultas 4 e 5. Em linguagem simples, qual é a vantagem prática de dividir os dados em duas tabelas relacionadas (`autores` e `livros`) em vez de guardar o nome e o país do autor repetido dentro de cada linha da tabela de livros?*

**Resposta:**  
Dividir os dados em `autores` e `livros` (normalização) traz três vantagens práticas diretas:
1. **Eliminação de redundância e economia de armazenamento:** o nome, o país e o ano de nascimento do autor são gravados uma única vez em `autores`, enquanto cada livro armazena apenas o número inteiro `autor_id`.
2. **Prevenção de anomalias de atualização e inconsistência:** se o nome ou a grafia do país de um autor precisar de correção, basta atualizar uma única linha em `autores`; não há risco de metade dos livros ficar com "Brasil" e outra metade com "Brazil".
3. **Integridade nas consultas e agregações (Consultas 4 e 5):** agrupar por `autores.id` (como na Consulta 5 com `GROUP BY a.id, a.nome`) garante que autores homônimos não sejam misturados e que cada livro seja associado com precisão ao seu autor por meio do `JOIN`.

---

