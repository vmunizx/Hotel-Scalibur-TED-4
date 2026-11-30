# Matriz de rastreabilidade — SRS TED 3
Referência: seção 5, seção 10 e seção 11.4 (p. 15). A numeração CT abaixo é a da TED 3, não a da tabela resumida da TED 4.

| RF | HU | Implementação | Teste(s) |
|---|---|---|---|
| RF01 | HU04 | Produto; Sistema.produto/produtos; tela estoque | test_ct04_produto, test_ct06_permissoes |
| RF02 | HU04 | Sistema.entrada; Movimentacao | test_ct04_entrada |
| RF03 | HU04 | Sistema.produtos/movimentos | test_ct04_entrada, test_ct04_persistencia |
| RF04 | HU01 | ReferenciaHospedagem; Sistema.referencias/consumo | test_ct01_referencia |
| RF05 | HU02 | Consumo, ItemConsumo, Sistema.consumo, ui.js | test_ct02_quantidade, test_ct02_inativo, test_fluxo_web |
| RF06 | HU03 | Sistema.consumo; Repositorio.conexao | test_ct03_idempotencia, test_ct03_rollback, test_ct03_falha_gravacao, test_ct09_concorrencia, test_ct09_reenvio_concorrente |
| RF07 | HU06 | Usuario, Atendente, Gestor; autenticar/exigir; Handler | test_ct06_permissoes, test_acesso_e_csrf |
| RF08 | HU05 | Sistema.relatorio | test_ct05_periodo, test_ct08_agregacao |
| RF09 | HU07 | Produto.alerta | test_ct07_alerta |
| RF10 | HU05 | Sistema.relatorio (histórico) | test_ct05_periodo, test_ct06_permissoes |
| RF11 | HU08 | Sistema.relatorio (agregados por produto/tipo) | test_ct08_agregacao |

| RN | Evidência |
|---|---|
| RN01 | Referência existente, item positivo: CT01/02 |
| RN02 | Transação única: CT03 |
| RN03 | Chave única: CT03/09 |
| RN04 | UPDATE condicional de saldo: CT03/09 |
| RN05 | Autorização de gestor: CT06 |
| RN06 | Estorno com original e justificativa: CT10 |
| RN07 | Saldo <= mínimo: CT07 |
| RN08 | Filtro, perfil, minimização: CT05/06 |
| RN09 | Cadastro sintético manual; política real pendente: CT01 |

## RNFs
- RNF01: formulários e resumo implementados; estudo de tarefa de 80% pendente.
- RNF02: autenticação, hash, CSRF e autorização local, testados parcialmente; TLS e revisão de produção pendentes.
- RNF03: transações e idempotência testadas, CT03/09.
- RNF04: autoria e data, auditoria de manutenção, estorno vinculado e justificativa, CT10.
- RNF05: p95 de 3 s é meta candidata sem benchmark padronizado.
- RNF06: módulos independentes e biblioteca padrão; orçamento e revisão organizacional pendentes.

## Decisões e alterações justificadas
A SRS contém modelo conceitual, não especifica métodos ou herança. Foram acrescentados métodos e duas subclasses de Usuario (Atendente/Gestor) para representar as permissões já previstas, sem mudar os seis conceitos originais. Repositorio e Sistema são componentes de suporte do diagrama de sequência. A movimentação acrescenta data_hora, justificativa e item_id para RNF04 e vínculo único de saída. Consumo recebe chave de idempotência na persistência, separada do protocolo. Saldo armazenado e alterado exclusivamente em transação com movimento correspondente. Quantidade inteira por unidade, referência local manual e gestor autorizado a consumir são premissas acadêmicas. A interface web local usa http.server, não Flask; ambas seriam decisões de arquitetura posteriores. Nenhuma alteração implica aprovação pelo hotel. RC01–RC06 da TED 4 são evolução candidata, não implementados.

## Complemento — versão 2.0

| Origem | Extensão técnica | Evidência automatizada |
|---|---|---|
| RF01/RF03 | Pesquisa e paginação de movimentos | test_paginacao_movimentos; pesquisa visual pendente |
| RF07/RNF02 | Cadastro, alteração de perfil/estado/senha; revogação de sessão | test_novo_usuario, test_desativar, test_troca_senha, test_permissao_csrf_valido, test_sessao_revogada |
| RF08/RF10 | Histórico paginado e CSV de movimentos | test_paginacao_historico, test_csv, test_exportar_http |
| RF09/RF11 | Métricas e contagem diária de eventos | test_painel_dados, test_painel_vazio |
| RNF04 | Auditoria de operações críticas na mesma transação dos movimentos | test_auditoria_movimentos, test_auditoria_rollback |
| RNF03/RNF06 | Backup consistente e recuperação em novo arquivo | test_backup_recuperacao, test_restore_nao_sobrescreve, test_restore_incompativel |

A versão preserva os testes originais. 52 testes passaram localmente; cobertura de linhas Python 97%. A interface web foi exercitada por HTTP, mas a renderização em navegador está pendente. O dashboard não soma quantidades de unidades incompatíveis: exibe contagem de eventos, e os relatórios continuam agregando por produto/tipo. A autorização no serviço reconsulta a conta persistida. A edição de conta invalida sessões na camada HTTP; o sistema não pretende fornecer garantias de concorrência de autorização próprias de produção. RC01–RC06 continuam fora do escopo.

## Complemento — versão 2.1 (30/11/2026)

As evidências anteriores de 2.0 são históricas. A tabela a seguir vincula melhorias identificadas pelo acadêmico durante a avaliação prática aos RF/RNF existentes; não constitui aprovação do hotel. Os códigos de requisitos e histórias permanecem inalterados.

| Mudança | Requisito | Implementação | Verificação |
|---|---|---|---|
| MC01 Notificações contextuais | RNF01 | app.py, static/ui.js, CSS | test_login_json_erro_e_sucesso, test_json_erro_preserva_chave_idempotente; navegador pendente |
| MC02 Preservar campos | RNF01/RF05 | POST JSON e erro inline; senha inválida limpa | test_json_erro_preserva_chave_idempotente; navegador pendente |
| MC03 Unidades padronizadas | RF01/RNF01 | SistemaV21.produto, views21.unidades | test_unidade_padronizada, test_unidade_antiga_preservada |
| MC04 Evitar cliques duplicados | RF06/RNF03 | createGate, botão desabilitado, chave de consumo original | teste JS gate; test_ct09_reenvio_concorrente e test_json_erro_preserva_chave_idempotente; navegador pendente |
| MC05 Fetch API | RNF01/RNF05 | static/ui.js, Handler.resposta | test_global_js_e_estilo, testes HTTP JSON; navegador e desempenho pendentes |
| MC06 Cabeçalho permanente | RNF01 | CSS grid, page() | test_global_js_e_estilo; verificação visual pendente |
| MC07 Rolagem independente | RNF01 | CSS grid .content, nav | teste de layout opcional; verificação visual pendente |
| MC08 Estoque exclusivo do gestor | RF01/RF02/RF07/RN05 | /estoque e autorização no servidor | test_rotas_separadas, test_json_csrf_e_acesso |
| MC09 Consulta somente leitura | RF03/RF07 | /produtos, /movimentos | test_rotas_separadas, test_atendente_somente_consulta |
| MC10 Paginação SQLite | RF03/RNF05 | pagina_produtos, LIMIT/OFFSET, contagem | test_paginas_sem_sobreposicao, test_lista_paginada_e_filtro, test_limites_invalidos |
| MC11 Pesquisa nome/código | RF03 | pagina_produtos, normalizar | test_pesquisa_acento_codigo_literal |
| MC12 Filtros por situação | RF03/RF09 | pagina_produtos, FILTROS | test_filtros, test_vazio_e_pagina |
| MC13 Ações individuais | RF01/RF02/RF03/RN05/RN06/RNF04 | views21, retirada, estorno | test_formulario_acao_individual, test_retirada_auditada_e_estorno, test_retirada_invalida, test_reativacao_historico |
| MC14 Dashboard resumido | RF09/RF11 | resumo_estoque, limite de 5 alertas e movimentos | test_dashboard_limitado, test_painel_dados |
| MC15 Testes | todos | testes anteriores + novos Python/Node; opcional Playwright | 75 Python + 7 JS aprovados; navegador pendente |
| MC16 Documentação | RNF06 | README, UML, ATUALIZACAO_2_1, VALIDACAO_V21, MUDANCAS_V21 | revisão técnica; validação acadêmica pendente |

As sete tabelas foram preservadas e dois índices adicionados sem alterar registros. Teste `test_atualizacao_preserva_tabelas_e_contas` e verificação `validacao_migracao.txt`. O controle de acesso de atendente permanece para consulta de produtos ativos, saldos, movimentos com minimização e registro de consumo; não permite administrar estoque. A listagem geral não revela produtos inativos ao atendente. RNF01 (meta de estudo de tarefa), RNF05 (p95) e homologação externa seguem pendentes. A suíte original de 52 testes foi mantida; a versão 2.1 tem 75 testes Python aprovados e 7 testes de lógica JS aprovados. RC01–RC06 permanecem fora do escopo.
