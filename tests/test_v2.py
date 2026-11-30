import unittest, tempfile, re, sqlite3
from pathlib import Path
from datetime import date
from persistence import Repositorio
from extensions import SistemaV2
from restore import restaurar
from models import Produto, Atendente, Gestor, ItemConsumo, Consumo, quantidade
from test_web import TestWeb as BaseWeb

class TestV2(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.repo=Repositorio(Path(self.tmp.name)/'test.db'); self.repo.iniciar(); self.repo.carga_demo(); self.s=SistemaV2(self.repo)
        self.g=self.s.usuario(1); self.a=self.s.usuario(2); self.h=date.today().isoformat()
    def test_novo_usuario(self):
        self.s.criar_usuario(self.g,'novo','SenhaTeste123','atendente'); self.assertEqual(self.s.autenticar('novo','SenhaTeste123').perfil,'atendente')
    def test_senha_hash(self):
        self.s.criar_usuario(self.g,'novo','SenhaTeste123','atendente')
        with self.repo.conexao() as c: self.assertNotIn('SenhaTeste123',c.execute("SELECT senha FROM usuarios WHERE login='novo'").fetchone()[0])
    def test_login_duplicado(self):
        with self.assertRaises(ValueError): self.s.criar_usuario(self.g,'gestor','SenhaTeste123','gestor')
    def test_senha_curta(self):
        with self.assertRaises(ValueError): self.s.criar_usuario(self.g,'novo','123','gestor')
    def test_perfil_invalido(self):
        with self.assertRaises(ValueError): self.s.criar_usuario(self.g,'novo','SenhaTeste123','admin')
    def test_autobloqueio(self):
        with self.assertRaises(ValueError): self.s.alterar_usuario(self.g,self.g.id,'atendente',1)
    def test_desativar(self):
        self.s.alterar_usuario(self.g,self.a.id,'atendente',0)
        with self.assertRaises(PermissionError): self.s.autenticar('atendente','Demo@2026')
        with self.assertRaises(PermissionError): self.s.produtos(self.a)
    def test_troca_senha(self):
        self.s.alterar_usuario(self.g,self.a.id,'atendente',1,'NovaSenha123')
        with self.assertRaises(PermissionError): self.s.autenticar('atendente','Demo@2026')
        self.assertEqual(self.s.autenticar('atendente','NovaSenha123').id,self.a.id)
    def test_conta_inexistente(self):
        with self.assertRaises(ValueError): self.s.alterar_usuario(self.g,999,'atendente',1)
    def test_usuarios_sem_hash(self):
        self.assertNotIn('senha',self.s.usuarios(self.g)[0])
    def test_atendente_admin(self):
        for f,args in [(self.s.usuarios,()),(self.s.criar_usuario,('novo','SenhaTeste123','gestor')),(self.s.alterar_usuario,(2,'gestor',1)),(self.s.auditoria,(self.h,self.h)),(self.s.backup,()),(self.s.backups,()),(self.s.exportar,(self.h,self.h))]:
            with self.subTest(f=f.__name__),self.assertRaises(PermissionError): f(self.a,*args)
    def test_auditoria_movimentos(self):
        self.s.produto(self.g,'P','Água','un'); self.s.entrada(self.g,'P',5); self.s.consumo(self.a,'Q101',[('P',1)],'k'); rows=self.s.auditoria(self.g,self.h,self.h); self.assertEqual([r['acao'] for r in rows],['saida de estoque','entrada de estoque','criar produto']); self.assertEqual(rows[0]['login'],'atendente')
    def test_auditoria_rollback(self):
        self.s.produto(self.g,'P','Água','un'); self.s.entrada(self.g,'P',5)
        before=self.s.auditoria(self.g,self.h,self.h)
        with self.assertRaises(ValueError): self.s.consumo(self.a,'Q101',[('P',1),('X',1)],'k')
        self.assertEqual(before,self.s.auditoria(self.g,self.h,self.h))
    def test_painel_vazio(self):
        n,refs,rows=self.s.painel(self.g); self.assertEqual((n,refs,len(rows)),(0,3,7)); self.assertEqual(sum(a+b for _,a,b in rows),0)
    def test_painel_dados(self):
        self.s.produto(self.g,'P','Água','un'); self.s.entrada(self.g,'P',5); self.s.consumo(self.a,'Q101',[('P',2)],'k'); n,_,rows=self.s.painel(self.g); self.assertEqual(n,1); self.assertEqual(rows[-1][1:],(1,1))
    def test_csv(self):
        self.s.produto(self.g,'=P','Água','un'); self.s.entrada(self.g,'=P',5); t=self.s.exportar(self.g,self.h,self.h); self.assertTrue(t.startswith('\ufeffID;')); self.assertIn("'=P",t)
    def test_csv_vazio(self): self.assertEqual(len(self.s.exportar(self.g,'2000-01-01','2000-01-01').splitlines()),1)
    def test_backup_recuperacao(self):
        self.s.produto(self.g,'P','Água','un'); self.s.entrada(self.g,'P',5); b=self.s.backup(self.g); self.assertIn(b,self.s.backups(self.g)); self.s.entrada(self.g,'P',2); dest=restaurar(b,Path(self.tmp.name)/'recuperado.db'); recovered=SistemaV2(Repositorio(dest)); self.assertEqual(recovered.produtos(self.g)[0].saldo,5); self.assertEqual(self.s.produtos(self.g)[0].saldo,7)
    def test_restore_nao_sobrescreve(self):
        b=self.s.backup(self.g)
        with self.assertRaises(ValueError): restaurar(b,self.repo.caminho)
    def test_restore_incompativel(self):
        b=Path(self.tmp.name)/'outro.db'; sqlite3.connect(b).close()
        with self.assertRaises(ValueError): restaurar(b,Path(self.tmp.name)/'novo.db')
    def test_paginacao_movimentos(self):
        self.s.produto(self.g,'P','Água','un'); [self.s.entrada(self.g,'P',1) for _ in range(55)]
        a=self.s.movimentos(self.g,self.h,self.h,'',1,51); b=self.s.movimentos(self.g,self.h,self.h,'',2,51); self.assertEqual(len(a),51); self.assertEqual(len(b),5); self.assertFalse(set(r['id'] for r in a[:50]) & set(r['id'] for r in b))
    def test_paginacao_historico(self):
        self.s.produto(self.g,'P','Água','un'); self.s.entrada(self.g,'P',55); [self.s.consumo(self.a,'Q101',[('P',1)],str(i)) for i in range(55)]
        _,a,n=self.s.relatorio(self.g,self.h,self.h,'',1,51); _,b,n2=self.s.relatorio(self.g,self.h,self.h,'',2,51); self.assertEqual((len(a),len(b),n,n2),(51,5,55,55))
    def test_seed_preserva_conta(self):
        self.s.alterar_usuario(self.g,self.a.id,'atendente',0); self.repo.carga_demo(); self.assertFalse(self.s.usuario(self.a.id).estado)
    def test_modelo_minimo(self):
        with self.assertRaises(ValueError): Produto('P','Água','un',0,-1)
    def test_modelo_vazio(self):
        with self.assertRaises(ValueError): Produto('P',' ','un')
    def test_item_invalido(self):
        with self.assertRaises(ValueError): ItemConsumo(None,None,'P',0)

class TestWebV2(BaseWeb):
    # Não repetir os testes herdados: a classe original já é descoberta.
    test_fluxo_web=None
    test_acesso_e_csrf=None
    def csrf(self,sid): return re.search('name="csrf" value="([^"]+)"',self.request('GET','/',cookie=sid)[1])[1]
    def test_permissao_csrf_valido(self):
        sid=self.login('atendente'); csrf=self.csrf(sid); self.assertEqual(self.request('POST','/produto',{'csrf':csrf,'id':'P','nome':'Água','unidade':'un'},sid)[0],403)
    def test_rotas_admin(self):
        sid=self.login('gestor')
        for path in ['/','/usuarios','/auditoria','/backup','/estoque','/relatorio','/consumo']:
            with self.subTest(path=path): self.assertEqual(self.request('GET',path,cookie=sid)[0],200)
    def test_rotas_negadas(self):
        sid=self.login('atendente')
        for path in ['/usuarios','/auditoria','/backup','/exportar']:
            self.assertEqual(self.request('GET',path,cookie=sid)[0],403)
    def test_sessao_revogada(self):
        g=self.login('gestor'); a=self.login('atendente'); csrf=self.csrf(g)
        self.assertEqual(self.request('POST','/usuario-editar',{'csrf':csrf,'id':'2','perfil':'atendente','estado':'0'},g)[0],303); self.assertIn('Acesso ao sistema',self.request('GET','/',cookie=a)[1])
    def test_backup_http(self):
        sid=self.login('gestor'); self.assertEqual(self.request('POST','/backup',{'csrf':self.csrf(sid)},sid)[0],303); self.assertIn('scalibur-',self.request('GET','/backup',cookie=sid)[1])
    def test_exportar_http(self):
        sid=self.login('gestor'); h=date.today().isoformat(); status,body,_=self.request('GET',f'/exportar?inicio={h}&fim={h}',cookie=sid); self.assertEqual(status,200); self.assertIn('ID;Produto;',body)
    def test_criar_usuario_http(self):
        sid=self.login('gestor'); self.assertEqual(self.request('POST','/usuario',{'csrf':self.csrf(sid),'login':'novo','senha':'SenhaTeste123','perfil':'atendente'},sid)[0],303); self.assertIn('novo',self.request('GET','/usuarios',cookie=sid)[1])
# Avoid discovery of imported base class, and non-callable test attributes.
del BaseWeb
