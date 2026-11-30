"""Componentes HTML do estoque 2.1; não executam mutações."""
from urllib.parse import urlencode
from datetime import date
from inventory import UNIDADES, FILTROS, LIMITES
from html import escape

def e(v): return escape(str(v),quote=True)
def choices(name,label,options,current=None):
    return f'<label>{e(label)}<select name="{e(name)}" required>'+''.join(f'<option value="{e(v)}"'+(' selected' if str(v)==str(current) else '')+f'>{e(t)}</option>' for v,t in options)+'</select></label>'
def unidades(current='un'):
    opts=list(UNIDADES.items())
    if current not in UNIDADES: opts.insert(0,('',f'Corrigir unidade anterior ({current})')) ; current=''
    return choices('unidade','Unidade de medida',opts,current)
def link(path,params,label,cls='page-link'):
    return f'<a class="{e(cls)}" href="{e(path+("?"+urlencode(params) if params else ""))}">{e(label)}</a>'
def hidden(name,value): return f'<input type="hidden" name="{e(name)}" value="{e(value)}">'
def situacao(p):
    return 'Inativo' if not p.ativo else 'Estoque baixo' if p.alerta else 'Mínimo não definido' if p.minimo is None else 'Normal'
def product_view(s,u,csrf,q,path,inp,card,form,table):
    admin=path=='/estoque'
    if admin: s.exigir(u,'gestao')
    limit=int(q.get('limite','10')); pg=int(q.get('pagina','1')); busca=q.get('busca',''); situ=q.get('situacao','todos')
    ps,total,pg,pags=s.pagina_produtos(u,busca,situ,pg,limit)
    base={'busca':busca,'situacao':situ,'limite':limit,'pagina':pg}
    filtros=[(k,v) for k,v in FILTROS.items() if k!='inativo' or u.permite('gestao')]
    body=card('Pesquisar produtos',f'<form method="get" action="{path}" class="filters">'+inp('busca','Nome ou código',v=busca,required=False)+choices('situacao','Situação',filtros,situ)+choices('limite','Itens por página',[(n,n) for n in LIMITES],limit)+'<button>Pesquisar</button>'+link(path,{},'Limpar filtros')+'</form>')
    if admin:
        ativos,baixos,inativos=s.resumo_estoque(u)
        body='<div class="metrics">'+''.join(f'<article><span>{l}</span><strong>{n}</strong></article>' for l,n in [('Produtos ativos',ativos),('Estoque baixo',baixos),('Inativos',inativos)])+'</div>'+body
        body+=f'<details class="new-product"><summary>Novo produto</summary>'+form('/produto',csrf,inp('id','Código')+inp('nome','Nome')+unidades()+inp('minimo','Mínimo','number',required=False))+'</details>'
        if q.get('gerenciar'):
            p=s.obter_produto(u,q['gerenciar']); ident=hidden('id',p.id); cancelar=link(path,base,'Fechar gerenciamento'); hist=link('/movimentos',{'produto':p.id},'Ver histórico')
            body+=card(f'Gerenciar {p.id} — {p.nome}',f'<p class="muted">Saldo: {p.saldo} {e(p.unidade)} · {e(situacao(p))}</p>'+cancelar+' '+hist+ '<h3>Editar, ativar ou desativar</h3>'+form('/editar',csrf,ident+inp('nome','Nome',v=p.nome)+unidades(p.unidade)+inp('minimo','Mínimo','number',p.minimo if p.minimo is not None else '',False)+choices('ativo','Status',[(1,'Ativo'),(0,'Inativo')],int(p.ativo)))+( '<h3>Entrada de estoque</h3>'+form('/entrada',csrf,ident+inp('quantidade','Quantidade','number'),'Registrar entrada')+'<h3>Retirada administrativa</h3>'+form('/retirada',csrf,ident+inp('quantidade','Quantidade','number')+inp('justificativa','Motivo'),'Registrar retirada') if p.ativo else '<p class="muted">Reative o produto para movimentar o saldo.</p>'))
    headers=['Código','Produto','Unidade','Saldo','Mínimo','Situação','Ações' if admin else 'Histórico']
    rows=[]
    for p in ps:
        cells=[p.id,p.nome,p.unidade,p.saldo,p.minimo if p.minimo is not None else 'Não definido']
        action=link(path,{**base,'gerenciar':p.id},'Gerenciar') if admin else link('/movimentos',{'produto':p.id},'Ver movimentos')
        rows.append('<tr>'+''.join(f'<td>{e(v)}</td>' for v in cells)+f'<td><span class="{"stock-warning" if p.alerta else "stock-state"}">{e(situacao(p))}</span></td><td>{action}</td></tr>')
    grid='<div class="scroll"><table><thead><tr>'+''.join(f'<th scope="col">{e(h)}</th>' for h in headers)+'</tr></thead><tbody>'+(''.join(rows) or '<tr><td colspan="7">Nenhum produto encontrado.</td></tr>')+'</tbody></table></div>'
    start=(pg-1)*limit+1 if total else 0; end=min(total,pg*limit)
    links=(link(path,{**base,'pagina':pg-1},'Anterior') if pg>1 else '')+f'<span>Página {pg} de {pags} · {start}–{end} de {total} produtos</span>'+(link(path,{**base,'pagina':pg+1},'Próxima') if pg<pags else '')
    body+=card('Posição de estoque',grid+'<div class="pagination">'+links+'</div>')
    if admin:
        body+=card('Movimentações e correções',link('/movimentos',{},'Consultar todos os movimentos')+'<details><summary>Estornar movimento</summary>'+form('/estorno',csrf,inp('id','ID do movimento','number')+inp('justificativa','Justificativa'),'Estornar')+'</details>')
    return body
