"""Administração complementar à linha de base SRS."""
import csv, io, sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime, timedelta, date
from uuid import uuid4
from persistence import hash_senha
from services import Sistema, agora, periodo

class SistemaV2(Sistema):
    def exigir(self,u,acao):
        # Reconsulta a conta, inclusive quando o serviço é chamado fora da interface.
        super().exigir(self.usuario(u.id) if u else None,acao)
    def usuarios(self,u):
        self.exigir(u,'gestao')
        with self.repo.conexao() as c: return [dict(r) for r in c.execute('SELECT id,login,perfil,estado FROM usuarios ORDER BY login')]
    def criar_usuario(self,u,login,senha,perfil):
        self.exigir(u,'gestao'); login=login.strip()
        if not 3<=len(login)<=60 or perfil not in ('gestor','atendente') or not 10<=len(senha)<=128: raise ValueError('Login de 3 a 60 caracteres, senha de 10 a 128 e perfil válido.')
        with self.repo.conexao(True) as c:
            if c.execute('SELECT 1 FROM usuarios WHERE login=?',(login,)).fetchone(): raise ValueError('Login existente.')
            c.execute('INSERT INTO usuarios(login,senha,perfil) VALUES(?,?,?)',(login,hash_senha(senha),perfil)); self.auditar(c,u,'criar usuário',login)
    def alterar_usuario(self,u,id,perfil,estado,senha=''):
        self.exigir(u,'gestao')
        if perfil not in ('gestor','atendente') or estado not in (0,1) or (senha and not 10<=len(senha)<=128): raise ValueError('Dados inválidos.')
        if id==u.id and (perfil!='gestor' or not estado): raise ValueError('Não é possível remover o próprio acesso de gestor.')
        with self.repo.conexao(True) as c:
            if not c.execute('SELECT 1 FROM usuarios WHERE id=?',(id,)).fetchone(): raise ValueError('Conta inexistente.')
            c.execute('UPDATE usuarios SET perfil=?,estado=? WHERE id=?',(perfil,estado,id))
            if senha: c.execute('UPDATE usuarios SET senha=? WHERE id=?',(hash_senha(senha),id))
            self.auditar(c,u,'alterar usuário',str(id))
    def auditoria(self,u,inicio,fim,pagina=1):
        self.exigir(u,'gestao'); a,b=periodo(inicio,fim)
        with self.repo.conexao() as c:
            return [dict(r) for r in c.execute('SELECT a.data_hora,u.login,a.acao,a.referencia FROM auditoria a JOIN usuarios u ON u.id=a.usuario_id WHERE substr(a.data_hora,1,10) BETWEEN ? AND ? ORDER BY a.id DESC LIMIT 51 OFFSET ?',(a,b,(pagina-1)*50))]
    def _mov(self,c,m,item_id=None):
        id=super()._mov(c,m,item_id)
        c.execute('INSERT INTO auditoria(usuario_id,data_hora,acao,referencia) VALUES(?,?,?,?)',(m.usuario_id,m.data_hora,m.tipo+' de estoque',str(id)))
        return id
    def painel(self,u):
        self.exigir(u,'consulta'); hoje=date.today(); a=(hoje-timedelta(days=6)).isoformat(); b=hoje.isoformat()
        with self.repo.conexao() as c:
            n=c.execute('SELECT count(*) FROM consumos WHERE substr(data_hora,1,10)=?',(b,)).fetchone()[0]
            refs=c.execute('SELECT count(*) FROM referencias').fetchone()[0]
            rows=c.execute("SELECT substr(data_hora,1,10) dia,tipo,count(*) total FROM movimentos WHERE substr(data_hora,1,10) BETWEEN ? AND ? GROUP BY dia,tipo",(a,b)).fetchall()
        lookup={(r['dia'],r['tipo']):r['total'] for r in rows}
        return n,refs,[(d.strftime('%d/%m'),lookup.get((d.isoformat(),'entrada'),0),lookup.get((d.isoformat(),'saida'),0)) for d in (hoje-timedelta(days=i) for i in range(6,-1,-1))]
    def exportar(self,u,inicio,fim):
        self.exigir(u,'relatorio'); a,b=periodo(inicio,fim)
        with self.repo.conexao() as c:
            rows=c.execute('SELECT id,produto_id,tipo,quantidade,data_hora,usuario_id,original_id,justificativa FROM movimentos WHERE substr(data_hora,1,10) BETWEEN ? AND ? ORDER BY id',(a,b)).fetchall()
        out=io.StringIO(); w=csv.writer(out,delimiter=';'); w.writerow(['ID','Produto','Tipo','Quantidade','Data','Usuário','Original','Justificativa'])
        def safe(v):
            if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')): return "'"+v
            return v
        w.writerows([[safe(v) for v in r] for r in rows]); return '\ufeff'+out.getvalue()
    def backup(self,u):
        self.exigir(u,'gestao'); pasta=self.repo.caminho.parent/'backups'; pasta.mkdir(exist_ok=True)
        dest=pasta/('scalibur-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid4().hex[:8]+'.db')
        with self.repo.conexao() as c:
            with closing(sqlite3.connect(dest)) as target: c.backup(target)
        with self.repo.conexao(True) as c: self.auditar(c,u,'backup',dest.name)
        return dest
    def backups(self,u):
        self.exigir(u,'gestao'); return sorted((self.repo.caminho.parent/'backups').glob('scalibur-*.db'),reverse=True)
