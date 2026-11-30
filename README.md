# Hotel Scalibur 2.1.1 | Executivo Premium

![Versão](https://img.shields.io/badge/versão-2.1.1-142637)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![SQLite](https://img.shields.io/badge/SQLite-Banco_de_dados-003B57)
![Testes](https://img.shields.io/badge/suíte-82_testes-238636)
[![Integração contínua](https://github.com/vmunizx/Hotel-Scalibur-TED-4/actions/workflows/tests.yml/badge.svg)](https://github.com/vmunizx/Hotel-Scalibur-TED-4/actions)

Sistema de gestão operacional e controle de estoque desenvolvido como projeto acadêmico individual do curso de Análise e Desenvolvimento de Sistemas do Centro Universitário de Balsas — UNIBALSAS, integrando as disciplinas de Análise e Engenharia de Sistemas e Algoritmos e Programação Avançada.

**Entrega acadêmica:** TED 4 — Documento Formal de Requisitos do Sistema, revisão 4.0 (Análise e Engenharia de Sistemas), e TED 04 — Projeto Integrador: Sistema Orientado a Objetos com Testes de Unidade (Algoritmos e Programação Avançada).  
**Versão do software:** 2.1.1 — Executivo Premium.  
**Situação:** protótipo funcional validado em ambiente acadêmico, com dados sintéticos, sem homologação comercial pelo hotel.

## Identificação acadêmica

| Campo | Informação |
|---|---|
| Acadêmico | Vinicius Muniz Lopes dos Santos |
| Matrícula (R.A.) | 26.1.14496 |
| Instituição | Centro Universitário de Balsas — UNIBALSAS |
| Curso | Análise e Desenvolvimento de Sistemas |
| Disciplina I | Análise e Engenharia de Sistemas |
| Disciplina II | Algoritmos e Programação Avançada |
| Modalidade | Individual |
| Ano | 2026 |

## 1. Objetivo

Integrar o registro de consumos de hóspedes ou quartos ao controle de estoque, evitando lançamentos repetidos e apoiando a gestão por meio de saldos, alertas, históricos e relatórios. O sistema separa as responsabilidades do atendente e do gestor e mantém registros auditáveis das operações.

O projeto consolida o Documento de Visão (TED 1), o Product Requirements Document (TED 2) e a Software Requirements Specification (TED 3) na TED 4. A linha de base contém 11 requisitos funcionais, 6 requisitos não funcionais, 9 regras de negócio e 8 histórias de usuário. A implementação acadêmica não implica aprovação externa de todos os requisitos.

## 2. Funcionalidades

| Funcionalidade | Gestor | Atendente |
|---|:---:|:---:|
| Painel operacional | Sim | Sim |
| Consulta de produtos e saldos | Sim | Sim |
| Histórico de movimentações | Sim | Sim |
| Registro de consumo e baixa integrada | Sim | Sim |
| Cadastro e manutenção de produtos | Sim | Não |
| Entradas e retiradas administrativas | Sim | Não |
| Relatórios e exportação CSV | Sim | Não |
| Administração de usuários | Sim | Não |
| Auditoria | Sim | Não |
| Backup | Sim | Não |

O estoque administrativo permite editar e desativar produtos sem apagar seu histórico. Retiradas administrativas exigem justificativa. O servidor verifica as permissões, independentemente da visibilidade das opções no menu.

## 3. Evolução do projeto

| Versão | Evolução |
|---|---|
| 1.0 | Núcleo inicial de consumo, estoque e persistência. |
| 2.0 | Identidade Executivo Premium, painel e recursos administrativos. |
| 2.0.2 | Correções de compatibilidade SQLite/Windows e autenticação CSRF; 52 testes Python. |
| 2.1 | Pesquisa, paginação, estoque administrativo, formulários assíncronos e ampliação dos testes. |
| 2.1.1 | Correção do menu lateral, validação prática e publicação com integração contínua aprovada. |

### Melhorias implementadas na linha 2.1

| ID | Melhoria |
|---|---|
| MC01 | Notificações contextuais nos formulários |
| MC02 | Preservação dos campos após erros, exceto senha inválida |
| MC03 | Seleção padronizada de unidades de medida |
| MC04 | Bloqueio de cliques repetidos durante o envio |
| MC05 | Requisições assíncronas com Fetch API |
| MC06 | Cabeçalho permanente |
| MC07 | Rolagem independente do conteúdo |
| MC08 | Estoque administrativo exclusivo do gestor |
| MC09 | Consulta de produtos pelo atendente |
| MC10 | Paginação de produtos no SQLite |
| MC11 | Pesquisa por nome e código |
| MC12 | Filtros por situação |
| MC13 | Gerenciamento individual dos produtos |
| MC14 | Painel resumido, com até cinco alertas e cinco movimentos recentes do mês |
| MC15 | Ampliação dos testes automatizados |
| MC16 | Atualização da documentação e rastreabilidade |
| MC17 | Menu lateral em coluna única com rolagem vertical independente |

## 4. Tecnologias e arquitetura

- Python 3.10 ou superior: servidor HTTP e regras de negócio, utilizando a biblioteca padrão.
- SQLite: persistência relacional, transações e índices auxiliares.
- HTML, CSS e JavaScript: interface web responsiva e validação dos formulários.
- unittest e Node.js: testes automatizados.
- Git e GitHub Actions: versionamento e integração contínua.
- GitHub Codespaces: execução e desenvolvimento remoto.

```text
Navegador (HTML / CSS / JavaScript)
             |
          app.py
       HTTP e acesso
             |
 services / extensions / inventory
       Regras de negócio
             |
 models.py / persistence.py
             |
           SQLite
```

### Organização do código

| Arquivo ou pasta | Responsabilidade |
|---|---|
| `app.py` | Rotas, sessão, autorização, CSRF e respostas HTTP/JSON |
| `models.py` | Modelos de domínio e conceitos de orientação a objetos |
| `services.py` | Regras de negócio da linha de base |
| `extensions.py` | Extensões da versão 2.0 (SistemaV2) |
| `inventory.py` | SistemaV21, pesquisa, paginação e retiradas |
| `views21.py` | Componentes HTML de estoque |
| `persistence.py` | SQLite, transações, conexões e hashes scrypt |
| `restore.py` | Recuperação para um novo banco |
| `static/` | Estilos, interação e validação JavaScript |
| `scripts/demo.py` | Geração de dados sintéticos |
| `tests/`, `js_tests/` | Testes automatizados |
| `browser_tests/` | Testes opcionais de navegador |
| `.github/workflows/` | Integração contínua |
| `docs/` | Rastreabilidade, UML, mudanças e evidências |

## 5. Como executar

Não é necessário instalar dependências externas para executar o servidor. É necessário ter Python 3.10 ou superior.

### No GitHub Codespaces

1. No repositório, selecione **Code → Codespaces → Create codespace on main** ou abra um ambiente existente.
2. Abra o terminal no diretório que contém `app.py`.
3. Se ainda não existir `data/demo.db`, crie a base sintética:

```bash
python scripts/demo.py data/demo.db
```

4. Inicie o servidor:

```bash
python app.py --db data/demo.db
```

5. Na aba **Portas**, encaminhe a porta 8000, se necessário. Mantenha-a privada e abra o endereço encaminhado pelo Codespaces.

### No computador local

Clone o repositório, entre na pasta e siga os comandos de criação da base e inicialização acima:

```bash
git clone https://github.com/vmunizx/Hotel-Scalibur-TED-4.git
cd Hotel-Scalibur-TED-4
```

Abra http://127.0.0.1:8000/ no navegador. Para encerrar, pressione `Ctrl+C` no terminal. Para usar outra porta, acrescente `--port 8080` ao comando de inicialização. Sem `--db`, a aplicação utiliza `data/scalibur.db`.

### Contas de demonstração

| Usuário | Senha de demonstração | Perfil |
|---|---|---|
| `gestor` | `Demo@2026` | Gestor |
| `atendente` | `Demo@2026` | Atendente |

Essas credenciais são públicas e destinadas exclusivamente à base sintética. Não utilize credenciais ou dados reais. Não recrie o banco para retomar uma demonstração existente; o script não sobrescreve uma base existente.

## 6. Testes e integração contínua

A suíte desenvolvida contém **75 testes Python e 7 testes JavaScript**, totalizando 82 casos. A medição anterior registrou 97% de cobertura de linhas nos oito módulos Python da aplicação. Esse indicador não abrange JavaScript, navegador ou cobertura de todos os caminhos de execução.

### Executar testes Python

```bash
python -m unittest discover -s tests -v
```

### Executar testes JavaScript

Requer Node.js 18 ou superior; não exige instalação de pacotes npm.

```bash
node --check static/ui.js
node --test js_tests/validation.test.js
```

### Reproduzir a cobertura (opcional)

```bash
python -m pip install coverage
python -m coverage run --source=app,models,services,persistence,extensions,restore,inventory,views21 -m unittest discover -s tests -v
python -m coverage report -m
```

### Resultado do GitHub Actions

Execução nº 1, commit `b200ad5`, branch `main`, em 30/11/2026. Duração total registrada: 1 minuto e 16 segundos.

| Job | Resultado |
|---|---|
| Ubuntu / Python 3.10 | Aprovado |
| Ubuntu / Python 3.12 | Aprovado |
| Windows / Python 3.14 | Aprovado |
| JavaScript (Node.js 22 configurado) | Aprovado |

Os quatro jobs foram concluídos com sucesso. Os quatro avisos de descontinuação do runtime Node.js 20 das ações do GitHub são itens de manutenção futura, não falhas da aplicação. Consulte os [logs de integração contínua](https://github.com/vmunizx/Hotel-Scalibur-TED-4/actions) para os resultados detalhados de cada execução.

### Testes opcionais de navegador

A suíte Playwright possui cinco cenários. Sua execução automatizada não foi concluída no ambiente de desenvolvimento devido a restrições administrativas. Em ambiente autorizado, pode ser executada com:

```bash
python -m pip install playwright
python -m playwright install chromium
python browser_tests/test_ui.py
```

A variável `SCALIBUR_CHROMIUM` pode apontar para um Chromium autorizado já instalado. Não contorne restrições administrativas. Consulte [o roteiro de validação](docs/VALIDACAO_V21.md).

## 7. Evidências de validação prática

Em 30/11/2026, a demonstração no Codespaces confirmou:

| Cenário | Resultado observado |
|---|---|
| Cabeçalho e menu lateral | Navegação sem sobreposição e rolagem independente |
| Pesquisa e filtro | Consulta por nome, código P002 e estoque baixo |
| Paginação | 11 produtos distribuídos em duas páginas, com limite de 10 |
| Entrada e retirada | Saldo de P002 passou de 28 para 48 e depois para 38 unidades |
| Estoque insuficiente | Solicitação de 40 unidades bloqueada, sem baixa indevida |
| Notificação contextual | Mensagem na própria tela, quantidade e motivo preservados |
| Histórico | Movimentações válidas e justificativa registradas |
| Permissões | Atendente impedido de acessar diretamente o estoque administrativo |
| Auditoria | Eventos com usuário, data, ação e referência |
| CSV | Oito movimentações exportadas e abertas no Excel |
| Backup | Arquivo criado e verificação SQLite retornou `ok` |

A validação manual não equivale a homologação comercial. Permanecem pendentes a verificação manual de todas as unidades, o teste visual de cliques duplicados e a restauração manual em banco separado.

## 8. Segurança, dados e recuperação

A aplicação emprega autenticação com hash scrypt, sessão com expiração, proteção CSRF, autorização no servidor e transações SQLite. A baixa integrada do consumo utiliza chave de idempotência. Outros formulários possuem bloqueio temporário de envio, mas não garantem idempotência persistente; em caso de falha de rede, consulte o histórico antes de repetir uma operação.

O gestor pode gerar backups na interface. Os arquivos ficam na pasta `backups/` ao lado do banco utilizado. Para recuperar, encerre o servidor e escolha um destino inexistente:

```bash
python restore.py data/backups/scalibur-EXEMPLO.db data/recuperado.db
python app.py --db data/recuperado.db
```

Substitua o nome de exemplo pelo nome verdadeiro do backup. Não sobrescreva o banco original. A atualização da base sintética 2.0.2 preservou os registros das sete tabelas existentes; dois índices auxiliares foram acrescentados. Consulte `docs/validacao_migracao.txt` e [as instruções de atualização](docs/ATUALIZACAO_2_1.md).

Não publique bancos de dados, backups, arquivos ZIP, credenciais reais, dados pessoais ou exportações contendo informações confidenciais. As cópias guardadas apenas no Codespaces podem ser perdidas se o ambiente for excluído.

## 9. Documentação técnica

- [Matriz de rastreabilidade](docs/RASTREABILIDADE.md)
- [Diagramas UML](docs/UML.md)
- [Controle de mudanças 2.1](docs/MUDANCAS_V21.md)
- [Roteiro de validação](docs/VALIDACAO_V21.md)
- [Resultados Python](docs/resultado_testes.txt)
- [Resultados JavaScript](docs/resultado_js.txt)
- [Relatório de cobertura](docs/cobertura.txt)
- [Validação da migração](docs/validacao_migracao.txt)
- [Validação de navegador](docs/validacao_navegador.txt)

Os relatórios anteriores são evidências históricas de desenvolvimento; a TED 4 revisão 4.0 consolida os resultados finais e é entregue separadamente. Os roteiros de defesa de versões anteriores não substituem a documentação atual.

## 10. Limitações e evolução futura

O protótipo utiliza `http.server` e não constitui uma implantação de produção. A paginação limita os registros retornados, mas consultas de contagem e pesquisa podem percorrer a base; a seleção de produtos no consumo ainda carrega os itens ativos. Quantidades são inteiras, e alterar a unidade de medida não converte saldos históricos. Sem JavaScript, o fluxo HTML tradicional continua disponível. Não há medição formal de desempenho p95, economia de cache, tráfego ou usabilidade com funcionários do hotel.

Melhorias futuras propostas:

- Datas no padrão brasileiro e identificação mais amigável das movimentações.
- Aprimoramento da gestão de unidades e validação de conversões.
- Exportação profissional XLSX e filtros adicionais na auditoria.
- Download e verificação de backups pela interface.
- Aviso de expiração de sessão e manutenção das ações do GitHub.
- Avaliação de integrações com WhatsApp e inteligência artificial, condicionada à validação de escopo (RC01–RC06 da TED 4).

Reservas, pagamentos, emissão fiscal e integrações externas não fazem parte da versão entregue. Nenhum dado real de hóspedes deve ser utilizado no ambiente de demonstração.

---

**UNIBALSAS · Análise e Desenvolvimento de Sistemas · Projeto acadêmico individual · 2026**
