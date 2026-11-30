"""Gera base nova, exclusivamente sintética, para demonstração."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from persistence import Repositorio
from extensions import SistemaV2
p=Path(sys.argv[1] if len(sys.argv)>1 else 'data/demo.db')
if p.exists(): raise SystemExit('Escolha um arquivo novo; nenhum banco será sobrescrito.')
r=Repositorio(p);r.iniciar();r.carga_demo();s=SistemaV2(r);g=s.usuario(1);a=s.usuario(2)
for id,n,q,m in [('P001','Água mineral',100,10),('P002','Refrigerante',30,8),('P003','Sabonete',12,12),('P004','Suco',20,5)]:
    s.produto(g,id,n,'un',m);s.entrada(g,id,q)
s.consumo(a,'Q101',[('P001',5),('P002',2)],'demo-01')
print(f'Base sintética criada: {p}. Execute python app.py --db {p}')
