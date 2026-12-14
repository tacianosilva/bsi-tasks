# Tarefa 02 — MER e Projeto de Banco de Dados Relacional

- **Disciplina:** DCT2201 — Banco de Dados (2026.2)
- **Discente:** Wallison Valdemiro Silvino Dias
- **GitHub:** `wallisonvsdias`
- **E-mail:** `wallison.dias.ufrn@ufrn.edu.br`

---

## Fundamentos de Controle de Versão (Git e GitHub)

### Branches
São ramificações independentes da linha de desenvolvimento de um repositório. Ao criar uma branch a partir da `main`, o desenvolvedor isola novas funcionalidades, correções ou respostas de tarefas sem afetar o código estável principal, permitindo trabalho paralelo seguro entre várias pessoas.

### Pull Request (Merge Request)
É uma solicitação formal feita em plataformas como GitHub (Pull Request) ou GitLab (Merge Request) para que alterações de uma branch — local ou de um *fork* — sejam revisadas e integradas à branch de destino (por exemplo, `main` do repositório original). Ele centraliza revisão de código, comentários, histórico de commits e verificações automáticas antes da integração.

### Merge
Operação do Git que integra o histórico de duas branches. Quando há alterações divergentes, o Git cria um novo *merge commit* unindo as duas linhas de histórico e preservando exatamente o momento em que os ramos caminharam em paralelo e voltaram a se juntar.

### Rebase
Operação que move ou reaplica os commits de uma branch sobre a ponta mais recente de outra branch. Em vez de criar um *merge commit*, o `git rebase` reescreve os commits sobre a nova base, produzindo um histórico linear e mais limpo (devendo ser evitado em branches públicas já compartilhadas com outras pessoas).

### Conflitos
Ocorrem durante um `merge`, `rebase` ou `cherry-pick` quando duas branches modificam as mesmas linhas de um mesmo arquivo de maneiras incompatíveis (ou quando uma modifica um arquivo que a outra removeu). O Git interrompe a operação e marca os trechos conflitantes com delimitadores (`<<<<<<<`, `=======`, `>>>>>>>`) para que a pessoa desenvolvedora decida manualmente qual versão manter antes de concluir o commit.

---

