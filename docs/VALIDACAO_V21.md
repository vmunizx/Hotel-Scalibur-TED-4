# Roteiro de validação prática — versão 2.1

Os testes Python e de lógica JS foram executados localmente. As verificações a seguir deverão ser feitas no Codespaces pelo acadêmico com dados sintéticos. Não representam homologação pelo hotel.

| Cenário | Ação | Resultado esperado |
|---|---|---|
| MC01/02/05 | Entrar com senha errada e corrigir | Mensagem no formulário, login preservado, senha limpa; depois acesso permitido |
| MC06/07 | Rolar uma página longa | Cabeçalho e navegação continuam disponíveis; só o conteúdo rola, sem área vazia acima da navegação |
| MC08/09 | Entrar como atendente | Consulta de produtos e movimentações disponíveis; menu Estoque ausente; URL /estoque negada com 403 |
| MC03/13 | Como gestor, abrir Estoque > Novo produto | Campo unidade em lista; cadastrar P005 se não existir, unidade un, mínimo 10 |
| RF01/RF02 | Clicar Gerenciar ao lado do P005 | Editar dados, registrar entrada; saldo atualizado, notificação e histórico |
| MC10/11/12 | Criar vários produtos sintéticos (ex.: 23); escolher 5 por página | Máximo de cinco linhas, navegação Anterior/Próxima, busca por código ou nome e filtros mantidos |
| MC14 | Abrir Painel com mais de 5 produtos em alerta | No máximo cinco alertas, link Ver todos os alertas e até cinco movimentos recentes |
| MC01/02/05 | No consumo, usar saldo 68 e digitar 70 | Erro local sem nova página; quarto e itens mantidos; corrigir para 32 ou outro valor válido |
| RN02/03/04 | Com outro operador, reduzir o saldo após o formulário aberto; enviar valor superior ao saldo atual mas inferior ao saldo exibido | Servidor recusa em JSON; mensagem específica no formulário, nenhum consumo parcial |
| MC04/RF06 | Em um consumo válido, tentar duplo clique enquanto processa | Botão Processando e bloqueado durante envio; um protocolo e uma baixa. Idempotência comprovada separadamente por testes de reenvio da mesma chave |
| RN05/06 | Gerenciar produto e registrar retirada de 2 com motivo sintético | Saldo cai 2; movimento com autor e motivo; estorno vinculado restaura saldo |
| RF08/10/11 | Relatórios: escolher período de hoje, consultar histórico e exportar CSV | Valores coerentes com movimentos; tentativa rejeitada não cria consumo concluído |
| RF07/RNF04 | Consultar auditoria como gestor | Ações críticas e autor registrados; atendente não acessa |
| RNF03 | Criar backup e recuperar em novo arquivo com servidor parado | Banco original preservado, cópia válida |
| RNF01 | Testar em janela pequena/celular | Navegação e tabela acessíveis por rolagem; registrar problemas observados |

Registre data, ambiente, ação, resultado observado e captura real de tela. Não use capturas de dados privados da empresa. Os testes Playwright opcionais incluem login inválido, layout e paginação, estoque insuficiente local/servidor, permissões e botão em processamento. A tentativa no ambiente de desenvolvimento foi bloqueada por política administrativa; ainda não se considera o navegador validado. Não é necessário alterar a segurança do navegador para testar.
