# SDD Lite: backlog de melhorias

**Data:** 21/12/2026 · **Base:** V1 atual (`main`, commit `eb49e0e`)

## O que é ser lite

**Entregar no mesmo patamar dos outros players de mercado (Spec Kit, OpenSpec, Kiro), eliminando a burocracia deles.**

| Valor | Meta frente ao mercado | O que significa no processo | Como o desenho atende |
|---|---|---|---|
| **Econômico** | **Mais econômico** que os outros players | Menor gasto total de tokens por funcionalidade entregue, do pedido ao aceite. Não é o tamanho de um arquivo | Agente não reprocessa regra que não usa, não refaz trabalho, não explora o que um script já sabe |
| **Ágil** | **Mais ágil** que os outros players | Menos passos, aprovações e interações suas até a entrega | Etapas só quando agregam; cerimônia proporcional ao risco da mudança |
| **Eficiente** | **Mesmo patamar** dos outros players | Nada mecânico decidido ou executado à mão pelo agente; nada de retrabalho | Script para o determinístico, instrução para o julgamento; registro que o passo seguinte usa sem perguntar |
| **Eficaz** | **Mesmo patamar** dos outros players | A entrega faz o que foi pedido, com segurança, revisada e documentada | Critérios de aceite verificáveis, aprovação vinculada à versão, review contra o diff real, documentação como parte da entrega |

Regra para todo item: corte de burocracia que derrube eficiência ou eficácia abaixo do mercado não entra. Controle que só acrescenta passo sem ganho de eficiência ou eficácia sai.

## Como usar

- Um item por vez, no fluxo do próprio SDD Lite, na ordem abaixo. A ordem segue dependência: cada item trabalha sobre o formato que o anterior deixou.
- Itens 000, 001 e 002 rodam no fluxo atual (`feature → spec → plan → code → review`). A partir do 003, no fluxo novo.
- Medição ponta a ponta fica no item 013. Serve de referência, não decide o que entra.

## Visão geral

| ID | Item | Depende de | Valores |
|---|---|---|---|
| 000 | Meta e valores no README e no ponto de entrada | — | Os quatro |
| 001 | Migrar para `.sdd/` e `specs/` e remover legado | 000 | Econômico, eficiente |
| 002 | Cada etapa recebe só as próprias regras | 001 | Econômico, eficaz |
| 003 | Spec única e proporcional | 002 | Ágil, econômico |
| 004 | Estados e aprovação | 003 | Eficaz |
| 005 | `code` direto com registro mínimo | 004 | Ágil, econômico, eficiente |
| 006 | `review` com resultado objetivo | 005 | Eficaz |
| 007 | Ferramenta `sdd` e índice gerado | 006 | Eficiente, econômico |
| 008 | Contexto do projeto sem estado | 007 | Eficiente, econômico |
| 009 | Artefatos orientam; o risco decide o que trava | 008 | Ágil, econômico |
| 010 | Backlog opcional por frente | 007 | Ágil |
| 011 | Comando `doc` | 006 | Eficaz |
| 012 | Regra contra testes de sobra | 005 | Econômico, ágil |
| 013 | Contrato para extensões | 007 | Eficaz |
| 014 | Medição ponta a ponta por funcionalidade | 007 | Referência dos quatro |
| 015 | Comando `archive` | 010 | Eficiente, eficaz |
| 016 | Arquivos de `.sdd/` mecânicos e validados | 007 | Eficiente, eficaz |
| 017 | Critério para usar o `plan` | 003 | Ágil, econômico |

---

## 000 — Meta e valores no README e no ponto de entrada

| Campo | Conteúdo |
|---|---|
| **Problema** | A definição de lite e os quatro valores só existem neste backlog e no prompt. Quem trabalha no projeto (você ou qualquer agente) não os encontra no repositório, e cada decisão depende de lembrar ou colar o prompt |
| **Decisões** | 1. O README abre com a definição: entregar no mesmo patamar dos outros players de mercado, eliminando a burocracia deles. 2. Logo abaixo, os quatro valores com a meta de cada um: econômico e ágil acima do mercado; eficiente e eficaz no mesmo patamar. 3. A regra de decisão: corte que derrube eficiência ou eficácia abaixo do mercado não entra; controle que só acrescenta passo sem ganho de eficiência ou eficácia sai. 4. O ponto de entrada da skill traz a mesma meta e os valores de forma curta, como critério que o agente aplica em toda etapa. 5. Uma única formulação, a mesma nos dois lugares. 6. Nada de fluxo, comando ou modelo muda neste item. O que hoje no README ou no ponto de entrada contradiga a meta é anotado como ponto em aberto, não corrigido aqui |
| **Fora do escopo** | Mudanças de fluxo (itens seguintes) |
| **Critério de aceite** | README e ponto de entrada com a mesma definição, os quatro valores com meta e a regra de decisão. Lista de contradições encontradas registrada no review, apontando o item do backlog que trata cada uma |

## 001 — Migrar para `.sdd/` e `specs/` e remover legado

| Campo | Conteúdo |
|---|---|
| **Problema** | As instruções carregam compatibilidade com formato antigo (29 menções a `legacy`, `older` e `predating`). Em toda execução o agente avalia um caso que deveria ter sido resolvido uma vez |
| **Decisões** | 1. Pasta de artefatos passa a ser `.sdd/`, e `features/` passa a ser `specs/`. 2. Toda compatibilidade com formato antigo sai das instruções, do README e da página de docs; a skill não carrega nenhum script nem verificação de legado. 3. Aviso único da mudança incompatível em `CHANGELOG.md` (formato Keep a Changelog, reutilizável na nota da versão no GitHub). 4. Migração por script Python avulso (só biblioteca padrão, validado no Python 3.13) fora da skill, em `tools/migrate-v1.py`, documentado só em `tools/` (orientando concluir features em andamento antes de migrar). 5. O script separa arquivos históricos de arquivos vivos por posição: move tudo de `.specs/` com `git mv` mantendo histórico sem alterar o conteúdo de `features/` nem `bugs/`; corrige referências às pastas antigas (incluindo links relativos para pastas de features migradas) nos arquivos vivos na raiz de `.specs/` (como `project-context.md`, `implementation.md` e `backlog.md`); lista ocorrências em arquivos vivos fora de `.specs/` com correção proposta e só as aplica com consentimento separado (`--update-external`). Mostra prévia por padrão, executa só com `--apply`, deixa tudo preparado para commit sem commitar, recusa rodar com alterações não salvas no Git e nunca apaga nada. 6. Validar em projeto de teste V1 e usar o script para migrar este repositório como última tarefa do `code`, após o usuário remover as features e bugs antigos deste repositório em commit separado (migrando apenas `project-context.md`, `implementation.md` e a pasta do `001`) |
| **Fora do escopo** | Mudar o fluxo, os modelos ou os estados; reescrever conteúdo de artefatos históricos (`features/` e `bugs/`); teste de alerta de instalação nos agentes (vai para o 007) |
| **Critério de aceite** | Nenhuma regra de compatibilidade com legado nas instruções, no README ou na página de docs; nenhum script dentro da skill. `CHANGELOG.md` no formato Keep a Changelog pronto para a nota da versão. Projeto de teste V1 migrado (com e sem consentimento para referências externas) com histórico preservado, arquivos na raiz de `.specs/` atualizados (inclusive links relativos para features migradas), conteúdo de `features/` e `bugs/` intacto e zero arquivos perdidos; este repositório migrado para `.sdd/` e `.sdd/specs/` (apenas contexto, implementação e pasta do `001`) com histórico preservado |

## 002 — Cada etapa recebe só as próprias regras

| Campo | Conteúdo |
|---|---|
| **Problema** | O `workflow.md` é lido em todas as etapas e mistura regras de todas. O agente interpreta regras que não se aplicam ao que está fazendo, o que gasta e abre espaço para aplicar a regra errada |
| **Decisões** | 1. `workflow.md` vira um núcleo pequeno (o que toda etapa usa) mais um arquivo de regras por etapa. 2. Regra específica tem uma única fonte. Regra usada por duas etapas fica na que a produz, e a outra aponta para ela. 3. O que cada etapa lê é um mapa estático no `SKILL.md` (etapa → arquivos). Sem script, sem o agente escolher. 4. Fluxo, artefatos e estados não mudam neste item |
| **Fora do escopo** | Fundir `feature` e `spec` (003) |
| **Critério de aceite** | Nenhuma etapa recebe regra que só serve a outra. Uma funcionalidade e um bug de teste percorrem o fluxo sem regressão |

## 003 — Spec única e proporcional

| Campo | Conteúdo |
|---|---|
| **Problema** | `feature` e `spec` separadas custam um documento, uma aprovação e uma etapa a mais. A spec gera cartões de opção e matriz por padrão, mesmo para mudança trivial |
| **Decisões** | 1. A etapa `feature` deixa de existir. Fluxo: `spec → plan (opcional) → code → review`. Bug continua `bug → code → review`. 2. Modelo da spec, seções fixas: Origem (item do backlog ou intenção curta), Necessidade, Escopo, Critérios de aceite (`CA-01`…), Impactos e verificações. 3. Seções opcionais, só quando preenchidas (nunca título vazio): Decisão técnica, Alternativas, Tarefas, Dependências, Reversão. 4. Cartões de opção e matriz só entram se você pedir, ou se houver troca de biblioteca externa, mudança de esquema de dados, mudança de contrato público, segurança ou operação irreversível. O critério é risco, não tamanho. 5. `plan` só quando houver várias tarefas com dependência ou ondas. Sem `plan`, as tarefas ficam na seção Tarefas da spec. 6. A triagem do bug manda para `spec` o que cumprir o critério do item 4 |
| **Fora do escopo** | Estados (004) |
| **Critério de aceite** | Funcionalidade pequena de teste sai com spec sem Alternativas nem matriz, com tarefas dentro dela, e chega ao `code` com uma única aprovação. Mudança de contrato público de teste gera a seção de Alternativas |

## 004 — Estados e aprovação

| Campo | Conteúdo |
|---|---|
| **Problema** | `Status: approved` não diz qual versão foi aprovada nem impede o agente de se aprovar. Sem estado de bloqueio, não há como retomar depois de uma correção |
| **Decisões** | 1. Mantém os valores de `Status` da V1 e acrescenta `blocked` e `cancelled`. 2. Ao aprovar, a spec registra o commit da versão aprovada. 3. O agente nunca muda para `approved` sem você ter aprovado na sessão. 4. Se o contrato mudar depois de aprovado, volta ao estado anterior à aprovação e pede de novo. Mudança só no registro de execução não conta. 5. `blocked` exige motivo e etapa de retorno. Retomar não apaga histórico. 6. Nomes de estados, cabeçalhos e caminhos ficam **congelados** ao fim deste item |
| **Fora do escopo** | Automatizar transições (007) |
| **Critério de aceite** | Três cenários de teste funcionam: interrupção e retomada, spec alterada depois de aprovada, rejeição no review. Lista final de estados e cabeçalhos documentada |

## 005 — `code` direto com registro mínimo

| Campo | Conteúdo |
|---|---|
| **Problema** | O `code` exige `agent=<nome>`, recusa sem suporte a subagentes e faz revisão por tarefa com até duas rodadas. Para tarefa pequena, custa mais que implementar |
| **Decisões** | 1. O agente da sessão implementa direto. Subagentes só se você pedir. 2. Sem revisão por tarefa dentro do `code`. 3. `execution.md` com cinco campos: referências (commit aprovado da spec, commit de partida, commits da entrega); verificações (comando, `pass`/`fail`/`não executado`, código de saída, resumo só na falha); critérios de aceite cobertos e pendentes; desvios da spec (ou "nenhum"); pendências. 4. Não copiar diff nem saída completa de comandos: aponta para o Git. 5. Nunca registrar verificação que não rodou |
| **Fora do escopo** | Coleta automática do registro (007) |
| **Critério de aceite** | Funcionalidade de teste implementada sem subagente, com `execution.md` suficiente para o `review` rodar em seguida sem perguntar nada |

## 006 — `review` com resultado objetivo

| Campo | Conteúdo |
|---|---|
| **Problema** | Sem a revisão por tarefa, o `review` vira o controle de qualidade da entrega e precisa de saída fixa |
| **Decisões** | 1. Compara a versão aprovada da spec (pelo commit) com o diff real e o `execution.md`. 2. Resultado: `pass`, `changes_requested` ou `blocked`, com achados e severidade. 3. Verifica mudanças fora do escopo. 4. Se o mesmo agente implementou, o `review.md` diz que é autorrevisão. 5. `pass` não encerra: o aceite final é seu |
| **Critério de aceite** | Entrega de teste com uma mudança fora do escopo plantada: o `review` aponta. Entrega limpa: `pass` |

## 007 — Ferramenta `sdd` e índice gerado

| Campo | Conteúdo |
|---|---|
| **Problema** | Escolher ID, criar pasta e branch, conferir `git status`, conferir `Status` e montar o registro são descritos em prosa. O agente executa à mão, com variação e retrabalho |
| **Decisões** | 1. Script Python, só biblioteca padrão, dentro da skill (ou pacote separado, se o teste de instalação deste item mostrar alerta). Como é o primeiro script dentro da skill, este item testa se a instalação gera alerta no Claude Code, no Codex e no Antigravity. 2. Comandos: `new` (próximo ID, pasta a partir do modelo, branch a partir do branch base com árvore limpa); `list` (lista por estado e regenera `.sdd/index.md`); `check` (valida cabeçalhos, estado e pré-condição da etapa); `state` (muda estado validando a transição e atualiza o índice); `evidence` (preenche referências e arquivos alterados no `execution.md` a partir do Git). 3. Saída de texto curta, `--json` em todos. 4. Segurança: somente leitura por padrão, nunca sobrescreve, nunca apaga, nada fora da raiz do projeto, recusa criar branch existente. 5. Índice: uma linha por spec (ID, título, estado, frente, link), só a ferramenta escreve. Lido em `backlog`, `spec` e triagem de bug; nunca em `code` e `review`. 6. As instruções das etapas trocam os passos em prosa pela chamada ao comando |
| **Critério de aceite** | Cada comando com teste de falha e de repetição (rodar duas vezes não muda nada). Nenhum passo mecânico descrito em prosa nas instruções. Funcionalidade de teste do começo ao fim sem o agente escolher ID, branch ou estado à mão. Instalação testada no Claude Code, no Codex e no Antigravity, com o resultado do alerta registrado |

## 008 — Contexto do projeto sem estado

| Campo | Conteúdo |
|---|---|
| **Problema** | Sem lugar para andamento, o agente grava estado em `project-context.md` ou `implementation.md` e sugere `init` a cada funcionalidade |
| **Decisões** | 1. Os dois arquivos só guardam stack, comandos e convenções. 2. O `init` só preenche o que AGENTS.md e CLAUDE.md do projeto não cobrem. 3. Sai toda instrução que grave andamento neles ou sugira `init` fora de mudança de stack. Andamento é o índice |
| **Critério de aceite** | Funcionalidade de teste do começo ao fim sem tocar nos dois arquivos e sem sugestão de `init` |

## 009 — Artefatos orientam; o risco decide o que trava

| Campo | Conteúdo |
|---|---|
| **Problema** | Toda mudança exige spec ou bug aprovado antes do `code`. Correção pequena, melhoria pontual e achado de QA ou PO depois da entrega custam contrato, aprovação e review fora de proporção. Spec entregue não pode ser retomada, o ID só aceita `NNN` (não a chave do Jira ou do Businessmap que QA e PO conhecem) e não há vínculo entre itens. Os artefatos travam o processo em vez de orientar o agente. Caso real: a correção da rigidez do `sdd.py` entregue no 007 precisou virar bug e spec separados |
| **Decisões** | 1. Princípio: artefato é parâmetro que orienta o agente; só trava quando o risco justifica. 2. O `code` aceita instrução direta ("corrige isso, isso e isso"), sem spec nem bug aprovados. A instrução é o contrato da entrega. 3. Os cinco gatilhos de risco do 003 (troca de biblioteca externa, mudança de esquema de dados, mudança de contrato público, segurança, operação irreversível) decidem o que trava: se a instrução atingir algum, o agente para antes de alterar qualquer arquivo, diz qual gatilho foi atingido, e você escolhe seguir assim ou abrir spec. 4. Sem gatilho, o agente implementa direto. O registro da execução continua, e o `review` compara a entrega com a instrução registrada. 5. Instrução direta pode apontar para um item já entregue (`code 007 "corrige X"`): a entrega entra na pasta desse item como uma rodada nova no `execution.md` e no `review.md`, com branch novo a partir do branch base e a aprovação anterior preservada no histórico. É assim que se retoma uma spec entregue, sem ID novo e sem nova aprovação. 6. Instrução direta sem item de referência: onde a instrução e o registro ficam é decisão da spec, com duas condições: no máximo um arquivo e nenhuma aprovação de artefato. 7. ID: aceita a chave do gerenciador de tarefas (Jira, Businessmap) como ID; `NNN` fica só como padrão quando nenhuma chave é informada. 8. Vínculo entre itens por campo fixo `Relates to:` no cabeçalho, lido pela ferramenta. 9. A ferramenta `sdd` suporta o modo direto (`check` da etapa `code`, `evidence`, rodadas) e os IDs novos. 10. Spec e bug continuam para funcionalidade nova, mudança grande ou quando você pedir |
| **Correção do `sdd.py` (caso de aceite)** | Problemas a corrigir pelo modo direto, apontando para o 007: 1. Configuração do projeto lida de texto livre: o branch base é o primeiro `` `origin/x` `` em qualquer lugar do `project-context.md`, e o caminho do backlog é procurado em prosa. 2. Convenções fixas no código: prefixos de branch (`feature/`, `fix/`), mensagens dos commits C1 e C2, remoto `origin` sempre buscado (projeto sem remoto não usa o `new`). 2a. O `new` exige árvore limpa: qualquer arquivo alterado ou não rastreado bloqueia (travou o 008 com `.agents/`, `.claude/` e `skills-lock.json`, e trava ao editar o backlog), embora a ferramenta só crie e só commite os próprios arquivos. 2b. O `new` cria o branch a partir de `origin/<base>` e ignora sem aviso commits locais ainda não enviados. 3. Duas fontes de verdade: estados, cabeçalhos e transições espalhados no código e duplicados no `workflow.md`; pré-condições por etapa num encadeamento de condições. 4. Acoplamento com o texto dos modelos: o preenchimento substitui frases exatas e não dá erro se o modelo mudar; o histórico é reconhecido pelo travessão exato. 5. Erro no `--json` em dois formatos (texto solto e objeto com código). 6. Testes que congelam esse comportamento e falta de teste para contrato contra `workflow.md`, marcador ausente e projeto sem remoto. Decisões: contrato congelado continua fixo, numa única tabela de dados com teste contra o `workflow.md`; convenção do projeto vem de campos fixos em inglês no `project-context.md`, com padrão igual ao comportamento atual; a ferramenta só mexe e só commita os próprios arquivos, e por isso não exige árvore limpa: alterações do usuário seguem intocadas e fora dos commits dela, e o `new` só recusa quando o próprio Git recusaria a troca de branch; quando a base local estiver à frente ou atrás do remoto, o `new` avisa e diz de qual ponto partiu; modelo sem marcador dá erro; erro no `--json` com um formato só, sempre com código; nada configurável além disso; continua um arquivo só, com a única função que chama o `git` |
| **Critério de aceite** | A correção do `sdd.py` acima feita pelo modo direto apontando para o 007: a parte sem gatilho implementada direto, sem aprovação de artefato; a parte que muda contrato público (formato de erro no `--json`, campos no `project-context.md`) faz o agente parar antes de alterar e nomear o gatilho; a entrega aparece como rodada nova na pasta do 007, com registro e review contra a instrução. Um item de teste criado com chave externa como ID e vinculado por `Relates to:`. Spec e bug continuam funcionando sem regressão |
## 010 — Backlog opcional por frente

| Campo | Conteúdo |
|---|---|
| **Objetivo** | Dar o norte de cada frente em desenvolvimento |
| **Decisões** | 1. Comando `backlog` cria `.sdd/backlog/<frente>.md`. Podem existir várias frentes ativas ao mesmo tempo, com devs diferentes. 2. Modelo mínimo: objetivo da frente e itens, na ordem em que devem ser feitos. Cada item tem só três partes fixas: título, identificador externo opcional (ex.: Jira) e a linha de ID escrita pela ferramenta. Se tiver identificador, a spec ou o bug usa como ID. 3. O resto do item é texto livre, sem campo obrigatório nem validação; nada classifica frente ou item por tipo de trabalho. 4. Um item pode virar spec ou bug com `sdd new`, que grava a origem e o ID no item quando isso acontece. 5. Sem estado de execução no backlog. O índice continua só com specs: item sem spec não aparece nele. 6. Frente finalizada é a que tem todos os itens entregues. Isso é calculado, não gravado, e a frente volta a ser ativa se receber item novo. 7. A ferramenta mostra a visão de uma frente: cada item, seu ID e se está sem spec ou bug, em andamento ou entregue. Entregue = review com `pass` e já no branch base. Considera também os branches conhecidos. 8. O ID anotado no item entra no commit de aprovação, sem sobrar alteração solta. 9. O `new` recusa, antes de criar qualquer coisa, item que já virou spec ou bug em um branch conhecido ou que não vai existir no branch novo. 10. Ao criar ou alterar uma frente, o comando `backlog` avisa que ela precisa estar no branch base para gerar spec ou bug e oferece commit e push, só com o ok do usuário. 11. Demanda pode entrar direto na `spec` ou no `bug` sem backlog |
| **Fora do escopo** | Arquivamento (015). Frente apagada à mão continua permitida |
| **Critério de aceite** | Duas frentes ativas ao mesmo tempo. Frente de teste com 3 itens de conteúdo livre diferente (um com identificador externo), 2 viram spec ou bug: o ID anotado entra no commit de aprovação sem alteração solta, o índice só mostra specs, a visão da frente mostra os três estados e `new` recusa item já usado em outro branch ou ausente do branch base. Frente com todos os itens entregues aparece como finalizada e volta a ativa com um item novo |

## 011 — Comando `doc`

| Campo | Conteúdo |
|---|---|
| **Decisões** | 1. `doc <id>` ou `doc <área>` descreve o sistema como está hoje. 2. Comportamento por capacidade em `docs/specs/<capacidade>.md`, formato OpenSpec: `### Requirement:` com SHALL/MUST e `#### Scenario:` com WHEN/THEN. 3. Decisões em `docs/decisions/`, formato MADR, só para decisão difícil de reverter. 4. Sem arc42. 5. Specs entregues não são atualizadas: são histórico. 6. Documentação que a mudança exige continua sendo critério de aceite da spec, não depende do `doc` |
| **Critério de aceite** | `doc` de uma spec entregue gera o arquivo da capacidade sem copiar a spec |

## 012 — Regra contra testes de sobra

| Campo | Conteúdo |
|---|---|
| **Decisões** | Trazer a regra da funcionalidade 006 da tag `v1-autopilot` para as regras de `code` e `review`. Teste de regressão de bug reproduzível continua obrigatório |
| **Critério de aceite** | Regra presente só nas regras de `code` e `review` |

## 013 — Contrato para extensões

| Campo | Conteúdo |
|---|---|
| **Decisões** | 1. Documentar a saída `--json` da ferramenta com campo de versão. 2. Documentar estados, cabeçalhos e caminhos congelados no 004. 3. Nada de execução sem supervisão, container, modelo ou canal de mensagem no `sdd-lite` |
| **Critério de aceite** | Um consumidor de teste lista specs, valida uma e lê o estado só pelo JSON, sem ler Markdown |

## 014 — Medição ponta a ponta por funcionalidade

| Campo | Conteúdo |
|---|---|
| **Objetivo** | Verificar se o SDD Lite é mais econômico e mais ágil que os outros players, no mesmo patamar de eficiência e eficácia. Orienta os próximos ciclos, não decide o que entra |
| **Decisões** | 1. Mesma funcionalidade real, mesmo commit de partida, mesmo agente e modelo, rodada no SDD Lite e no OpenSpec (Spec Kit se houver tempo). 2. Econômico: tokens totais da sessão, do pedido ao aceite. 3. Ágil: passos, aprovações e interações suas; tempo total. 4. Eficiente: retrabalho e passos mecânicos feitos à mão pelo agente. 5. Eficaz: critérios de aceite atendidos, review feito, documentação entregue, mesma exigência nos dois. 6. Referência que você definiu: mesma quantidade de passos ou menos, em 50% do tempo e 50% dos tokens, com eficiência e eficácia iguais |
| **Critério de aceite** | Uma funcionalidade medida nos dois fluxos, com os números dos quatro valores registrados. Onde o concorrente for mais econômico ou mais ágil, anotar o motivo como candidato a item novo. Onde for mais eficiente ou eficaz, idem |

## 015 — Comando `archive`

| Campo | Conteúdo |
|---|---|
| **Decisões** | 1. `archive <tipo> <id\|slug>`, para backlog, spec, bug e change, sempre a pedido do usuário. 2. Cria uma tag `archive/<tipo>/<id\|slug>` e remove o item com um commit no branch atual. 3. A tag mantém o ID reservado, valida referências ao item e permite recuperá-lo. 4. Recusa se houver alteração não commitada no item; se ele não foi entregue, pede confirmação. 5. É a única exceção à regra "nunca apaga" do 007. Não faz push: avisa que a tag precisa ser enviada. 6. Apagar sem arquivar continua permitido: referência a item apagado gera aviso, não erro |
| **Fora do escopo** | Tudo que não seja o comando `archive`. Só registrado; não iniciado |
| **Critério de aceite** | A definir ao abrir o item |

---

## 016 — Arquivos de `.sdd/` mecânicos e validados

| Campo | Conteúdo |
|---|---|
| **Objetivo** | Comportamento previsível: nenhum arquivo do `.sdd/` depende de o agente ou uma pessoa acertar o formato |
| **Decisões** | 1. Todo arquivo gerado e lido em `.sdd/` é criado mecanicamente pela ferramenta a partir de um template. 2. Todo arquivo tem validação estática no `sdd check`: estrutura, não a prosa. 3. Editar à mão qualquer arquivo do `.sdd/` é altamente desaconselhado, e a documentação diz isso. 4. A validação da frente do backlog entra ainda no 010 |
| **Fora do escopo** | A definir ao abrir o item |
| **Critério de aceite** | A definir ao abrir o item. Falta hoje: geração mecânica de `plan.md`, `review.md`, POC, `pr.md`, `project-context.md`, `implementation.md` e da frente; validação de POC, `pr.md`, `project-context.md` e `implementation.md` |

---

## 017 — Critério para usar o `plan`

| Campo | Conteúdo |
|---|---|
| **Problema** | Qualquer dependência entre tarefas obriga o `plan`, mesmo quando basta executá-las em ordem. Isso custa um documento e uma aprovação a mais |
| **Decisões** | 1. Revê a decisão 5 do item 003. 2. Tarefas que só dependem de ordem ficam na spec, na ordem de execução. 3. O `plan` entra para subagentes em paralelo, para entrega grande ou quando o usuário pedir. No caso de entrega grande, o agente sugere em uma linha e o usuário decide |
| **Fora do escopo** | A definir ao abrir o item |
| **Critério de aceite** | A definir ao abrir o item |

---

## Prompt para o agente de código: item 000

```text
Vamos tratar o item 000 do backlog de melhorias do sdd-lite, no fluxo do próprio sdd-lite.

Objetivo: o README e o ponto de entrada da skill passam a girar em torno da meta do projeto e dos quatro valores.

Meta: ser lite é entregar no mesmo patamar dos outros players de mercado (Spec Kit, OpenSpec, Kiro), eliminando a burocracia deles.

Valores:
- Econômico: mais econômico que os outros players (menor gasto total de tokens por funcionalidade entregue).
- Ágil: mais ágil que os outros players (menos passos, aprovações e interações até a entrega).
- Eficiente: mesmo patamar dos outros players (nada mecânico decidido à mão pelo agente, nada de retrabalho).
- Eficaz: mesmo patamar dos outros players (entrega certa, segura, revisada e documentada).

Regra de decisão: corte de burocracia que derrube eficiência ou eficácia abaixo do mercado não entra; controle que só acrescenta passo sem ganho de eficiência ou eficácia sai.

Decisões já tomadas: mesma formulação nos dois lugares; no ponto de entrada, curta, como critério que o agente aplica em toda etapa; nenhum fluxo, comando ou modelo muda neste item. O que hoje contradiga a meta, registre como ponto em aberto em vez de corrigir.
```

## Prompt para o agente de código (itens 001 em diante)

```text
Vamos tratar o item <ID> do backlog de melhorias do sdd-lite, no fluxo do próprio sdd-lite.

<cole aqui a tabela do item>

As decisões listadas já estão tomadas; não reabra. O que estiver fora do escopo fica para o item indicado. O sdd-lite gira em torno de quatro valores: ser mais econômico e mais ágil que os outros players de mercado (Spec Kit, OpenSpec, Kiro), mantendo o mesmo patamar de eficiência e eficácia. Ou seja, entregar no mesmo nível eliminando a burocracia deles. Se uma escolha de implementação pesar contra algum desses quatro valores, aponte na spec.

Se encontrar algo no projeto que contradiga uma decisão ou impeça o critério de aceite, registre como ponto em aberto na spec e me pergunte antes de seguir.
```
