import unittest,tempfile,sqlite3
from pathlib import Path
from datetime import date
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from persistence import Repositorio
from services import Sistema
from models import Produto,ItemConsumo,Consumo,Atendente,Gestor
class TestSistema(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.repo=Repositorio(Path(self.tmp.name)/'test.db'); self.repo.iniciar(); self.repo.carga_demo(); self.s=Sistema(self.repo)
        self.g=self.s.autenticar('gestor','Demo@2026'); self.a=self.s.autenticar('atendente','Demo@2026'); self.hoje=date.today().isoformat()
        self.s.produto(self.g,'P1','Água','un',2); self.s.entrada(self.g,'P1',10)
    def saldo(self): return next(p.saldo for p in self.s.produtos(self.g) if p.id=='P1')
    def test_ct01_referencia(self):
        self.assertTrue(self.s.referencias(self.a,'101'))
        with self.assertRaises(ValueError): self.s.consumo(self.a,'INVALIDA',[('P1',1)],'k')
    def test_ct02_quantidade(self):
        for q in [0,-1,'1.2',True]:
            with self.assertRaises(ValueError): self.s.consumo(self.a,'Q101',[('P1',q)],'k')
        self.assertEqual(self.saldo(),10)
    def test_ct02_inativo(self):
        self.s.produto(self.g,'P1','Água','un',2,True,False)
        with self.assertRaises(ValueError): self.s.consumo(self.a,'Q101',[('P1',1)],'k')
    def test_ct03_idempotencia(self):
        p=self.s.consumo(self.a,'Q101',[('P1',3)],'k'); self.assertEqual(p,self.s.consumo(self.a,'Q101',[('P1',3)],'k')); self.assertEqual(self.saldo(),7)
        with self.assertRaises(ValueError): self.s.consumo(self.a,'Q101',[('P1',2)],'k')
    def test_ct03_rollback(self):
        with self.assertRaises(ValueError): self.s.consumo(self.a,'Q101',[('P1',3),('inexistente',1)],'k')
        self.assertEqual(self.saldo(),10); self.assertEqual(self.s.relatorio(self.g,self.hoje,self.hoje)[2],0)
    def test_ct03_falha_gravacao(self):
        with patch.object(self.s,'_mov',side_effect=sqlite3.OperationalError('falha simulada')):
            with self.assertRaises(sqlite3.OperationalError): self.s.consumo(self.a,'Q101',[('P1',2)],'k')
        self.assertEqual(self.saldo(),10); self.assertEqual(self.s.relatorio(self.g,self.hoje,self.hoje)[2],0)
    def test_ct04_produto(self):
        with self.assertRaises(ValueError): self.s.produto(self.g,'P1','duplicado','un')
        self.s.produto(self.g,'P1','Água mineral','un',3,True); self.assertEqual(self.s.produtos(self.g)[0].nome,'Água mineral')
    def test_ct04_entrada(self):
        self.s.entrada(self.g,'P1',2); self.assertEqual(self.saldo(),12)
        self.assertEqual(len(self.s.movimentos(self.g,self.hoje,self.hoje,'P1')),2)
    def test_ct04_persistencia(self):
        s=Sistema(Repositorio(self.repo.caminho)); self.assertEqual(s.produtos(self.g)[0].saldo,10)
    def test_ct05_periodo(self):
        self.s.consumo(self.a,'Q101',[('P1',2)],'k'); t,h,n=self.s.relatorio(self.g,self.hoje,self.hoje,'Q101'); self.assertEqual(n,1); self.assertEqual(len(h),1); self.assertEqual(self.s.relatorio(self.g,'2000-01-01','2000-01-02'),([],[],0))
        with self.assertRaises(ValueError): self.s.relatorio(self.g,self.hoje,'2000-01-01')
    def test_ct06_permissoes(self):
        for f,args in [(self.s.produto,('P2','X','un')),(self.s.entrada,('P1',1)),(self.s.estornar,(1,'teste')),(self.s.relatorio,(self.hoje,self.hoje))]:
            with self.assertRaises(PermissionError): f(self.a,*args)
        with self.assertRaises(PermissionError): self.s.autenticar('gestor','errada')
        self.assertNotIn('usuario_id',self.s.movimentos(self.a,self.hoje,self.hoje)[0]); self.assertEqual(self.saldo(),10)
    def test_ct07_alerta(self):
        self.assertFalse(self.s.produtos(self.g)[0].alerta); self.s.consumo(self.a,'Q101',[('P1',8)],'k'); self.assertTrue(self.s.produtos(self.g)[0].alerta)
        self.assertFalse(Produto('X','X','un',0,None).alerta)
    def test_ct08_agregacao(self):
        self.s.consumo(self.a,'Q101',[('P1',2),('P1',3)],'k'); totais,_,_=self.s.relatorio(self.g,self.hoje,self.hoje); self.assertEqual({r['tipo']:r['total'] for r in totais},{'entrada':10,'saida':5})
    def test_ct09_concorrencia(self):
        def tarefa(k):
            try: self.s.consumo(self.a,'Q101',[('P1',7)],k); return True
            except ValueError:return False
        with ThreadPoolExecutor(2) as pool: self.assertEqual(sum(pool.map(tarefa,['a','b'])),1)
        self.assertEqual(self.saldo(),3)
    def test_ct09_reenvio_concorrente(self):
        with ThreadPoolExecutor(2) as pool: ps=list(pool.map(lambda _:self.s.consumo(self.a,'Q101',[('P1',4)],'igual'),range(2)))
        self.assertEqual(ps[0],ps[1]); self.assertEqual(self.saldo(),6)
    def test_ct10_estorno(self):
        self.s.consumo(self.a,'Q101',[('P1',2)],'k'); id=self.s.movimentos(self.g,self.hoje,self.hoje)[0]['id']; self.s.estornar(self.g,id,'Lançamento incorreto'); self.assertEqual(self.saldo(),10)
        r=self.s.movimentos(self.g,self.hoje,self.hoje)[0]; self.assertEqual(r['original_id'],id); self.assertEqual(r['usuario_id'],self.g.id); self.assertTrue(r['justificativa'])
        with self.assertRaises(ValueError): self.s.estornar(self.g,id,'novamente')
    def test_modelos(self):
        p=Produto('a','Água','un'); self.assertEqual(str(p),'Água (un)'); self.assertEqual(p,Produto('a','Outro','un')); self.assertEqual(len(Consumo(None,'','p','Q101',1,(ItemConsumo(None,None,'a',1),))),1)
        with self.assertRaises(ValueError): p.saldo=-1
        self.assertFalse(Atendente(1,'a').permite('gestao')); self.assertTrue(Gestor(2,'g').permite('gestao'))
if __name__=='__main__': unittest.main()
