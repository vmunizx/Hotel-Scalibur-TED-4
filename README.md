# Hotel Scalibur 2.1 | Executivo Premium

**UNIBALSAS — ADS — projeto acadêmico individual.**  
Sistema de gestão operacional, estoque e consumo. Referência: TED 3 (SRS, 18/11/2026), TED 4 consolidada e revisão 3.0. Use somente dados sintéticos. Não homologado pelo hotel.

A revisão 2.1 parte da versão 2.0.2 (correções de SQLite/Windows e autenticação CSRF). Reorganiza a interface conforme os problemas identificados pelo acadêmico durante os testes práticos. Não altera as sete tabelas existentes; cria somente dois índices auxiliares. A versão 2.0.2 deve permanecer em um commit/tag separado e os bancos de dados fora do Git.

## Executar

Requisito: Python 3.10 ou superior. O servidor usa a biblioteca padrão; nenhuma instalação de dependências é obrigatória.

**Codespaces:** abra o terminal no diretório que contém `app.py`. Antes de atualizar uma instalação existente, leia [Atualização segura 2.1](docs/ATUALIZACAO_2_1.md).

Para uma base de demonstração nova (não execute o primeiro comando se `data/demo.db` já existir):

```sh
python scripts/demo.py data/demo.db
python app.py --db data/demo.db
```

No Codespaces, abra a aba Portas, encaminhe a 8000 se necessário, mantenha a visibilidade privada e abra o endereço encaminhado. Localmente, use http://127.0.0.1:8000/. Encerre com Ctrl+C. Para outra porta, use `--port 8080`. `python app.py` usa `data/scalibur.db` por padrão.

| Usuário | Senha de demonstração | Perfil |
|---|---|---|
| gestor | Demo@2026 | Gestor |
| atendente | Demo@2026 | Atendente |

Essas contas são sintéticas e conhecidas publicamente. Não use dados ou credenciais reais. O script de demonstração não sobrescreve arquivo existente; escolha outro nome de banco para recomeçar.

## O que mudou

- Cabeçalho permanente; navegação lateral e área de conteúdo com rolagens próprias. No celular a navegação fica em uma faixa acima do conteúdo.
- Painel resumido: métricas reais, gráfico semanal (contagem de eventos) e até cinco alertas e cinco movimentos recentes do mês. Links para as listas completas.
- Consulta de produtos em modo leitura para os dois perfis. Estoque administrativo exclusivo do gestor, com cadastro e ações individuais de edição, ativação, desativação, entrada, retirada justificada e histórico. A retirada é uma saída administrativa sem consumo; mantém data, autor, justificativa e registro para estorno. Produtos inativos não são apagados.
- Pesquisa literal por nome/código, ignorando caixa e acentos; filtros por situação; paginação em SQLite (5, 10, 20 ou 50 produtos). A ordenação inclui identificador para desempate. O banco retorna apenas a página solicitada; contagem e pesquisa textual ainda podem percorrer registros, e a seleção de produtos no consumo ainda carrega os produtos ativos.
- Formulários POST enviam dados por Fetch API e recebem JSON quando JavaScript está disponível. Falhas ficam na própria tela e preservam campos (exceto senha inválida de login, limpa por segurança). Em sucesso, o conteúdo principal é renovado e há notificação; login e logout recarregam a página. Consultas de formulários GET também são assíncronas. Links comuns seguem a navegação HTML. Sem JavaScript, continua disponível o fluxo anterior de envio HTML, inclusive página de erro.
- Validação instantânea de quantidades agregadas por produto e saldo exibido, alerta de mínimo previsto, campos numéricos com limites e unidades padronizadas. Valores antigos não padronizados continuam no banco até edição pelo gestor. Quantidades permanecem inteiras; alterar unidade não converte saldos históricos.
- Botão fica indisponível enquanto a solicitação está em andamento. A chave de idempotência original do consumo permanece ativa no servidor, inclusive em reenvios. Outros formulários não têm chave persistente de idempotência; se houver dúvida de rede, conferir histórico antes de repetir. O bloqueio de botão não substitui validação no servidor.
- Mantém autenticação com hash, expiração de sessão, CSRF, autorização no servidor, transação SQLite, auditoria, relatórios, CSV e backup.

## Testes

```sh
python -m unittest discover -s tests -v
```

Execução registrada em Linux/Python 3.13.5: **75 testes aprovados (52 anteriores + 23 novos)**. Veja `docs/resultado_testes.txt`.

Testes da lógica do cliente, opcionais para quem possui Node.js 18+:

```sh
node --check static/ui.js
node --test js_tests/validation.test.js
```

**7 testes JavaScript aprovados** com Node 22.16.0. Não exigem dependências npm. `docs/resultado_js.txt` registra a execução. Cobertura de linhas Python: **97%**, com Coverage.py, considerando os oito módulos de aplicação; não inclui a cobertura do JavaScript, dos caminhos de execução nem do navegador. Para reproduzir opcionalmente:

```sh
python -m pip install coverage
python -m coverage run --source=app,models,services,persistence,extensions,restore,inventory,views21 -m unittest discover -s tests -v
python -m coverage report -m
```

O workflow GitHub Actions está configurado para Linux/Python 3.10 e 3.12, Windows/Python 3.14 e Node 22. Ainda não foi executado no GitHub. Não se afirma que a versão 2.1 foi testada no Windows local ou no Codespaces do acadêmico; as correções anteriores foram preservadas.

### Testes opcionais de navegador

A suíte `browser_tests/test_ui.py` exercita cinco cenários reais com Playwright. Sua execução exige instalação opcional em ambiente autorizado; não é necessária para executar a aplicação. A tentativa durante o desenvolvimento foi bloqueada pelo ambiente (ERR_BLOCKED_BY_ADMINISTRATOR), portanto a validação visual e da integração do JavaScript com o navegador está pendente.

```sh
python -m pip install playwright
python -m playwright install chromium
python browser_tests/test_ui.py
```

Se um navegador Chromium autorizado já estiver instalado, `SCALIBUR_CHROMIUM` pode indicar seu executável. Não tente contornar restrições administrativas. Veja [roteiro de validação manual](docs/VALIDACAO_V21.md).

## Arquitetura

- `models.py`: seis conceitos de domínio da SRS, subclasses de Usuario, encapsulamento e métodos especiais.
- `services.py`: regras de negócio da linha de base; `extensions.py`: SistemaV2; `inventory.py`: SistemaV21, herda os serviços e implementa pesquisa/paginação/retirada; `views21.py`: componentes HTML de estoque.
- `persistence.py`: SQLite, conexões fechadas explicitamente, transações, hashes scrypt e índices adicionais. `restore.py` recupera backup em novo arquivo.
- `app.py`: HTTP, sessão, CSRF, autorização, rotas HTML/JSON.
- `static/`: CSS responsivo, JavaScript do cliente e validação pura.
- `tests/`, `js_tests/` e `browser_tests/`: testes Python, lógica do cliente e testes opcionais de navegador.
- `docs/`: UML, rastreabilidade, controle de mudanças, roteiros e evidências. Os roteiros DEFESA e DEFESA_V2 são históricos. Use a documentação V21 para a revisão atual.

## Backup e recuperação

O gestor pode criar cópias consistentes na tela Backup. O arquivo é salvo na pasta `backups/` ao lado do banco. Pare a aplicação antes de recuperar e escolha um destino inexistente:

```sh
python restore.py data/backups/scalibur-EXEMPLO.db data/recuperado.db
python app.py --db data/recuperado.db
```

Substitua o nome de exemplo pelo nome real do backup. Bancos, ZIPs, CSVs, segredos e cópias de segurança não devem ser publicados. O ZIP 2.1 não contém nenhum banco. O teste de atualização com um banco sintético da versão 2.0.2 manteve todo o conteúdo das sete tabelas; veja `docs/validacao_migracao.txt`.

## Limitações e privacidade

Protótipo acadêmico, sem implantação, homologação ou garantias de produção. `http.server` permanece local; no Codespaces use porta privada. Não há WhatsApp, IA, reservas, pagamentos ou dados reais de hóspedes: RC01–RC06 da TED 4 são candidatos. Não há medição formal de usabilidade nem do p95 de desempenho; a paginação e o fluxo assíncrono não provam economia de cache ou de tráfego. O repositório deve ficar privado enquanto houver documentos ou histórico com identificação acadêmica. A identificação pessoal foi retirada da interface e deste README da versão 2.1; PDFs acadêmicos originais são entregues separadamente, não no repositório público.
