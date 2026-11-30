"""Regressões das melhorias MC01–MC16; HTTP usa banco temporário."""
import unittest, tempfile, threading, http.client, re, json
from pathlib import Path
from datetime import date
from urllib.parse import urlencode
from persistence import Repositorio
from inventory import SistemaV21
from extensions import SistemaV2
from app import Aplicacao

class TestInventario21(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.repo=Repositorio(Path(self.tmp.name)/'db.sqlite'); self.repo.iniciar(); self.repo.carga_demo()
        self.s=SistemaV21(self.repo); self.g=self.s.usuario(1); self.a=self.s.usuario(2); self.h=date.today().isoformat()
        self.s.produto(self.g,'P001','Água mineral','un',2); self.s.entrada(self.g,'P001',10)
    def test_paginas_sem_sobreposicao(self):
        for i in range(27): self.s.produto(self.g,f'X{i:02}','Sabonete','un')
        a,n,p,m=self.s.pagina_produtos(self.g,pagina=1,limite=10); b,_,_,_=self.s.pagina_produtos(self.g,pagina=2,limite=10); z,_,p,m=self.s.pagina_produtos(self.g,pagina=999,limite=10)
        self.assertEqual((len(a),len(b),len(z),n,p,m),(10,10,8,28,3,3)); self.assertFalse({x.id for x in a}&{x.id for x in b})
    def test_pesquisa_acento_codigo_literal(self):
        for term in ['AGUA','p001','água']:
            self.assertEqual([p.id for p in self.s.pagina_produtos(self.g,term)[0]],['P001'])
        self.assertEqual(self.s.pagina_produtos(self.g,"' OR 1=1 --")[1],0)
        self.assertEqual(self.s.pagina_produtos(self.g,'%')[1],0)
    def test_filtros(self):
        self.s.produto(self.g,'B','Sabão','un',0); self.s.produto(self.g,'C','Toalha','un'); self.s.produto(self.g,'D','Suco','un',1,False,False)
        for f,ids in [('baixo',['B']),('normal',['P001']),('sem_minimo',['C']),('inativo',['D'])]: self.assertEqual([p.id for p in self.s.pagina_produtos(self.g,situacao=f)[0]],ids)
        self.assertEqual(self.s.resumo_estoque(self.g),(3,1,1))
    def test_atendente_somente_consulta(self):
        self.s.produto(self.g,'D','Suco','un',1,False,False)
        self.assertEqual(self.s.pagina_produtos(self.a)[1],1)
        with self.assertRaises(PermissionError): self.s.pagina_produtos(self.a,situacao='inativo')
        with self.assertRaises(PermissionError): self.s.obter_produto(self.a,'P001')
        with self.assertRaises(PermissionError): self.s.retirada(self.a,'P001',1,'teste')
    def test_limites_invalidos(self):
        for kw in [{'limite':10000},{'pagina':0},{'situacao':'x'}]:
            with self.assertRaises(ValueError): self.s.pagina_produtos(self.g,**kw)
    def test_vazio_e_pagina(self):
        self.assertEqual(self.s.pagina_produtos(self.g,'naoexiste',pagina=99),([],0,1,1))
    def test_unidade_padronizada(self):
        for unit in ['100','', 'caixas']:
            with self.assertRaises(ValueError): self.s.produto(self.g,'P002','Produto',unit)
        self.s.produto(self.g,'P002','Produto','cx'); self.assertEqual(self.s.obter_produto(self.g,'P002').unidade,'cx')
    def test_atualizacao_preserva_tabelas_e_contas(self):
        old=SistemaV2(self.repo); old.criar_usuario(self.g,'operador','SenhaTeste2026','atendente'); old.consumo(self.a,'Q101',[('P001',2)],'anterior')
        with self.repo.conexao(True) as c:
            c.execute('DROP INDEX idx_produtos_nome_id'); c.execute('DROP INDEX idx_movimentos_produto_id')
        def snapshot():
            with self.repo.conexao() as c:
                return {t:[tuple(r) for r in c.execute('SELECT * FROM '+t+' ORDER BY rowid')] for t in ('usuarios','produtos','referencias','consumos','itens','movimentos','auditoria')}
        before=snapshot(); self.repo.iniciar(); self.repo.carga_demo(); self.assertEqual(before,snapshot()); self.assertEqual(self.s.autenticar('operador','SenhaTeste2026').perfil,'atendente')
    def test_unidade_antiga_preservada(self):
        old=SistemaV2(self.repo); old.produto(self.g,'L','Legado','100'); old.entrada(self.g,'L',2)
        self.repo.iniciar(); p=self.s.obter_produto(self.g,'L'); self.assertEqual((p.unidade,p.saldo),('100',2))
        self.s.produto(self.g,'L','Legado','un',editar=True); self.assertEqual(self.s.obter_produto(self.g,'L').saldo,2)
    def test_retirada_auditada_e_estorno(self):
        id=self.s.retirada(self.g,'P001',3,'Avaria sintética'); self.assertEqual(self.s.obter_produto(self.g,'P001').saldo,7)
        mov=self.s.movimentos(self.g,self.h,self.h,'P001')[0]; self.assertEqual((mov['id'],mov['tipo'],mov['quantidade'],mov['usuario_id'],mov['justificativa']),(id,'saida',3,self.g.id,'Avaria sintética'))
        self.assertEqual(self.s.auditoria(self.g,self.h,self.h)[0]['referencia'],str(id)); self.s.estornar(self.g,id,'Correção'); self.assertEqual(self.s.obter_produto(self.g,'P001').saldo,10)
    def test_retirada_invalida(self):
        before=self.s.movimentos(self.g,self.h,self.h)
        for q,m in [(11,'teste'),(1,''),(0,'teste')]:
            with self.assertRaises(ValueError): self.s.retirada(self.g,'P001',q,m)
        self.assertEqual(self.s.movimentos(self.g,self.h,self.h),before); self.assertEqual(self.s.obter_produto(self.g,'P001').saldo,10)
    def test_mensagem_saldo_agregado_rollback(self):
        with self.assertRaisesRegex(ValueError,r'Disponível: 10; solicitado: 11'):
            self.s.consumo(self.a,'Q101',[('P001',6),('P001',5)],'chave')
        self.assertEqual(self.s.obter_produto(self.g,'P001').saldo,10); self.assertEqual(self.s.relatorio(self.g,self.h,self.h)[2],0)
    def test_reativacao_historico(self):
        self.s.produto(self.g,'P001','Água','un',2,True,False)
        with self.assertRaises(ValueError): self.s.retirada(self.g,'P001',1,'teste')
        self.s.produto(self.g,'P001','Água','un',2,True,True); self.assertEqual(self.s.obter_produto(self.g,'P001').saldo,10); self.assertEqual(len(self.s.movimentos(self.g,self.h,self.h,'P001')),1)

class TestHttp21(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        repo=Repositorio(Path(self.tmp.name)/'web.db'); repo.iniciar(); repo.carga_demo()
        self.server=Aplicacao(('127.0.0.1',0),repo); self.s=self.server.sistema; self.g=self.s.usuario(1)
        self.s.produto(self.g,'P1','Água','un',2); self.s.entrada(self.g,'P1',10)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start(); self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)
    def req(self,method,path,data=None,cookie='',async_=False):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        try:
            c.request(method,path,urlencode(data,doseq=True) if data is not None else None,{'Cookie':cookie,'Content-Type':'application/x-www-form-urlencoded','Accept':'application/json' if async_ else 'text/html'})
            r=c.getresponse(); body=r.read().decode(); return r.status,json.loads(body) if 'application/json' in (r.getheader('Content-Type') or '') else body,r.getheader('Set-Cookie')
        finally: c.close()
    def login(self,user='gestor'):
        _,html,cookie=self.req('GET','/'); token=re.search('name="csrf" value="([^"]+)"',html)[1]
        st,result,sid=self.req('POST','/login',{'csrf':token,'login':user,'senha':'Demo@2026'},cookie.split(';')[0],True); self.assertEqual(st,200); self.assertTrue(result['ok']); return sid.split(';')[0]
    def form(self,sid,path='/'):
        status,html,_=self.req('GET',path,cookie=sid); self.assertEqual(status,200); return re.search('name="csrf" value="([^"]+)"',html)[1],html
    def test_login_json_erro_e_sucesso(self):
        _,html,cookie=self.req('GET','/'); token=re.search('name="csrf" value="([^"]+)"',html)[1]; cookie=cookie.split(';')[0]
        st,r,_=self.req('POST','/login',{'csrf':token,'login':'gestor','senha':'SenhaIncorreta#123'},cookie,True); self.assertEqual(st,403); self.assertFalse(r['ok']); self.assertNotIn('SenhaIncorreta#123',str(r)); self.login()
    def test_favicon_preserva_token(self):
        _,html,cookie=self.req('GET','/'); token=re.search('name="csrf" value="([^"]+)"',html)[1]; cookie=cookie.split(';')[0]
        self.assertEqual(self.req('GET','/favicon.ico',cookie=cookie)[0],204); self.assertEqual(self.req('GET','/desconhecido',cookie=cookie)[0],404)
        self.assertEqual(self.req('POST','/login',{'csrf':token,'login':'gestor','senha':'Demo@2026'},cookie,True)[0],200)
    def test_rotas_separadas(self):
        a=self.login('atendente'); _,html=self.form(a,'/produtos'); self.assertNotIn('href="/estoque"',html); self.assertNotIn('action="/produto"',html); self.assertIn('Ver movimentos',html)
        self.assertEqual(self.req('GET','/estoque',cookie=a)[0],403); self.assertEqual(self.req('GET','/movimentos',cookie=a)[0],200); self.assertIn('href="/estoque"',self.form(self.login(),'/estoque')[1])
    def test_lista_paginada_e_filtro(self):
        for i in range(16): self.s.produto(self.g,f'Q{i:02}',f'Suco {i:02}','un')
        g=self.login(); _,html=self.form(g,'/estoque?limite=5&pagina=2&busca=Suco'); self.assertIn('Página 2 de 4',html); self.assertIn('6–10 de 16 produtos',html); self.assertNotIn('Suco 00',html); self.assertIn('Suco 05',html); self.assertIn('busca=Suco',html)
    def test_formulario_acao_individual(self):
        g=self.login(); _,html=self.form(g,'/estoque?gerenciar=P1'); self.assertIn('Gerenciar P1',html); self.assertIn('action="/retirada"',html); self.assertIn('name="unidade"',html); self.assertIn('value="un" selected',html)
    def test_dashboard_limitado(self):
        for i in range(12): self.s.produto(self.g,f'Z{i:02}',f'Alerta {i:02}','un',1)
        _,html=self.form(self.login()); self.assertIn('Alerta 04',html); self.assertNotIn('Alerta 05',html); self.assertIn('Ver todos os alertas',html)
    def test_json_erro_preserva_chave_idempotente(self):
        g=self.login(); csrf,html=self.form(g,'/consumo'); key=re.search('name="chave" value="([^"]+)"',html)[1]
        data={'csrf':csrf,'ref':'Q101','produto':['P1','P1'],'quantidade':['6','5'],'chave':key,'confirmado':'1'}
        status,r,_=self.req('POST','/consumo',data,g,True); self.assertEqual(status,400); self.assertIn('solicitado: 11',r['mensagem']); self.assertEqual(self.s.obter_produto(self.g,'P1').saldo,10)
        data['quantidade']=['2','3']; status,r,_=self.req('POST','/consumo',data,g,True); self.assertEqual(status,200); status2,r2,_=self.req('POST','/consumo',data,g,True); self.assertEqual(status2,200); self.assertEqual(r,r2); self.assertEqual(self.s.obter_produto(self.g,'P1').saldo,5)
    def test_json_csrf_e_acesso(self):
        a=self.login('atendente'); csrf,_=self.form(a); fields={'csrf':csrf,'id':'P1','quantidade':'2','justificativa':'teste'}
        self.assertEqual(self.req('POST','/retirada',fields,a,True)[0],403); g=self.login(); self.assertEqual(self.req('POST','/retirada',{**fields,'csrf':'incorreto'},g,True)[0],403); self.assertEqual(self.s.obter_produto(self.g,'P1').saldo,10)
    def test_json_retirada(self):
        g=self.login(); csrf,_=self.form(g); status,r,_=self.req('POST','/retirada',{'csrf':csrf,'id':'P1','quantidade':'2','justificativa':'avaria'},g,True); self.assertEqual(status,200); self.assertEqual(r['destino'],'/estoque'); self.assertEqual(self.s.obter_produto(self.g,'P1').saldo,8)
    def test_global_js_e_estilo(self):
        g=self.login(); _,html=self.form(g); self.assertEqual(html.count('src="/ui.js"'),1); self.assertIn('class="content"',html); self.assertIn('data-saldo="10"',self.form(g,'/consumo')[1]); self.assertIn('fetch(',self.req('GET','/ui.js')[1]); self.assertIn('grid-template-rows:auto minmax(0,1fr)',self.req('GET','/style.css')[1])
