# Modelo de classes de implementação

```mermaid
classDiagram
Usuario <|-- Atendente
Usuario <|-- Gestor
Usuario "1" --> "0..*" Consumo : registra
Usuario "1" --> "0..*" Movimentacao : registra
ReferenciaHospedagem "1" --> "0..*" Consumo : vincula
Consumo "1" *-- "1..*" ItemConsumo : possui
Produto "1" --> "0..*" ItemConsumo
Produto "1" --> "0..*" Movimentacao
ItemConsumo "1" --> "1" Movimentacao : saída vinculada
Movimentacao "0..1" --> "0..1" Movimentacao : estorno de original
Consumo "0..1" --> "0..*" Movimentacao
class Usuario {
  +id
  +login
  +estado
  +perfil
  +permite(acao)
}
class Produto {
  +id
  +nome
  +unidade
  -_saldo
  -_minimo
  +ativo
  +alerta
}
class ReferenciaHospedagem {
  +id
  +tipo
  +identificador_operacional
}
class Consumo {
  +id
  +data_hora
  +protocolo
  +referencia_id
  +usuario_id
  +itens
}
class ItemConsumo {
  +id
  +consumo_id
  +produto_id
  +quantidade
}
class Movimentacao {
  +id
  +produto_id
  +tipo
  +quantidade
  +usuario_id
  +data_hora
  +consumo_id
  +original_id
  +justificativa
}
```
Os relacionamentos persistentes são representados por chaves estrangeiras; a composição de Consumo é representada por uma tupla de itens no domínio. O item_id é vínculo no banco. O modelo da TED 3 (p. 15) é a referência; esta versão explicita as extensões técnicas.

## Extensões de serviço na versão 2.0

```mermaid
classDiagram
Sistema <|-- SistemaV2
Sistema --> Repositorio
Sistema --> Usuario
SistemaV2 --> Repositorio
class SistemaV2 {
 +usuarios(usuario)
 +criar_usuario(usuario, login, senha, perfil)
 +alterar_usuario(usuario, id, perfil, estado, senha)
 +auditoria(usuario, inicio, fim, pagina)
 +painel(usuario)
 +exportar(usuario, inicio, fim)
 +backup(usuario)
 +backups(usuario)
}
```
A extensão preserva o modelo de domínio e acrescenta responsabilidades de serviço, sem redefinir as seis classes da TED 3.

## Extensão de serviço 2.1

```mermaid
classDiagram
Sistema <|-- SistemaV2
SistemaV2 <|-- SistemaV21
SistemaV21 --> Repositorio
SistemaV21 --> Produto
SistemaV21 --> Movimentacao
class SistemaV21 {
 +produto(usuario, id, nome, unidade, minimo, editar, ativo)
 +pagina_produtos(usuario, busca, situacao, pagina, limite)
 +resumo_estoque(usuario)
 +obter_produto(usuario, id)
 +retirada(usuario, id, quantidade, justificativa)
}
```
A revisão conserva os seis conceitos da SRS, as associações, as tabelas e a transação de consumo. Uma retirada administrativa é uma Movimentacao de tipo saída, sem referência de consumo, com justificativa e autor. A correção é por estorno vinculado. `views21` e o JavaScript são componentes de apresentação e não alteram o domínio.
