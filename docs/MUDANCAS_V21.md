# Registro de mudanças — Hotel Scalibur 2.1

Data da revisão: 30/11/2026. Origem: avaliação prática do acadêmico, não solicitação formal homologada pelo hotel.

## Problemas observados

1. A tentativa de lançar 70 unidades quando havia 68 gerava outra tela; o operador precisava voltar ao formulário.
2. O campo Unidade aceitava números como 100, confundidos com quantidade de entrada.
3. O cabeçalho desaparecia durante a rolagem, enquanto a navegação lateral deixava área vazia.
4. A quantidade de registros e formulários de edição poderia tornar o dashboard e estoque excessivamente longos.
5. Era desejável separar administração de estoque e consulta do atendente e evitar cliques sucessivos.

## Decisões técnicas

- MC01–MC05: feedback contextual, validação local imediata, JSON e Fetch, atualização do conteúdo no sucesso, lista padronizada de unidades e bloqueio temporário dos envios. O servidor revalida quantidades, saldo atual, permissão e CSRF. Não se elimina a idempotência original.
- MC06–MC07: layout grid com duas áreas de rolagem no desktop e adaptação a telas pequenas.
- MC08–MC14: administração de estoque exclusiva do gestor, consulta e movimentos disponíveis ao atendente, listagem paginada no SQLite, pesquisa/filtros, retirada administrativa com motivo e estorno, painel limitado a indicadores e registros prioritários.
- MC15–MC16: suíte ampliada e documentação atualizada. As 16 mudanças têm implementação no pacote; evidência de navegador e metas formais de qualidade ainda não validadas.

## Compatibilidade e limites

Nenhum dado de usuário foi recuperado do computador anterior. O arquivo do banco existente no Codespace deve ser preservado pelo procedimento de atualização. O esquema de tabelas não foi modificado; os índices auxiliares são criados com IF NOT EXISTS. A versão 2.0.2 é preservada em ZIP separado e deve ser versionada antes da atualização. Não foram feitas alterações na TED 3 nem nos PDFs já entregues. O documento TED 4 final deverá registrar a versão e evidências após a validação no navegador.

A retirada administrativa usa o tipo de movimento existente `saida` com consumo nulo, justificativa e autor. A desativação não apaga dados. Quantidades permanecem inteiras, inclusive para kg/L, sem conversão automática de unidades. Pesquisa textual normalizada não implica garantia de desempenho; medidas de tempo, usabilidade, tráfego e cache devem ser obtidas em ensaios controlados. O uso de dados reais, implantação comercial e RC01–RC06 permanecem fora do escopo.
