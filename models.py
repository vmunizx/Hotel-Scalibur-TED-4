from dataclasses import dataclass, field
from abc import ABC, abstractmethod

class Usuario(ABC):
    def __init__(self, id, login, estado=True):
        self.id, self.login, self.estado = id, login, estado
    @property
    @abstractmethod
    def perfil(self): ...
    @abstractmethod
    def permite(self, acao): ...
    def __str__(self): return f'{self.login} ({self.perfil})'
class Atendente(Usuario):
    perfil = 'atendente'
    def permite(self, acao): return self.estado and acao in {'consulta','consumo'}
class Gestor(Usuario):
    perfil = 'gestor'
    def permite(self, acao): return self.estado and acao in {'consulta','consumo','gestao','relatorio'}

def quantidade(v):
    if isinstance(v,bool) or not str(v).isdigit() or int(v)<=0 or int(v)>1000000000:
        raise ValueError('Quantidade deve ser um inteiro positivo (até 1 bilhão).')
    return int(v)
class Produto:
    def __init__(self,id,nome,unidade,saldo=0,minimo=None,ativo=True):
        self.id,self.nome,self.unidade,self.ativo=id,nome.strip(),unidade.strip(),ativo
        if not self.id or not self.nome or not self.unidade: raise ValueError('Preencha código, nome e unidade.')
        self.saldo=saldo; self.minimo=minimo
    @property
    def saldo(self): return self._saldo
    @saldo.setter
    def saldo(self,v):
        if type(v)!=int or v<0: raise ValueError('Saldo inválido.')
        self._saldo=v
    @property
    def minimo(self): return self._minimo
    @minimo.setter
    def minimo(self,v):
        if v is not None and (type(v)!=int or v<0): raise ValueError('Mínimo inválido.')
        self._minimo=v
    @property
    def alerta(self): return self.ativo and self.minimo is not None and self.saldo<=self.minimo
    def __str__(self): return f'{self.nome} ({self.unidade})'
    def __eq__(self,other): return isinstance(other,Produto) and self.id==other.id
@dataclass(frozen=True)
class ReferenciaHospedagem:
    id: str
    tipo: str
    identificador_operacional: str
@dataclass(frozen=True)
class ItemConsumo:
    id: int | None
    consumo_id: int | None
    produto_id: str
    quantidade: int
    def __post_init__(self): quantidade(self.quantidade)
@dataclass(frozen=True)
class Consumo:
    id: int | None
    data_hora: str
    protocolo: str
    referencia_id: str
    usuario_id: int
    itens: tuple[ItemConsumo,...]=field(default_factory=tuple)
    def __len__(self): return len(self.itens)
    def __str__(self): return self.protocolo
@dataclass(frozen=True)
class Movimentacao:
    id: int | None
    produto_id: str
    tipo: str
    quantidade: int
    usuario_id: int
    data_hora: str
    consumo_id: int | None=None
    original_id: int | None=None
    justificativa: str=''
