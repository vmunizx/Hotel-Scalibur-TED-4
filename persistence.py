import sqlite3
from contextlib import contextmanager
from pathlib import Path
from hashlib import scrypt
from secrets import token_hex, compare_digest
SCHEMA='''
CREATE TABLE IF NOT EXISTS usuarios(id INTEGER PRIMARY KEY,login TEXT UNIQUE NOT NULL,senha TEXT NOT NULL,perfil TEXT CHECK(perfil IN ('gestor','atendente')),estado INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS produtos(id TEXT PRIMARY KEY,nome TEXT NOT NULL,unidade TEXT NOT NULL,saldo INTEGER NOT NULL DEFAULT 0 CHECK(saldo>=0),minimo INTEGER CHECK(minimo>=0),ativo INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS referencias(id TEXT PRIMARY KEY,tipo TEXT NOT NULL,identificador TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS consumos(id INTEGER PRIMARY KEY,data_hora TEXT NOT NULL,protocolo TEXT UNIQUE NOT NULL,referencia_id TEXT REFERENCES referencias(id),usuario_id INTEGER REFERENCES usuarios(id),chave TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS itens(id INTEGER PRIMARY KEY,consumo_id INTEGER REFERENCES consumos(id),produto_id TEXT REFERENCES produtos(id),quantidade INTEGER CHECK(quantidade>0),UNIQUE(consumo_id,produto_id));
CREATE TABLE IF NOT EXISTS movimentos(id INTEGER PRIMARY KEY,produto_id TEXT REFERENCES produtos(id),tipo TEXT CHECK(tipo IN ('entrada','saida','estorno')),quantidade INTEGER CHECK(quantidade>0),usuario_id INTEGER REFERENCES usuarios(id),data_hora TEXT NOT NULL,consumo_id INTEGER REFERENCES consumos(id),original_id INTEGER UNIQUE REFERENCES movimentos(id),justificativa TEXT NOT NULL DEFAULT '',item_id INTEGER UNIQUE REFERENCES itens(id));
CREATE TABLE IF NOT EXISTS auditoria(id INTEGER PRIMARY KEY,usuario_id INTEGER REFERENCES usuarios(id),data_hora TEXT NOT NULL,acao TEXT NOT NULL,referencia TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_produtos_nome_id ON produtos(nome COLLATE NOCASE,id);
CREATE INDEX IF NOT EXISTS idx_movimentos_produto_id ON movimentos(produto_id,id);
'''
def hash_senha(senha,sal=None):
    sal=sal or token_hex(16)
    return sal+':'+scrypt(senha.encode(),salt=bytes.fromhex(sal),n=16384,r=8,p=1).hex()
def verificar(senha,armazenado): return compare_digest(hash_senha(senha,armazenado.split(':')[0]),armazenado)
class Repositorio:
    def __init__(self,caminho): self.caminho=Path(caminho); self.caminho.parent.mkdir(parents=True,exist_ok=True)
    @contextmanager
    def conexao(self,escrita=False):
        c=sqlite3.connect(self.caminho,timeout=10); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON')
        try:
            if escrita: c.execute('BEGIN IMMEDIATE')
            yield c
            c.commit()
        except BaseException:
            c.rollback(); raise
        finally: c.close()
    def iniciar(self):
        with self.conexao() as c: c.executescript(SCHEMA)
    def carga_demo(self):
        with self.conexao(True) as c:
            if c.execute('SELECT 1 FROM usuarios LIMIT 1').fetchone(): return
            for login,perfil in [('gestor','gestor'),('atendente','atendente')]:
                if not c.execute('SELECT 1 FROM usuarios WHERE login=?',(login,)).fetchone(): c.execute('INSERT INTO usuarios(login,senha,perfil) VALUES(?,?,?)',(login,hash_senha('Demo@2026'),perfil))
            for id,tipo,codigo in [('Q101','quarto','101'),('Q102','quarto','102'),('H001','hospede','H-001')]: c.execute('INSERT OR IGNORE INTO referencias VALUES(?,?,?)',(id,tipo,codigo))
