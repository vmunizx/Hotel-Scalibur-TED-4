"""Extensões 2.1: consultas limitadas no SQLite e retirada justificada.

Não altera o esquema da versão 2.0.2. O saldo continua reconciliável pelos movimentos.
"""
from unicodedata import normalize, combining
from extensions import SistemaV2
from models import Produto, Movimentacao, quantidade
from services import agora

UNIDADES = {'un':'Unidade (un)', 'kg':'Quilograma (kg)', 'g':'Grama (g)',
            'L':'Litro (L)', 'ml':'Mililitro (ml)', 'cx':'Caixa (cx)', 'pct':'Pacote (pct)'}
LIMITES = (5, 10, 20, 50)
FILTROS = {'todos':'Todos', 'baixo':'Estoque baixo', 'normal':'Normal',
           'sem_minimo':'Sem mínimo definido', 'inativo':'Inativos'}

def normalizar(texto):
    return ''.join(c for c in normalize('NFD', texto.casefold()) if not combining(c))

class SistemaV21(SistemaV2):
    def produto(self, u, id, nome, unidade, minimo=None, editar=False, ativo=True):
        self.exigir(u, 'gestao')
        if unidade not in UNIDADES:
            raise ValueError('Selecione uma unidade de medida válida.')
        return super().produto(u,id,nome,unidade,minimo,editar,ativo)

    def pagina_produtos(self, u, busca='', situacao='todos', pagina=1, limite=10):
        self.exigir(u, 'consulta')
        u=self.usuario(u.id)
        if limite not in LIMITES or situacao not in FILTROS or pagina < 1:
            raise ValueError('Filtro ou paginação inválidos.')
        if not u.permite('gestao') and situacao == 'inativo':
            raise PermissionError('Acesso negado.')
        cond = ["instr(normalizar(id || ' ' || nome), ?) > 0 OR ? = ''"]
        params = [normalizar(busca.strip()), normalizar(busca.strip())]
        cond[0] = '(' + cond[0] + ')'
        if not u.permite('gestao'): cond.append('ativo=1')
        filtros = {'baixo':'ativo=1 AND minimo IS NOT NULL AND saldo<=minimo',
                   'normal':'ativo=1 AND minimo IS NOT NULL AND saldo>minimo',
                   'sem_minimo':'ativo=1 AND minimo IS NULL', 'inativo':'ativo=0'}
        if situacao in filtros: cond.append(filtros[situacao])
        where = ' AND '.join(cond)
        with self.repo.conexao() as c:
            c.create_function('normalizar',1,normalizar,deterministic=True)
            c.execute('BEGIN')  # count e página usam a mesma leitura consistente
            total = c.execute('SELECT count(*) FROM produtos WHERE '+where,params).fetchone()[0]
            paginas = max(1,(total+limite-1)//limite); pagina = min(pagina,paginas)
            rows = c.execute('SELECT id,nome,unidade,saldo,minimo,ativo FROM produtos WHERE '+where+
                             ' ORDER BY nome COLLATE NOCASE,id LIMIT ? OFFSET ?',
                             (*params,limite,(pagina-1)*limite)).fetchall()
        return [Produto(*tuple(r)) for r in rows],total,pagina,paginas

    def resumo_estoque(self,u):
        self.exigir(u,'consulta')
        with self.repo.conexao() as c:
            ativos,baixos,inativos = c.execute('''SELECT count(CASE WHEN ativo=1 THEN 1 END),
                count(CASE WHEN ativo=1 AND minimo IS NOT NULL AND saldo<=minimo THEN 1 END),
                count(CASE WHEN ativo=0 THEN 1 END) FROM produtos''').fetchone()
        return ativos,baixos,inativos

    def obter_produto(self,u,id):
        self.exigir(u,'gestao')
        with self.repo.conexao() as c:
            r=c.execute('SELECT id,nome,unidade,saldo,minimo,ativo FROM produtos WHERE id=?',(id,)).fetchone()
        if not r: raise ValueError('Produto não encontrado.')
        return Produto(*tuple(r))

    def retirada(self,u,id,q,justificativa):
        self.exigir(u,'gestao'); q=quantidade(q); justificativa=justificativa.strip()
        if not justificativa: raise ValueError('Informe o motivo da retirada.')
        with self.repo.conexao(True) as c:
            r=c.execute('SELECT nome,saldo,ativo FROM produtos WHERE id=?',(id,)).fetchone()
            if not r or not r['ativo']: raise ValueError('Produto inexistente ou inativo.')
            if r['saldo']<q: raise ValueError(f'Estoque insuficiente: {r["nome"]}. Disponível: {r["saldo"]}; solicitado: {q}. Nenhuma baixa realizada.')
            c.execute('UPDATE produtos SET saldo=saldo-? WHERE id=?',(q,id))
            return self._mov(c,Movimentacao(None,id,'saida',q,u.id,agora(),justificativa=justificativa))
