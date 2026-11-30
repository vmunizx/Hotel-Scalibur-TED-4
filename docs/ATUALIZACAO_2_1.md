# Atualização segura no GitHub Codespaces — 2.0.2 → 2.1

## 1. Preservar o trabalho anterior

Abra o mesmo Codespace e confira no terminal se está em `/workspaces/Hotel-Scalibur-TED-4` e se `app.py` existe (`pwd`, `ls -la`). Se o servidor estiver rodando, pressione Ctrl+C no terminal do servidor. Não crie outro Codespace se o atual estiver apenas reconectando.

O repositório anterior foi criado como público. Antes de fazer push, recomendamos mudar a visibilidade para privada e revisar os arquivos, pois o README histórico pode conter identificação acadêmica. Não publique credenciais reais, PDFs pessoais, bancos, dados corporativos ou de hóspedes. O pacote 2.1 não contém esses dados.

Se a base anterior era `data/demo.db`, crie uma cópia consistente usando o `restore.py` existente. O comando abaixo apenas faz backup se a base existir; não gera uma nova base nem sobrescreve uma cópia existente.

```sh
if [ -f data/demo.db ]; then python restore.py data/demo.db "data/demo-antes-v2.1-$(date +%Y%m%d-%H%M%S).db"; fi
```

Se usava outro arquivo `--db`, adapte o caminho. Mantenha uma cópia privada também fora do Codespace em armazenamento autorizado; excluir o Codespace pode apagar arquivos não versionados. A base do computador pessoal não foi recuperada.

## 2. Versionar a base 2.0.2 antes de substituir o código

Se você ainda não salvou a versão 2.0.2, execute estes comandos no terminal do repositório. Não use `git add .` nesta etapa; o ZIP importado e os bancos não devem ser enviados.

```sh
git status --short
git add .github .gitignore README.md requirements.txt app.py extensions.py models.py persistence.py restore.py services.py static scripts tests docs data/.gitkeep
git diff --cached --name-only
```

Revise a lista. Se aparecer .db, .zip, dados confidenciais ou PDFs pessoais, não faça commit/push até resolver. O Git pode indicar que alguns caminhos não existem se o pacote anterior não estiver completo. Depois da conferência, faça o commit se houver alterações e crie a tag, caso ainda não exista:

```sh
git commit -m "Preserva Hotel Scalibur 2.0.2"
git tag v2.0.2
```

Se o repositório estiver privado e o conteúdo tiver sido revisado, salve a versão estável também na nuvem antes de criar a branch:

```sh
git push origin main
git push origin v2.0.2
```

Em seguida, crie a branch de desenvolvimento:

```sh
git switch -c feature/scalibur-v2.1
```

Se a versão já tiver commit ou tag, não recrie a tag e não force alterações; confirme com `git log -1` e `git tag`. Se a branch já existir, use `git switch feature/scalibur-v2.1`. Envie a branch e tag ao GitHub somente após confirmar visibilidade e conteúdo. Enquanto não houver push, o commit ainda está local ao Codespace.

## 3. Importar a nova versão

Baixe `Hotel_Scalibur_2_1_Codespaces.zip` e arraste-o para o Explorador do VS Code online, na raiz do repositório. Não abra o ZIP como texto. No terminal, confira a listagem e extraia:

```sh
unzip -l Hotel_Scalibur_2_1_Codespaces.zip
unzip -o Hotel_Scalibur_2_1_Codespaces.zip
```

A extração atualiza o código e a documentação; não há arquivo .db dentro do ZIP. `data/.gitkeep` é apenas um arquivo vazio para a pasta existir, e não afeta os bancos. `.git` não está no pacote. Se houver arquivos de trabalho modificados além da versão 2.0.2, preserve-os antes de extrair. O ZIP de importação é ignorado pela nova `.gitignore`. Não apague a pasta data.

## 4. Testar e executar

```sh
python -m unittest discover -s tests -v
node --test js_tests/validation.test.js
```

Esperado: 75 testes Python e 7 JavaScript aprovados. O segundo comando exige Node 18+ e não é obrigatório para iniciar o sistema. O Python não depende de Node em execução. Para registrar saída Python no Linux:

```sh
python -m unittest discover -s tests -v > docs/resultado_testes_codespaces.txt 2>&1
tail -n 5 docs/resultado_testes_codespaces.txt
```

Se `data/demo.db` existe, não execute o script demo novamente. Se não existe e você quer uma base sintética nova:

```sh
python scripts/demo.py data/demo.db
```

Inicie usando a mesma base anterior:

```sh
python app.py --db data/demo.db
```

Na aba Portas, abra o endereço encaminhado da porta 8000 com visibilidade privada. Valide com `docs/VALIDACAO_V21.md` antes de concluir a atualização. O cabeçalho deve mostrar V2.1. A configuração `.devcontainer` vale para ambientes novos; não é necessário reconstruir o Codespace existente para executar o código.

## 5. Salvar a revisão no GitHub, depois da validação

```sh
git status --short
git add .devcontainer .github .gitignore README.md requirements.txt app.py extensions.py inventory.py models.py persistence.py restore.py services.py views21.py static scripts tests js_tests browser_tests docs data/.gitkeep
git diff --cached --name-only
```

Revise os arquivos e confirme que nenhum banco, ZIP, credencial real ou documento pessoal foi adicionado. Após a conferência:

```sh
git commit -m "Hotel Scalibur 2.1: usabilidade e estoque paginado"
git push -u origin feature/scalibur-v2.1
```

Quando a revisão estiver validada, abra um pull request de feature/scalibur-v2.1 para main e confira GitHub Actions. Só então conclua o merge. O ambiente Codespaces e o repositório são distintos: código local precisa de commit/push para estar disponível em outro computador. A porta privada do aplicativo não é um serviço permanente; feche o servidor e pare o Codespace ao terminar.

## 6. Voltar à versão anterior se necessário

Pare o servidor. A tag `v2.0.2` mantém o código histórico, e o banco de backup tem os dados anteriores à atualização. Não use reset destrutivo. Abra a tag em uma nova branch (`git switch -c recuperacao-v202 v2.0.2`) e, se quiser testar os dados anteriores, execute a aplicação apontando explicitamente para a cópia criada no passo 1. A versão 2.1 não requer conversão das tabelas, mas o backup protege contra alterações operacionais feitas após a atualização.
