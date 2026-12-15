# Tarefa 01 - Conceitos de BD, ACID e SGBD

**Aluno:** Ícaro Nonato de Freitas
**GitHub:** Icaro-Nonato
**Issue:** #654

## Q1. Banco de Dados e SGBD

Banco de Dados é uma coleção de dados que possuem relações entre si e que podem representar algo no mundo real. Tipo, a nota de uma prova tem relação com um aluno, sem um aluno para relacionar essa nota, ela perde todo o sentido. Então esses dados são guardados de forma estruturada para que possam ser consultados e atualizados com facilidade.

O SGBD é um software que cria, mantém e controla o acesso ao banco de dados. Ele funciona como um intermediário entre os usuários/aplicações e os dados, cuidando de tarefas como: 

- armazenar, consultar, inserir, atualizar e remover dados
- controlar quem pode acessar cada dado
- permitir que várias pessoas usem o banco ao mesmo tempo sem conflitos
- garantir a integridade dos dados
- recuperar dados em caso de falha

| Banco de Dados (exemplo) | SGBD |
|---|---|
| Sistema acadêmico de uma universidade (alunos, turmas, notas) | PostgreSQL |
| Loja virtual (produtos, clientes, pedidos) | MySQL |
| Sistema financeiro de um banco (contas, transações) | Oracle Database |
| Sistema de gestão de uma empresa (funcionários, folha de pagamento) | Microsoft SQL Server |
| Dados salvos dentro de um app de celular (contatos, mensagens) | SQLite |
| Rede social com dados flexíveis (posts, comentários) | MongoDB (NoSQL) |

## Q2. Problemas de usar Sistemas de Arquivos

Os principais problemas de usar Sistemas de Arquivos para armazenar dados são:

- Redundância de dados, quando uma mesma informação fica repetida em vários arquivos. 
- Inconsistência, com a redundância, se um arquivo for atualizado e o outro não, eles passam a ter valores diferentes para a mesma informação. Deixando mais confuso. 
- Problemas de atomicidade, já que se o sistema falhar no meio de uma operação, como uma transferência bancária, parte da operação pode ser gravada e a outra não, deixando os dados em um estado errado.
- Problemas de acesso simultâneo, quando duas pessoas alteram o mesmo arquivo ao mesmo tempo, uma alteração pode apagar a outra, gerando dados incorretos.

## Q3. Propriedades ACID

## Q4. Cenários ACID

## Q5. Recuperação, integridade, redundância e inconsistência

## Q6. Mini-projeto conceitual

## Git e GitHub: branches, pull request, merge, rebase e conflitos