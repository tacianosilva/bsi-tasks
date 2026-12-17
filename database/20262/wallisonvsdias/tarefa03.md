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

## 3. Respostas Dissertativas Conceituais

### Questão a
*Por que uma aplicação comercial nunca deve se conectar ao banco de dados utilizando o usuário `root`? O que pode ocorrer com o servidor de banco de dados caso as credenciais do usuário da aplicação sejam vazadas?*

**Resposta:**  
O usuário `root` possui controle irrestrito (*superuser*) sobre toda a instância do SGBD: pode ler, modificar e excluir qualquer banco de dados no servidor, alterar estruturas (DDL), criar/excluir usuários, conceder privilégios e encerrar processos. Se uma aplicação comercial se conectar como `root` e sofrer um vazamento de credenciais (por exposição de arquivo de configuração, logs ou *SQL Injection*), um atacante passa a ter domínio completo sobre todos os bancos hospedados naquela instância — podendo exfiltrar dados sensíveis de múltiplos sistemas, apagar bases inteiras (ou sequestrá-las mediante *ransomware*), criar contas *backdoor* e comprometer a disponibilidade do servidor.

---

### Questão b
*Qual é a diferença fundamental entre privilégios DDL (Data Definition Language) e DML (Data Manipulation Language)? Por que é uma boa prática de segurança separá-los em contas de usuários distintas?*

**Resposta:**  
- **Privilégios DDL** (`CREATE`, `ALTER`, `DROP`, `INDEX`) autorizam modificações na **arquitetura e estrutura lógica** do banco de dados (esquemas, tabelas, colunas, chaves e índices).
- **Privilégios DML** (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) autorizam exclusivamente operações sobre os **registros (dados)** dentro das estruturas já definidas.

Separar esses privilégios em contas distintas — usando uma conta administrativa ou de *migrations* (com DDL restrito ao momento de deploy) e uma conta de execução da aplicação (apenas com DML mínimo necessário, ou até somente `SELECT` para relatórios) — implementa a **segregação de funções** e reduz drasticamente a superfície de ataque em tempo de execução.

---

### Questão c
*Por que o arquivo `.env.example` deve ser commitado no repositório de código enquanto o arquivo `.env` nunca deve ser versionado? Quais são os riscos e consequências práticas de comitar credenciais reais em um repositório público no GitHub?*

**Resposta:**  
O arquivo `.env.example` documenta o **contrato de configuração** do projeto (quais variáveis são esperadas e qual o formato de cada uma), usando valores fictícios ou genéricos para que outros desenvolvedores saibam configurar seu ambiente local. Já o `.env` armazena **segredos reais** (senhas, chaves de API, strings de conexão).

Se um `.env` com credenciais reais for commitado em um repositório público no GitHub, bots automatizados que monitoram continuamente commits públicos capturam as senhas em questão de segundos. Mesmo que o arquivo seja apagado em um commit posterior, os segredos permanecem gravados no histórico do Git, exigindo **rotação imediata de todas as senhas/chaves** e limpeza do histórico, sob risco de invasão, vazamento de dados (LGPD) e comprometimento da infraestrutura.

---

### Questão d
*O uso do arquivo `.env` e a inclusão no `.gitignore` eliminam por completo todos os riscos de segurança de credenciais em um ambiente de desenvolvimento e produção? Justifique sua resposta considerando que o arquivo permanece armazenado em texto puro no sistema de arquivos do servidor.*

**Resposta:**  
**Não.** O `.env` combinado ao `.gitignore` resolve o risco de vazamento via **controle de versão (Git)**, mas não elimina outros vetores de risco porque o arquivo continua salvo em **texto puro (plaintext)** no disco local ou no servidor:
- Qualquer processo, usuário ou atacante que obtenha acesso de leitura ao sistema de arquivos do servidor (ou a backups mal protegidos, imagens Docker construídas por engano com `COPY . .`, ou listagem de variáveis via `/proc`/dumps de diagnóstico) conseguirá ler as senhas diretamente.
- Em ambientes de produção maduros, recomenda-se aplicar permissões restritas de sistema operacional (`chmod 600`), evitar copiar `.env` para dentro de imagens Docker e utilizar cofres de segredos (*Secret Managers*, como Vault, AWS Secrets Manager ou Docker/Kubernetes Secrets) com criptografia em repouso, auditoria de acesso e rotação automática.

---

### Questão e
*O que é um contêiner e quais são as principais vantagens de utilizar o Docker para provisionar ambientes de banco de dados em atividades didáticas de graduação em comparação com a instalação manual do SGBD diretamente no sistema operacional do computador do aluno?*

**Resposta:**  
Um **contêiner** é uma unidade leve e padronizada de execução que empacota uma aplicação e todas as suas dependências (bibliotecas, binários e configurações) utilizando recursos de isolamento do kernel do sistema operacional (*namespaces* e *cgroups*), compartilhando o kernel do host sem a sobrecarga de virtualizar um sistema operacional completo como numa máquina virtual tradicional.

Na graduação, usar Docker para provisionar SGBDs traz vantagens claras frente à instalação manual:
1. **Padronização e reprodutibilidade ("funciona na minha máquina"):** todos os alunos e o docente utilizam exatamente a mesma versão do SGBD (`mariadb:11`) e da ferramenta web (`cloudbeaver`), independentemente de usarem Linux, Windows ou macOS.
2. **Isolamento e limpeza:** não suja o sistema operacional com serviços em segundo plano permanentes nem gera conflito com outras versões já instaladas (basta alterar a porta mapeada no `.env`).
3. **Agilidade para criar, resetar e destruir:** um comando (`docker compose up -d`) sobe toda a pilha em segundos, e `docker compose down -v` permite recomeçar o laboratório do zero facilmente.

---

## 4. Desafios Realizados

### Bloco A: Docker e Infraestrutura de Ambiente

#### Desafio 1 — Alteração de porta do SGBD
1. No arquivo `.env`, alterou-se a variável de porta do host para `MARIADB_PORT=3307`.
2. Executou-se a recriação do contêiner sem apagar o volume de dados:
   ```bash
   docker compose up -d
   ```
3. **Conexão no CloudBeaver:** Mesmo com a porta do host alterada para `3307` (usada por clientes externos ao Docker, como scripts no host ou DBeaver desktop em `127.0.0.1:3307`), a conexão do **CloudBeaver** que roda dentro da rede interna do Docker Compose **continua apontando para o host `mariadb` na porta `3306`**. Isso ocorre porque `"${MARIADB_PORT:-3306}:3306"` altera apenas o mapeamento na máquina host (`3307`), enquanto o processo `mariadbd` dentro do contêiner segue escutando internamente na porta padrão `3306`.

#### Desafio 2 — Dois ambientes simultâneos
Para executar duas instâncias paralelas sem conflito:
- Utilizaram-se duas pastas distintas (ex.: `ambiente_a/` e `ambiente_b/`), cada uma com seu `.env` e seu `docker-compose.yml`.
- Garantiram-se **portas distintas no host** no `.env` de cada pasta (ex.: `MARIADB_PORT=3306`, `CLOUDBEAVER_PORT=8978` no Ambiente A; `MARIADB_PORT=3308`, `CLOUDBEAVER_PORT=8979` no Ambiente B).
- Definiram-se **`container_name` distintos** (ou omitiu-se `container_name` para o Compose prefixar automaticamente com o nome do projeto/diretório) e **volumes nomeados distintos** (`mariadb_data_a` e `mariadb_data_b`), impedindo colisão de nomes de contêineres, redes ou dados em `/var/lib/mysql`.

#### Desafio 3 — Persistência do volume e alteração de senha de root
Ao alterar `MARIADB_ROOT_PASSWORD` no `.env` após o primeiro boot e rodar `docker compose up -d`, o login com a nova senha falha enquanto a senha antiga continua válida.
- **Por que isso ocorre:** O script de *entrypoint* oficial da imagem `mariadb:11` só inicializa o usuário `root` com a senha de `MARIADB_ROOT_PASSWORD` quando o diretório `/var/lib/mysql` (montado no volume `mariadb_data`) está **vazio** na primeira inicialização. Quando o volume já existe, o entrypoint preserva o banco de usuários `mysql.global_priv` existente.
- **Os dois caminhos possíveis para alterar a senha:**
  1. **Via SQL no banco em execução (preservando os dados):** autenticar com a senha antiga e executar:
     ```sql
     ALTER USER 'root'@'localhost' IDENTIFIED BY 'NovaSenhaForte2026!';
     ALTER USER 'root'@'%' IDENTIFIED BY 'NovaSenhaForte2026!';
     FLUSH PRIVILEGES;
     ```
     (e atualizar o `.env` para manter consistência documental).
  2. **Destruindo e recriando o volume (ambiente limpo, apaga os dados):**
     ```bash
     docker compose down -v
     docker compose up -d
     ```

#### Desafio 4 — Comportamento da validação estrita (`:?`)
Ao remover temporariamente o `.env` (ou omitir `MARIADB_ROOT_PASSWORD`) e executar o Compose (`docker compose up -d` / `docker compose config`), o Docker Compose aborta imediatamente antes de criar qualquer contêiner exibindo a seguinte mensagem exata:

```text
error while interpolating services.mariadb.environment.MARIADB_ROOT_PASSWORD: required variable MARIADB_ROOT_PASSWORD is missing a value: defina MARIADB_ROOT_PASSWORD no arquivo .env
```

**Importância em ambientes profissionais:** O modificador `:?` implementa o princípio *fail-fast* (falhar rápido e explicitamente). Em produção ou CI/CD, é preferível interromper o deploy imediatamente quando um segredo obrigatório está ausente do que subir um serviço com senha vazia, padrão previsível ou comportamento silenciosamente inseguro.

#### Desafio 5 — Inspeção de variáveis no compose
Executando `docker compose config`, o Compose resolve o `.env` e exibe o manifesto final interpolado. Três variáveis resolvidas observadas na saída:
1. `MARIADB_ROOT_PASSWORD` $\rightarrow$ resolvida para a senha definida no `.env` em `services.mariadb.environment.MARIADB_ROOT_PASSWORD`.
2. `MARIADB_DATABASE` $\rightarrow$ resolvida para `labdb` em `services.mariadb.environment.MARIADB_DATABASE`.
3. `MARIADB_PORT` $\rightarrow$ resolvida para `"3306:3306"` (ou `"3307:3306"` após o Desafio 1) em `services.mariadb.ports[0].published` (além de `CLOUDBEAVER_PORT` resolvida para `8978`).

---

### Bloco B: Modelagem e Consultas SQL Básicas

#### Desafio 6 — Criação da tabela de empréstimos
```sql
USE biblioteca;

CREATE TABLE IF NOT EXISTS emprestimos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  livro_id INT NOT NULL,
  data_emprestimo DATE NOT NULL,
  devolvido BOOLEAN NOT NULL DEFAULT FALSE,
  CONSTRAINT fk_emprestimos_livro
    FOREIGN KEY (livro_id) REFERENCES livros(id)
);
```

#### Desafio 7 — Carga da tabela empréstimos
```sql
INSERT INTO emprestimos (livro_id, data_emprestimo, devolvido) VALUES
(1, '2026-10-01', FALSE),
(14, '2026-10-05', FALSE),
(4, '2026-09-20', TRUE);
```

#### Desafio 8 — Consulta de pendências
```sql
SELECT
  l.titulo,
  e.data_emprestimo,
  a.nome AS autor
FROM emprestimos e
INNER JOIN livros l ON e.livro_id = l.id
INNER JOIN autores a ON l.autor_id = a.id
WHERE e.devolvido = FALSE
ORDER BY e.data_emprestimo ASC;
```

#### Desafio 9 — Filtragem de grupos com `HAVING`
```sql
SELECT
  a.nome AS autor,
  COUNT(*) AS total_livros
FROM autores a
INNER JOIN livros l ON a.id = l.autor_id
GROUP BY a.id, a.nome
HAVING COUNT(*) > 1
ORDER BY total_livros DESC, a.nome ASC;
```

#### Desafio 10 — Atualização proporcional (`UPDATE`)
```sql
UPDATE livros
SET preco = ROUND(preco * 1.10, 2)
WHERE titulo = 'Dom Casmurro';
```
**Comentário do resultado:** O preço original de `'Dom Casmurro'` (`39.90`) foi reajustado em 10% para `43.89` (`39.90 * 1.10`), afetando exatamente 1 linha (`Rows matched: 1, Changed: 1`) graças à cláusula `WHERE` restritiva. O uso de `ROUND(..., 2)` garante aderência exata às duas casas decimais da coluna `DECIMAL(10,2)`.

#### Desafio 11 — Remoção condicional (`DELETE`)
```sql
-- 1. Cadastrar novo autor sem nenhum livro associado
INSERT INTO autores (nome, pais, ano_nascimento)
VALUES ('Autor Temporário Teste', 'Brasil', 1980);

-- 2. Remover o autor recém-cadastrado (sem dependentes em livros)
DELETE FROM autores
WHERE nome = 'Autor Temporário Teste';
```
**Explicação:** A remoção foi aceita sem erro de integridade referencial porque não existia nenhum registro na tabela filha `livros` cujo campo `autor_id` apontasse para o `id` desse autor. A restrição `FOREIGN KEY` impede apenas a exclusão de registros pais que ainda possuem filhos dependentes (quando a regra padrão `ON DELETE RESTRICT` está ativa).

---

### Bloco C: Administração e Privilégios Avançados

#### Desafio 12 — Criação de usuário restrito para relatórios
Executado como `root`:
```sql
CREATE USER 'relatorios'@'%' IDENTIFIED BY 'Relatorios2026!';
GRANT SELECT ON biblioteca.livros TO 'relatorios'@'%';
FLUSH PRIVILEGES;
```

#### Desafio 13 — Teste de restrição de visibilidade
Conectado como `'relatorios'@'%'`, ao executar:
```sql
SELECT * FROM biblioteca.autores;
```
O MariaDB bloqueia a consulta com a mensagem:
```text
SQL Error [1142] [42000]: SELECT command denied to user 'relatorios'@'...' for table 'autores'
```
**Motivo do bloqueio:** Os privilégios no MariaDB podem ser concedidos com granularidade de tabela (`biblioteca.livros`). Como `relatorios` recebeu `SELECT` exclusivamente sobre `biblioteca.livros`, qualquer tentativa de leitura em outra tabela do mesmo banco (`autores` ou `emprestimos`) falha na checagem de autorização do SGBD.

#### Desafio 14 — Concessão e revogação dinâmica de privilégios
1. **Concessão como `root`:**
   ```sql
   GRANT INSERT ON biblioteca.livros TO 'relatorios'@'%';
   FLUSH PRIVILEGES;
   ```
2. **Inserção de teste bem-sucedida conectado como `relatorios`:**
   ```sql
   INSERT INTO biblioteca.livros (titulo, ano_publicacao, preco, autor_id)
   VALUES ('Livro Teste Relatórios', 2026, 25.00, 1);
   ```
3. **Revogação como `root`:**
   ```sql
   REVOKE INSERT ON biblioteca.livros FROM 'relatorios'@'%';
   FLUSH PRIVILEGES;
   ```
4. **Resultado ao tentar inserir novamente como `relatorios`:** Após a revogação (e reconexão/atualização de sessão no cliente), o SGBD volta a bloquear novas instruções `INSERT` com o erro `SQL Error [1142] [42000]: INSERT command denied to user 'relatorios'@'...' for table 'livros'`, demonstrando que os privilégios são dinâmicos e aplicáveis em tempo real sem recriar a conta.

#### Desafio 15 — Script idempotente de automação (`setup.sql`)
Foi desenvolvido o script completo e idempotente [`tarefa03/setup.sql`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa03/setup.sql) no repositório pessoal, capaz de recriar do zero o banco `biblioteca`, as tabelas `autores`, `livros` e `emprestimos`, os usuários `app_biblioteca`, `consulta` e `relatorios` com seus privilégios mínimos, além de inserir todos os 14 autores, 31 livros e 3 empréstimos iniciais:

```sql
DROP DATABASE IF EXISTS biblioteca;
CREATE DATABASE biblioteca CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE biblioteca;

-- Criação das tabelas autores, livros e emprestimos (com PRIMARY KEY e FOREIGN KEY)
-- Recriação dos usuários ('app_biblioteca'@'%', 'consulta'@'%', 'relatorios'@'%')
-- Carga completa de 14 autores, 31 livros e 3 empréstimos
```
*(O código integral encontra-se versionado em [`tarefa03/setup.sql`](https://github.com/wallisonvsdias/dct2201-banco-de-dados/blob/main/tarefa03/setup.sql).)*
