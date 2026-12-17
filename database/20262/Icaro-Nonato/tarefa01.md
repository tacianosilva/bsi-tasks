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

Uma transação é um conjunto de operações que precisa acontecer como um bloco só. Por exemplo, uma transferência bancária tem duas operações: tirar o dinheiro de uma conta e colocar na outra. As propriedades ACID são garantias que o SGBD dá para que essas transações sejam feitas de forma segura.

Nos exemplos abaixo, vou usar uma transferência de R$ 100 da conta A (com R$ 500) para a conta B (com R$ 200).

- Atomicidade, a transação acontece por completo ou não acontece. Por exemplo, se o sistema tirar R$ 100 da conta A e der erro antes de colocar na conta B, o SGBD desfaz tudo e a conta A volta a ter R$ 500. Sem essa garantia, a conta A ficaria com R$ 400, a conta B continuaria com R$ 200 e os R$ 100 simplesmente sumiriam.

- Consistência, a transação precisa respeitar as regras do banco de dados, saindo de um estado válido e indo para outro estado válido. Por exemplo, antes da transferência as duas contas somam R$ 700, e depois continuam somando R$ 700. E se alguém tentar transferir R$ 600 da conta A, o SGBD não deixa, já que o saldo ficaria negativo. Sem essa garantia, o banco poderia aceitar a operação e deixar a conta A com -R$ 100, quebrando as regras do sistema.

- Isolamento, quando várias transações acontecem ao mesmo tempo, uma não atrapalha a outra. Por exemplo, enquanto a transferência acontece, o dono da conta A saca R$ 50 no caixa eletrônico. O SGBD faz uma operação esperar a outra terminar, e a conta A fica com os R$ 350 corretos. Sem essa garantia, as duas operações poderiam ler o saldo de R$ 500 ao mesmo tempo, a transferência gravaria R$ 400 e o saque gravaria R$ 450. Uma alteração apagaria a outra e a conta A terminaria com R$ 450 em vez de R$ 350.

- Durabilidade, depois que a transação é confirmada, ela fica salva de vez, mesmo se faltar energia ou o servidor reiniciar. Por exemplo, o app mostra "Transferência realizada" e logo depois o servidor cai. Quando ele volta, a conta A continua com R$ 400 e a B com R$ 300, já que o SGBD já tinha gravado a operação no disco. Sem essa garantia, o cliente teria o comprovante, mas depois que o servidor reiniciasse a transferência teria sumido.

## Q4. Cenários ACID

a - Atomicidade, já que a transferência foi feita pela metade: o valor saiu de uma conta e não chegou na outra. Se a atomicidade fosse garantida, o SGBD desfaria o débito.

b - Isolamento, porque as duas operações acontecem ao mesmo tempo no mesmo saldo e uma atrapalha a outra, deixando o saldo final errado.

c - Durabilidade, já que a operação foi confirmada, mas não ficou salva depois que o servidor reiniciou.

d - Consistência, porque a transferência quebraria a regra do limite de saldo, então o SGBD rejeitou e o banco continuou em um estado válido.

## Q5. Recuperação, integridade, redundância e inconsistência

- Recuperação, é a capacidade de voltar o banco de dados para um estado correto depois de uma falha, como uma queda de energia. O SGBD faz isso usando um log de transações, que registra tudo o que foi feito, e backups. Assim ele consegue desfazer transações que ficaram pela metade e refazer as que já tinham sido confirmadas.

- Integridade, é garantir que os dados sejam corretos e sigam as regras definidas. O SGBD gerencia isso com restrições, por exemplo: não deixar dois alunos com a mesma matrícula, não aceitar uma nota sem um aluno relacionado e não aceitar um campo obrigatório vazio.

- Redundância, é quando a mesma informação fica repetida em vários lugares. O SGBD controla isso guardando os dados em um lugar só e usando relacionamentos. Por exemplo, em vez de repetir o endereço do cliente em cada pedido, o pedido só aponta para o cliente.

- Inconsistência, é quando a mesma informação aparece com valores diferentes, geralmente por causa da redundância. O SGBD evita isso controlando a redundância, aplicando as regras de integridade e usando as propriedades ACID, para que nenhuma alteração fique pela metade ou se misture com outra.

## Q6. Mini-projeto conceitual

### a) Entidades

- Cliente, a empresa que contrata os serviços de desenvolvimento.
- Projeto, o software que está sendo desenvolvido para um cliente.
- Squad, a equipe responsável por desenvolver os projetos.
- Membro, a pessoa que faz parte de uma squad (desenvolvedor, testador, líder técnico, supervisor ou gerente de produto).
- Tarefa, uma atividade (issue) que precisa ser resolvida dentro de um projeto.
- Sprint, uma iteração com data de início e fim, na qual a squad trabalha em um conjunto de tarefas.
- Release, uma versão do software que é entregue ao cliente.

### b) Atributos

- Cliente: id, nome, CNPJ, e-mail, telefone.
- Projeto: id, nome, descrição, data de início, data prevista de entrega, status (em andamento, pausado, concluído).
- Squad: id, nome, data de criação.
- Membro: id, nome, e-mail, papel (desenvolvedor, testador, líder técnico, supervisor ou gerente de produto), data de entrada.
- Tarefa: id, título, descrição, prioridade (baixa, média, alta), status (a fazer, em andamento, em teste, concluída), data de criação, data de conclusão.
- Sprint: id, número, objetivo, data de início, data de fim.
- Release: id, versão (ex.: 1.0, 1.1), descrição, data prevista, data de lançamento.

### c) Relacionamentos

- Cliente e Projeto (1:N), um cliente pode ter vários projetos, mas cada projeto pertence a apenas um cliente.
- Squad e Projeto (1:N), uma squad pode desenvolver vários projetos, mas cada projeto é desenvolvido por apenas uma squad.
- Squad e Membro (1:N), uma squad tem vários membros, mas cada membro faz parte de apenas uma squad.
- Projeto e Tarefa (1:N), um projeto tem várias tarefas, mas cada tarefa pertence a apenas um projeto.
- Projeto e Sprint (1:N), um projeto tem várias sprints, mas cada sprint pertence a apenas um projeto.
- Projeto e Release (1:N), um projeto tem várias releases, mas cada release pertence a apenas um projeto.
- Sprint e Tarefa (1:N), uma sprint tem várias tarefas, e cada tarefa entra em no máximo uma sprint. Uma tarefa pode ainda não estar em nenhuma sprint, ficando no backlog (lista de tarefas pendentes).
- Membro e Tarefa (1:N), um membro pode ser responsável por várias tarefas, e cada tarefa tem no máximo um responsável.
- Release e Tarefa (1:N), uma release entrega várias tarefas, e cada tarefa entra em no máximo uma release.

### d) Regras de integridade

- Cada entidade tem um id único, que não pode se repetir.
- Não podem existir dois clientes com o mesmo CNPJ, nem dois membros com o mesmo e-mail.
- Todo projeto precisa estar vinculado a um cliente e a uma squad.
- Toda tarefa precisa estar vinculada a um projeto.
- Toda squad tem apenas um líder técnico.
- O papel de um membro só pode ser desenvolvedor, testador, líder técnico, supervisor ou gerente de produto.
- O responsável por uma tarefa precisa ser membro da squad que desenvolve o projeto dessa tarefa.
- Uma tarefa só pode entrar em uma sprint ou release do mesmo projeto ao qual ela pertence.
- A data de fim de uma sprint precisa ser depois da data de início, e duas sprints do mesmo projeto não podem acontecer ao mesmo tempo.
- Uma tarefa só pode ter status "concluída" se tiver data de conclusão.
- Não podem existir duas releases com a mesma versão no mesmo projeto.
- Uma release só pode ser lançada se todas as tarefas dela estiverem concluídas.
- Um cliente não pode ser excluído enquanto tiver projetos em andamento.

## Git e GitHub: branches, pull request, merge, rebase e conflitos

- Branch, é uma linha de desenvolvimento separada, que permite trabalhar sem mexer na main. Nesta tarefa usei a branch tarefa01/Icaro-Nonato.
- Pull Request, é um pedido para juntar as alterações de uma branch em outra, permitindo revisão antes de aceitar.
- Merge, junta duas branches, normalmente criando um commit de junção.
- Rebase, também junta alterações, mas move os meus commits para depois dos mais recentes da outra branch, deixando o histórico em linha reta.
- Conflitos, acontecem quando duas branches alteram a mesma parte de um arquivo e a pessoa precisa escolher manualmente o que fica.