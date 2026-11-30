# Roteiro para defesa individual

1. Problema: consumo manual sem baixa integrada. Objetivo: manter saldo, autoria e histórico coerentes.
2. POO: Produto encapsula saldo/mínimo com property e setters; Usuario é ABC; Atendente e Gestor herdam e sobrescrevem permite (polimorfismo); Consumo contém ItemConsumo; relações persistidas por FK.
3. Dunder methods: Produto.__str__ retorna nome e unidade; Produto.__eq__ compara identificador; Consumo.__len__ conta itens; Usuario.__str__ exibe login e perfil.
4. Persistência: SQLite grava consumo, itens, saídas e saldo na mesma transação BEGIN IMMEDIATE; qualquer exceção aciona rollback. Chave única previne reenvio duplicado. UPDATE condicional evita estoque negativo.
5. Demonstre cadastro, entrada 10, consumo 3, saldo 7, permissão negada, relatório e estorno. Execute os testes com o comando do README. Explique por que 19 testes aprovados não provam homologação.
6. Limites: ambiente acadêmico local, referências e credenciais sintéticas, sem bot ou integração externa. Metas de desempenho e usabilidade pendentes.
