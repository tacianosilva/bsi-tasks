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

