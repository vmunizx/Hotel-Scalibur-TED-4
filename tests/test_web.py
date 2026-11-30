import unittest,tempfile,threading,re,http.client,urllib.parse
from pathlib import Path
from app import Aplicacao
from persistence import Repositorio
class TestWeb(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); repo=Repositorio(Path(self.tmp.name)/'web.db'); repo.iniciar(); repo.carga_demo(); self.server=Aplicacao(('127.0.0.1',0),repo); self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start(); self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)
    def request(self,method,path,fields=None,cookie=''):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=5); c.request(method,path,urllib.parse.urlencode(fields) if fields else None,{'Cookie':cookie,'Content-Type':'application/x-www-form-urlencoded'}); r=c.getresponse(); result=(r.status,r.read().decode(),r.getheader('Set-Cookie')); c.close(); return result
    def login(self,user):
        _,body,cookie=self.request('GET','/'); csrf=re.search('name="csrf" value="([^"]+)"',body)[1]; status,_,sid=self.request('POST','/login',{'csrf':csrf,'login':user,'senha':'Demo@2026'},cookie.split(';')[0]); self.assertEqual(status,303); return sid.split(';')[0]
    def test_fluxo_web(self):
        sid=self.login('gestor'); status,body,_=self.request('GET','/estoque',cookie=sid); self.assertEqual(status,200); csrf=re.search('name="csrf" value="([^"]+)"',body)[1]; self.assertEqual(self.request('POST','/produto',{'csrf':csrf,'id':'P1','nome':'Água','unidade':'un','minimo':'1'},sid)[0],303); self.assertEqual(self.request('POST','/entrada',{'csrf':csrf,'id':'P1','quantidade':'5'},sid)[0],303); status,body,_=self.request('GET','/consumo',cookie=sid); self.assertEqual(status,200); chave=re.search('name="chave" value="([^"]+)"',body)[1]; self.assertEqual(self.request('POST','/consumo',{'csrf':csrf,'ref':'Q101','produto':'P1','quantidade':'2','chave':chave,'confirmado':'1'},sid)[0],303); self.assertIn('Água',self.request('GET','/estoque',cookie=sid)[1]); self.assertEqual(self.request('GET','/relatorio',cookie=sid)[0],200)
    def test_acesso_e_csrf(self):
        sid=self.login('atendente'); self.assertEqual(self.request('GET','/relatorio',cookie=sid)[0],403); self.assertEqual(self.request('POST','/produto',{'csrf':'incorreto'},sid)[0],403)
