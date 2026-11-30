# Roteiro de validação — versão 2.0

Use base sintética nova (`python scripts/demo.py data/demo.db`). Todos os passos abaixo são instruções de demonstração, não capturas ou aceite externo já obtidos.

| Passo | Ação | Resultado esperado | Requisito |
|---|---|---|---|
| 1 | Login gestor | Painel com 4 produtos ativos, 1 consumo e alerta para sabonete | RF07/09/11 |
| 2 | Consultar água P001 | Saldo 95 un | RF03 |
| 3 | Criar produto P005, mínimo 2; entrada 10 | Saldo 10, autoria preservada | RF01/02 |
| 4 | Sair, entrar como atendente, selecionar Q101 | Referência válida; opções de administração ausentes | RF04/07 |
| 5 | Registrar 3 unidades de P005, confirmar resumo | Protocolo; saldo 7 | RF05/06 |
| 6 | Tentar consumir 8 unidades de P005 | Bloqueio; saldo permanece 7 | RN04 |
| 7 | Demonstrar reenvio e rollback pelos testes automatizados | Mesmo protocolo; nenhuma segunda baixa; rollback integral | RF06/RNF03 |
| 8 | Registrar 5 unidades de P005 | Saldo 2 e alerta | RF09 |
| 9 | Entrar como gestor e consultar relatórios do dia | Totais por produto, histórico filtrado | RF08/10/11 |
| 10 | Exportar CSV | Arquivo com movimentos do período | Extensão RF08 |
| 11 | Estornar saída de 5 de P005 com justificativa | Saldo 7, vínculo com registro original | RN06/RNF04 |
| 12 | Abrir auditoria | Autor, ação, referência e data | RNF04 |
| 13 | Criar conta teste, redefinir senha e desativar | Login negado após desativação | RF07 |
| 14 | Criar backup; parar servidor; recuperar em novo arquivo | Dados persistem | RNF03 |
| 15 | Executar suíte pelo terminal | Todos os testes aprovados na sua máquina | Qualidade |

## Capturas para a apresentação

Registre login, painel, estoque antes/depois, consumo com protocolo, relatório, auditoria, usuários, backup e terminal de testes. Não use dados reais de hóspedes. Os resultados do teste local estão no repositório; capturas visuais ainda não estão presentes, pois o navegador do ambiente bloqueou localhost.

## Pontos de defesa

- `Produto.saldo` e `Produto.minimo`: propriedades validadas (encapsulamento).
- `Usuario` abstrato, `Gestor`/`Atendente`: herança e polimorfismo de `permite`.
- `Consumo.itens`: composição; chaves estrangeiras materializam relações.
- `__str__`, `__eq__`, `__len__`: representação, identidade por código e contagem dos itens.
- `BEGIN IMMEDIATE` + commit/rollback; chave única e comparação dos itens evitam duplicidade.
- `SistemaV2` amplia o serviço sem alterar a estrutura de domínio.
- 52 testes aprovados não equivalem a cobertura de 100% ou homologação externa.
