"""Testes opcionais de navegador real (Playwright); execute separadamente."""
import os, sys, unittest, tempfile, threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright, expect
from app import Aplicacao
from persistence import Repositorio

class TestInterface21(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw=sync_playwright().start(); cls.addClassCleanup(cls.pw.stop)
        options={'headless':True}
        if os.environ.get('SCALIBUR_CHROMIUM'): options['executable_path']=os.environ['SCALIBUR_CHROMIUM']
        cls.browser=cls.pw.chromium.launch(**options); cls.addClassCleanup(cls.browser.close)
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        repo=Repositorio(Path(self.tmp.name)/'teste.db'); repo.iniciar(); repo.carga_demo(); self.server=Aplicacao(('127.0.0.1',0),repo); self.s=self.server.sistema; self.g=self.s.usuario(1)
        self.s.produto(self.g,'P005','Refrigerante Coca-Cola','un',2); self.s.entrada(self.g,'P005',68)
        for i in range(23): self.s.produto(self.g,f'S{i:02}',f'Suco {i:02}','un')
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start(); self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)
        self.ctx=self.browser.new_context(viewport={'width':1280,'height':720}); self.addCleanup(self.ctx.close); self.page=self.ctx.new_page(); self.url=f'http://127.0.0.1:{self.server.server_port}'
    def login(self,user='gestor'):
        self.page.goto(self.url+'/'); self.page.locator('input[name=login]').fill(user); self.page.locator('input[name=senha]').fill('Demo@2026'); self.page.get_by_role('button',name='Entrar').click(); expect(self.page.get_by_role('heading',name='Painel operacional')).to_be_visible()
    def test_login_erro_inline(self):
        p=self.page; p.goto(self.url+'/'); p.locator('input[name=login]').fill('gestor'); p.locator('input[name=senha]').fill('incorreta'); p.get_by_role('button',name='Entrar').click(); expect(p.locator('.form-feedback')).to_contain_text('Credenciais inválidas'); expect(p.locator('input[name=login]')).to_have_value('gestor'); expect(p.locator('input[name=senha]')).to_have_value(''); self.assertEqual(p.url,self.url+'/')
    def test_layout_pesquisa_paginacao(self):
        self.login(); p=self.page; p.goto(self.url+'/estoque'); initial=p.locator('header').bounding_box(); p.locator('.content').evaluate('(el)=>el.scrollTop=el.scrollHeight'); self.assertEqual(p.locator('header').bounding_box()['y'],initial['y']); p.locator('input[name=busca]').fill('suco'); p.locator('select[name=limite]').select_option('5'); p.get_by_role('button',name='Pesquisar').click(); expect(p.locator('.pagination')).to_contain_text('1–5 de 23'); p.get_by_role('link',name='Próxima').click(); expect(p.locator('.pagination')).to_contain_text('6–10 de 23'); expect(p.locator('input[name=busca]')).to_have_value('suco'); expect(p.locator('tbody tr')).to_have_count(5)
    def test_validacao_cliente_e_servidor_sem_perder_campos(self):
        self.login(); p=self.page; p.goto(self.url+'/consumo'); p.locator('select[name=produto]').select_option('P005'); p.locator('select[name=ref]').select_option('H001'); p.locator('input[name=quantidade]').fill('70'); expect(p.locator('.item-error')).to_contain_text('Estoque insuficiente'); p.locator('input[name=confirmado]').check(); self.assertFalse(p.locator('form[action="/consumo"]').evaluate('(f)=>f.checkValidity()'))
        p.locator('input[name=quantidade]').fill('60'); # disponível na tela, mas outro operador baixa 10 antes do envio
        self.s.retirada(self.g,'P005',10,'Simular alteração concorrente')
        p.get_by_role('button',name='Confirmar consumo').click(); expect(p.locator('.form-feedback')).to_contain_text('Disponível: 58'); expect(p.locator('select[name=ref]')).to_have_value('H001'); expect(p.locator('input[name=quantidade]')).to_have_value('60'); self.assertEqual(p.url,self.url+'/consumo')
        p.locator('input[name=quantidade]').fill('2'); p.get_by_role('button',name='Confirmar consumo').click(); expect(p.locator('#toast')).to_contain_text('Protocolo'); self.assertEqual(self.s.obter_produto(self.g,'P005').saldo,56)
    def test_atendente_permissoes(self):
        self.login('atendente'); p=self.page; expect(p.locator('nav a[href="/estoque"]')).to_have_count(0); p.goto(self.url+'/produtos'); expect(p.get_by_role('heading',name='Consulta de produtos')).to_be_visible(); expect(p.locator('form[action="/produto"]')).to_have_count(0); self.assertEqual(p.goto(self.url+'/estoque').status,403)
    def test_processando_e_unidades(self):
        self.login(); p=self.page; p.goto(self.url+'/estoque'); p.locator('.new-product summary').click(); f=p.locator('form[action="/produto"]'); expect(f.locator('select[name=unidade] option')).to_have_count(7); f.locator('input[name=id]').fill('P999'); f.locator('input[name=nome]').fill('Produto teste'); f.locator('select[name=unidade]').select_option('cx'); f.locator('input[name=minimo]').fill('3')
        original=self.s.produto
        def delayed(*args,**kw):
            import time; time.sleep(0.7); return original(*args,**kw)
        self.s.produto=delayed
        f.get_by_role('button',name='Salvar').click(); expect(f.locator('button')).to_be_disabled(); expect(f.locator('button')).to_contain_text('Processando'); expect(p.locator('#toast')).to_contain_text('Operação concluída'); self.assertEqual(self.s.obter_produto(self.g,'P999').unidade,'cx')

if __name__=='__main__': unittest.main(verbosity=2)
