from datetime import datetime,date
from uuid import uuid4
from models import *
from persistence import verificar

def agora(): return datetime.now().isoformat(timespec='seconds')
def periodo(inicio,fim):
    try: a,b=date.fromisoformat(inicio),date.fromisoformat(fim)
    except (ValueError,TypeError): raise ValueError('Informe datas de início e fim válidas.') from None
    if a>b: raise ValueError('Período inválido.')
    return a.isoformat(),b.isoformat()
class Sistema:
    def __init__(self,repo): self.repo=repo
    def usuario(self,id):
        with self.repo.conexao() as c: r=c.execute('SELECT * FROM usuarios WHERE id=?',(id,)).fetchone()
        return self._usuario(r) if r else None
    def _usuario(self,r): return (Gestor if r['perfil']=='gestor' else Atendente)(r['id'],r['login'],bool(r['estado']))
    def autenticar(self,login,senha):
        with self.repo.conexao() as c: r=c.execute('SELECT * FROM usuarios WHERE login=?',(login,)).fetchone()
        if not r or not r['estado'] or not verificar(senha,r['senha']): raise PermissionError('Credenciais inválidas ou sessão encerrada.')
        return self._usuario(r)
    def exigir(self,u,acao):
        if not u or not u.permite(acao): raise PermissionError('Acesso negado.')
    def auditar(self,c,u,acao,ref): c.execute('INSERT INTO auditoria(usuario_id,data_hora,acao,referencia) VALUES(?,?,?,?)',(u.id,agora(),acao,ref))
    def produto(self,u,id,nome,unidade,minimo=None,editar=False,ativo=True):
        self.exigir(u,'gestao'); p=Produto(id.strip(),nome,unidade,0,minimo,ativo)
        with self.repo.conexao(True) as c:
            if editar:
                if not c.execute('UPDATE produtos SET nome=?,unidade=?,minimo=?,ativo=? WHERE id=?',(p.nome,p.unidade,p.minimo,p.ativo,p.id)).rowcount: raise ValueError('Produto não encontrado.')
            else:
                if c.execute('SELECT 1 FROM produtos WHERE id=?',(p.id,)).fetchone(): raise ValueError('Código duplicado.')
                c.execute('INSERT INTO produtos(id,nome,unidade,minimo,ativo) VALUES(?,?,?,?,?)',(p.id,p.nome,p.unidade,p.minimo,p.ativo))
            self.auditar(c,u,'editar produto' if editar else 'criar produto',p.id)
    def produtos(self,u):
        self.exigir(u,'consulta')
        with self.repo.conexao() as c: return [Produto(*tuple(r)) for r in c.execute('SELECT id,nome,unidade,saldo,minimo,ativo FROM produtos ORDER BY nome')]
    def referencias(self,u,busca=''):
        self.exigir(u,'consumo')
        with self.repo.conexao() as c: return [ReferenciaHospedagem(*tuple(r)) for r in c.execute('SELECT * FROM referencias WHERE id LIKE ? OR identificador LIKE ? ORDER BY id',('%'+busca+'%','%'+busca+'%'))]
    def referencia(self,u,id,tipo,codigo):
        self.exigir(u,'gestao')
        if not id.strip() or not codigo.strip() or tipo not in ('quarto','hospede'): raise ValueError('Referência inválida.')
        with self.repo.conexao(True) as c:
            c.execute('INSERT INTO referencias VALUES(?,?,?)',(id.strip(),tipo,codigo.strip())); self.auditar(c,u,'criar referencia',id)
    def _mov(self,c,m,item_id=None):
        return c.execute('INSERT INTO movimentos(produto_id,tipo,quantidade,usuario_id,data_hora,consumo_id,original_id,justificativa,item_id) VALUES(?,?,?,?,?,?,?,?,?)',(m.produto_id,m.tipo,m.quantidade,m.usuario_id,m.data_hora,m.consumo_id,m.original_id,m.justificativa,item_id)).lastrowid
    def entrada(self,u,id,q):
        self.exigir(u,'gestao'); q=quantidade(q)
        with self.repo.conexao(True) as c:
            if not c.execute('UPDATE produtos SET saldo=saldo+? WHERE id=? AND ativo=1',(q,id)).rowcount: raise ValueError('Produto inexistente ou inativo.')
            return self._mov(c,Movimentacao(None,id,'entrada',q,u.id,agora()))
    def consumo(self,u,ref,itens,chave):
        self.exigir(u,'consumo')
        if not chave or len(chave)>100: raise ValueError('Chave inválida.')
        agrupados={}
        for id,q in itens: agrupados[id]=quantidade(agrupados.get(id,0)+quantidade(q))
        if not agrupados: raise ValueError('Adicione ao menos um item.')
        with self.repo.conexao(True) as c:
            anterior=c.execute('SELECT * FROM consumos WHERE chave=?',(chave,)).fetchone()
            if anterior:
                orig={r['produto_id']:r['quantidade'] for r in c.execute('SELECT * FROM itens WHERE consumo_id=?',(anterior['id'],))}
                if anterior['usuario_id']!=u.id or anterior['referencia_id']!=ref or orig!=agrupados: raise ValueError('Chave já utilizada para outro lançamento.')
                return anterior['protocolo']
            if not c.execute('SELECT 1 FROM referencias WHERE id=?',(ref,)).fetchone(): raise ValueError('Referência não encontrada.')
            data=agora(); protocolo=uuid4().hex; consumo=Consumo(None,data,protocolo,ref,u.id,tuple(ItemConsumo(None,None,id,q) for id,q in agrupados.items()))
            cid=c.execute('INSERT INTO consumos(data_hora,protocolo,referencia_id,usuario_id,chave) VALUES(?,?,?,?,?)',(data,protocolo,ref,u.id,chave)).lastrowid
            for item in consumo.itens:
                r=c.execute('SELECT nome,saldo,ativo FROM produtos WHERE id=?',(item.produto_id,)).fetchone()
                if not r: raise ValueError('Produto inexistente: '+item.produto_id)
                if not r['ativo']: raise ValueError('Produto inativo: '+r['nome'])
                if r['saldo']<item.quantidade:
                    raise ValueError(f'Estoque insuficiente: {r["nome"]}. Disponível: {r["saldo"]}; solicitado: {item.quantidade}. Nenhuma baixa realizada.')
                # BEGIN IMMEDIATE mantém validação e atualização na mesma transação.
                if not c.execute('UPDATE produtos SET saldo=saldo-? WHERE id=? AND ativo=1 AND saldo>=?',(item.quantidade,item.produto_id,item.quantidade)).rowcount:
                    raise ValueError('Saldo alterado. Atualize a consulta e tente novamente.')
                iid=c.execute('INSERT INTO itens(consumo_id,produto_id,quantidade) VALUES(?,?,?)',(cid,item.produto_id,item.quantidade)).lastrowid
                self._mov(c,Movimentacao(None,item.produto_id,'saida',item.quantidade,u.id,data,cid),iid)
            return protocolo
    def estornar(self,u,id,justificativa):
        self.exigir(u,'gestao'); justificativa=justificativa.strip()
        if not justificativa: raise ValueError('Justificativa obrigatória.')
        with self.repo.conexao(True) as c:
            r=c.execute('SELECT * FROM movimentos WHERE id=?',(id,)).fetchone()
            if not r or r['tipo']=='estorno' or c.execute('SELECT 1 FROM movimentos WHERE original_id=?',(id,)).fetchone(): raise ValueError('Movimento inválido ou já estornado.')
            delta=r['quantidade'] if r['tipo']=='saida' else -r['quantidade']
            if not c.execute('UPDATE produtos SET saldo=saldo+? WHERE id=? AND saldo+?>=0',(delta,r['produto_id'],delta)).rowcount: raise ValueError('Saldo insuficiente para estorno.')
            return self._mov(c,Movimentacao(None,r['produto_id'],'estorno',r['quantidade'],u.id,agora(),r['consumo_id'],id,justificativa))
    def movimentos(self,u,inicio,fim,produto='',pagina=1,limite=500):
        self.exigir(u,'consulta'); a,b=periodo(inicio,fim)
        with self.repo.conexao() as c: return [dict(r) for r in c.execute('SELECT id,produto_id,tipo,quantidade,data_hora'+(',usuario_id,original_id,justificativa' if u.permite('relatorio') else '')+' FROM movimentos WHERE substr(data_hora,1,10) BETWEEN ? AND ? AND (?=\'\' OR produto_id=?) ORDER BY id DESC LIMIT ? OFFSET ?',(a,b,produto,produto,limite,(pagina-1)*(limite-1)))]
    def relatorio(self,u,inicio,fim,ref='',pagina=1,limite=500):
        self.exigir(u,'relatorio'); a,b=periodo(inicio,fim)
        with self.repo.conexao() as c:
            totais=[dict(r) for r in c.execute('SELECT produto_id,tipo,sum(quantidade) total FROM movimentos WHERE substr(data_hora,1,10) BETWEEN ? AND ? GROUP BY produto_id,tipo ORDER BY produto_id,tipo',(a,b))]
            historico=[dict(r) for r in c.execute('SELECT c.protocolo,c.referencia_id,c.data_hora,i.produto_id,i.quantidade, EXISTS(SELECT 1 FROM movimentos m JOIN movimentos e ON e.original_id=m.id WHERE m.item_id=i.id) estornado FROM consumos c JOIN itens i ON i.consumo_id=c.id WHERE substr(c.data_hora,1,10) BETWEEN ? AND ? AND (?=\'\' OR c.referencia_id=?) ORDER BY c.id DESC,i.id DESC LIMIT ? OFFSET ?',(a,b,ref,ref,limite,(pagina-1)*(limite-1)))]
            n=c.execute('SELECT count(*) FROM consumos WHERE substr(data_hora,1,10) BETWEEN ? AND ?',(a,b)).fetchone()[0]
            return totais,historico,n
