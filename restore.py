"""Recupera uma cópia em NOVO arquivo, com aplicação parada."""
import argparse, sqlite3
from contextlib import closing
from pathlib import Path

def restaurar(origem,destino):
    origem,destino=Path(origem),Path(destino)
    if not origem.is_file() or destino.exists(): raise ValueError('Origem inexistente ou destino já existe.')
    with closing(sqlite3.connect(origem.resolve().as_uri()+'?mode=ro',uri=True)) as src:
        if src.execute('PRAGMA integrity_check').fetchone()[0]!='ok': raise ValueError('Backup inválido.')
        tables={r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {'usuarios','produtos','referencias','consumos','itens','movimentos','auditoria'}<=tables: raise ValueError('Backup incompatível.')
        destino.parent.mkdir(parents=True,exist_ok=True)
        with closing(sqlite3.connect(destino)) as dst: src.backup(dst)
    return destino
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('origem');p.add_argument('destino');a=p.parse_args(); print(restaurar(a.origem,a.destino))
