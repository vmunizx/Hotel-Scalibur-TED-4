"""Servidor web acadêmico local, sem dependências externas."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs,urlsplit
from html import escape
from http.cookies import SimpleCookie
from secrets import token_urlsafe,compare_digest
from time import time
from datetime import date
from pathlib import Path
import sqlite3, argparse, threading, re, json
from inventory import SistemaV21
from views21 import product_view
from persistence import Repositorio
from urllib.parse import urlencode

ROOT=Path(__file__).resolve().parent
CSS=(ROOT/'static/style.css')
def e(v): return escape(str(v),quote=True)
def inp(n,label,typ='text',v='',required=True):
    extra=' min="1" max="1000000000" step="1"' if n=='quantidade' else ' min="0" step="1"' if n=='minimo' else ''
    if n=='senha' and '10 caracteres' in label: extra=' minlength="10" maxlength="128"'
    return f'<label>{e(label)}<input name="{n}" type="{typ}" value="{e(v)}"{" required" if required else ""}{extra}></label>' 
def select(n,label,options): return f'<label>{e(label)}<select name="{n}" required>'+''.join(f'<option value="{e(v)}">{e(t)}</option>' for v,t in options)+'</select></label>'
def table(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join(f'<th>{e(h)}</th>' for h in headers)+'</tr></thead><tbody>'+(''.join('<tr>'+''.join(f'<td>{e(v)}</td>' for v in r)+'</tr>' for r in rows) or f'<tr><td colspan="{len(headers)}">Nenhum registro encontrado.</td></tr>')+'</tbody></table></div>'
def card(title,body): return f'<section><h2>{e(title)}</h2>{body}</section>'
def form(action,csrf,body,label='Salvar'): return f'<form method="post" action="{action}"><input type="hidden" name="csrf" value="{e(csrf)}">{body}<button>{e(label)}</button></form>'
def pagination(path,q,pg,more):
    def link(n,label): return f'<a class="page-link" href="{e(path+"?"+urlencode({**q,"pagina":n}))}">{label}</a>'
    return '<div class="pagination">'+(link(pg-1,'Anterior') if pg>1 else '')+f'<span>Página {pg}</span>'+(link(pg+1,'Próxima') if more else '')+'</div>'
def chart(rows):
    maximo=max([1]+[max(a,b) for _,a,b in rows]); bars=[]
    for d,a,b in rows:
        bars.append(f'<div class="chart-row"><span>{e(d)}</span><div><meter min="0" max="{maximo}" value="{a}"></meter><small>{a} entradas</small><meter class="out" min="0" max="{maximo}" value="{b}"></meter><small>{b} saídas</small></div></div>')
    return '<p class="muted">Número de movimentações por dia (não soma unidades diferentes).</p>'+''.join(bars)
def page(title,body,u=None,csrf='',message=''):
    nav=''
    if u:
        nav='<nav><p class="nav-title">OPERAÇÕES</p><a href="/">◈ Painel</a><a href="/produtos">▤ Consultar produtos</a><a href="/movimentos">▤ Movimentações</a><a href="/consumo">▧ Consumos</a>'+('<p class="nav-title">ADMINISTRAÇÃO</p><a href="/estoque">▤ Estoque</a><a href="/relatorio">▥ Relatórios</a><a href="/usuarios">◎ Usuários</a><a href="/auditoria">▣ Auditoria</a><a href="/backup">▣ Backup</a>' if u.permite('gestao') else '')+form('/sair',csrf,'','Sair')+'</nav>' 
    classe='logged' if u else 'login'
    return f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | Scalibur</title><link rel="stylesheet" href="/style.css"><body class="{classe}"><header><div class="brand">SCALIBUR <small>HOTEL MANAGEMENT · V2.1</small></div><span>{e(u) if u else "Acesso interno"}</span></header>{nav}<div class="content"><main><p class="eyebrow">PROJETO ACADÊMICO • DADOS SINTÉTICOS</p><h1>{e(title)}</h1>{f"<p class=notice>{e(message)}</p>" if message else ""}{body}</main><footer>UNIBALSAS · ADS · Projeto acadêmico individual</footer></div><script src="/validation.js" defer></script><script src="/ui.js" defer></script></body></html>'
class Aplicacao(ThreadingHTTPServer):
    def __init__(self,endereco,repo):
        super().__init__(endereco,Handler); self.sistema=SistemaV21(repo); self.sessoes={}; self.lock=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def send(self,html,status=200,cookie=None,content_type="text/html; charset=utf-8"):
        data=html.encode(); self.send_response(status); self.send_header('Content-Type',content_type); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'")
        if cookie: self.send_header('Set-Cookie',cookie)
        self.end_headers(); self.wfile.write(data)
    def wants_json(self):
        return 'application/json' in self.headers.get('Accept','')
    def resposta(self,ok,msg,status=200,dest=None,cookie=None):
        self.send(json.dumps({'ok':ok,'mensagem':msg,'destino':dest},ensure_ascii=False),status,cookie,'application/json; charset=utf-8')
    def redirect(self,url,cookie=None):
        self.send_response(303); self.send_header('Location',url)
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers()
    def sessao(self):
        cookie=SimpleCookie(); cookie.load(self.headers.get('Cookie','')); key=cookie['sid'].value if 'sid' in cookie else ''
        with self.server.lock:
            sess=self.server.sessoes.get(key)
            if sess and sess[1]<=time(): self.server.sessoes.pop(key,None); sess=None
        u=self.server.sistema.usuario(sess[0]) if sess else None
        return key,u if u and u.estado else None,sess[2] if sess else ''
    def do_GET(self):
        path=urlsplit(self.path).path
        if path in ('/style.css','/ui.js','/validation.js'):
            file=ROOT/'static'/path[1:]; data=file.read_bytes(); self.send_response(200); self.send_header('Content-Type','text/css' if path.endswith('css') else 'application/javascript'); self.end_headers(); self.wfile.write(data); return
        if path=='/favicon.ico':
            self.send_response(204); self.send_header('Content-Length','0'); self.end_headers(); return
        _,u,csrf=self.sessao(); q={k:v[0] for k,v in parse_qs(urlsplit(self.path).query).items()}; s=self.server.sistema
        if not u:
            # login CSRF cookie double-submit token
            if path not in ('/','/login'):
                self.send(page('Página inexistente','<p><a href="/">Voltar ao início</a></p>'),404); return
            ck=SimpleCookie(); ck.load(self.headers.get('Cookie','')); old=ck['login_csrf'].value if 'login_csrf' in ck else ''
            tok=old if re.fullmatch(r'[A-Za-z0-9_-]{43}',old) else token_urlsafe(32)
            self.send(page('Entrar',card('Acesso ao sistema',form('/login',tok,inp('login','Usuário')+inp('senha','Senha','password'),'Entrar')+'<p class="muted">Use as credenciais de demonstração descritas no README.</p>')) ,cookie=f'login_csrf={tok}; HttpOnly; SameSite=Strict; Path=/'); return
        try:
            pg=max(1,min(100000,int(q.get('pagina','1'))))
            if path=='/':
                ativos,baixos,_=s.resumo_estoque(u); n,refs,rows=s.painel(u)
                ps,_,_,_=s.pagina_produtos(u,situacao='baixo',limite=5)
                h=date.today().isoformat(); a=date.today().replace(day=1).isoformat(); ult=s.movimentos(u,a,h,'',1,6)[:5]
                body='<div class="metrics">'+''.join(f'<article><span>{label}</span><strong>{v}</strong></article>' for label,v in [('Produtos ativos',ativos),('Consumos hoje',n),('Alertas de mínimo',baixos),('Referências cadastradas',refs)])+'</div>'+card('Movimentações nos últimos 7 dias',chart(rows))+card('Alertas operacionais — até 5 produtos',table(['Produto','Saldo','Mínimo'],[(p.nome,p.saldo,p.minimo) for p in ps])+'<a class="page-link" href="/produtos?situacao=baixo">Ver todos os alertas</a>')+card('Movimentações recentes do mês — até 5',table(['Produto','Tipo','Quantidade','Data'],[(r['produto_id'],r['tipo'],r['quantidade'],r['data_hora']) for r in ult])+'<a class="page-link" href="/movimentos">Ver movimentos</a>'); title='Painel operacional'
            elif path in ('/estoque','/produtos'):
                title='Gerenciamento de estoque' if path=='/estoque' else 'Consulta de produtos'
                body=product_view(s,u,csrf,q,path,inp,card,form,table)
            elif path=='/movimentos':
                title='Movimentos de estoque'; a=q.get('inicio',date.today().replace(day=1).isoformat()); b=q.get('fim',date.today().isoformat()); filtro=q.get('produto',''); rows=s.movimentos(u,a,b,filtro,pg,51)
                body=card('Movimentos de estoque',f'<form method="get">{inp("inicio","Início","date",a)}{inp("fim","Fim","date",b)}{inp("produto","Código do produto",v=filtro,required=False)}<button>Filtrar</button></form>'+table(list(rows[0]) if rows else ['Movimentos'],[list(r.values()) for r in rows[:50]])+pagination(path,q,pg,len(rows)>50))
            elif path=='/consumo':
                title='Registro de consumo'; refs=s.referencias(u,q.get('busca','')); ps=[p for p in s.produtos(u) if p.ativo]; opts=''.join(f'<option value="{e(p.id)}" data-saldo="{p.saldo}" data-unidade="{e(p.unidade)}" data-minimo="{p.minimo if p.minimo is not None else ""}">{e(p.nome)} — saldo {p.saldo} {e(p.unidade)}</option>' for p in ps)
                body=card('Identificar referência',f'<form method="get">{inp("busca","Pesquisar quarto ou código",v=q.get("busca",""),required=False)}<button>Pesquisar</button></form>')
                body+=card('Itens do consumo',form('/consumo',csrf,select('ref','Quarto / hóspede',[(r.id,f'{r.tipo} {r.identificador_operacional}') for r in refs])+f'<input type="hidden" name="chave" value="{token_urlsafe(24)}"><div id="itens"><div class="item"><select name="produto" required>{opts}</select><input name="quantidade" type="number" min="1" max="1000000000" step="1" value="1" required aria-label="Quantidade"></div></div><button type="button" id="adicionar">Adicionar item</button><p id="resumo"></p><label><input type="checkbox" name="confirmado" value="1" required> Conferi os itens e autorizo a baixa.</label>','Confirmar consumo'))
                if u.permite('gestao'): body+=card('Cadastrar referência operacional',form('/referencia',csrf,inp('id','Código único')+select('tipo','Tipo',[('quarto','Quarto'),('hospede','Hóspede')])+inp('codigo','Identificador minimizado')))
            elif path=='/relatorio':
                title='Relatórios e indicadores'; a=q.get('inicio',date.today().replace(day=1).isoformat()); b=q.get('fim',date.today().isoformat()); ref=q.get('ref',''); totais,hist,n=s.relatorio(u,a,b,ref,pg,51)
                body=card('Filtrar período',f'<form method="get">{inp("inicio","Início","date",a)}{inp("fim","Fim","date",b)}{inp("ref","Referência (apenas histórico)",v=ref,required=False)}<button>Filtrar</button></form>')+card('Indicadores por produto',f'<p>Consumos confirmados no período: {n} (inclui lançamentos posteriormente estornados).</p>'+table(['Produto','Tipo','Quantidade total'],[list(r.values()) for r in totais]))+card('Histórico de consumo',table(['Protocolo','Referência','Data','Produto','Quantidade','Estornado'],[list(r.values()) for r in hist[:50]])+pagination(path,q,pg,len(hist)>50))+card('Exportar movimentações',f'<a class="page-link" href="{e("/exportar?"+urlencode({"inicio":a,"fim":b}))}">Baixar CSV do período</a>')
            elif path=='/usuarios':
                title='Gestão de usuários'; usuarios=s.usuarios(u)
                body=card('Nova conta',form('/usuario',csrf,inp('login','Login')+inp('senha','Senha (mín. 10 caracteres)','password')+select('perfil','Perfil',[('atendente','Atendente'),('gestor','Gestor')])))
                for r in usuarios:
                    body+=card(r['login'],form('/usuario-editar',csrf,f'<input type="hidden" name="id" value="{r["id"]}">'+select('perfil','Perfil',[(r['perfil'],r['perfil']),('gestor' if r['perfil']=='atendente' else 'atendente','gestor' if r['perfil']=='atendente' else 'atendente')])+select('estado','Estado',[(r['estado'],'Ativo' if r['estado'] else 'Inativo'),(1-r['estado'],'Inativo' if r['estado'] else 'Ativo')])+inp('senha','Nova senha (opcional)','password',required=False)))
            elif path=='/auditoria':
                title='Trilha de auditoria'; a=q.get('inicio',date.today().replace(day=1).isoformat()); b=q.get('fim',date.today().isoformat()); rows=s.auditoria(u,a,b,pg)
                body=card('Filtrar operações',f'<form method="get">{inp("inicio","Início","date",a)}{inp("fim","Fim","date",b)}<button>Filtrar</button></form>')+card('Eventos registrados',table(['Data','Usuário','Ação','Referência'],[list(r.values()) for r in rows[:50]])+pagination(path,q,pg,len(rows)>50))
            elif path=='/backup':
                title='Backup e recuperação'; backups=s.backups(u)
                body=card('Cópia consistente do SQLite',form('/backup',csrf,'<p>A cópia permanece na pasta local data/backups, protegida pelas permissões do computador.</p>','Criar backup'))+card('Cópias disponíveis',table(['Arquivo'],[(p.name,) for p in backups]))+card('Recuperação segura','<p>Encerre o servidor e use restore.py para recuperar em um novo banco, sem sobrescrever o original. Consulte o README.</p>')
            elif path=='/exportar':
                data=s.exportar(u,q.get('inicio',''),q.get('fim','')).encode('utf-8'); self.send_response(200); self.send_header('Content-Type','text/csv; charset=utf-8'); self.send_header('Content-Disposition','attachment; filename="movimentos.csv"'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data); return
            else: self.send(page('Página inexistente','',u,csrf),404); return
            self.send(page(title,body,u,csrf,q.get('msg','')))
        except (ValueError,PermissionError,sqlite3.Error) as ex: self.send(page('Não foi possível continuar','<p><a href="/">Voltar ao painel</a></p>',u,csrf,str(ex)),403 if isinstance(ex,PermissionError) else 400)
    def do_POST(self):
        path=urlsplit(self.path).path; key,u,csrf=self.sessao(); s=self.server.sistema
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=65536: raise ValueError('Solicitação inválida.')
            data=parse_qs(self.rfile.read(size).decode(),keep_blank_values=True); g=lambda k,default='':data.get(k,[default])[0]
            if path=='/login':
                ck=SimpleCookie(); ck.load(self.headers.get('Cookie','')); expected=ck['login_csrf'].value if 'login_csrf' in ck else ''
                if not expected or not compare_digest(expected,g('csrf')): raise PermissionError('Solicitação inválida.')
                user=s.autenticar(g('login'),g('senha')); sid=token_urlsafe(32)
                with self.server.lock: self.server.sessoes.pop(key,None); self.server.sessoes[sid]=(user.id,time()+3600,token_urlsafe(32))
                ck=f'sid={sid}; HttpOnly; SameSite=Strict; Path=/; Max-Age=3600'
                if self.wants_json(): self.resposta(True,'Acesso autorizado.',dest='/',cookie=ck)
                else: self.redirect('/',ck)
                return
            if not u or not csrf or not compare_digest(csrf,g('csrf')): raise PermissionError('Acesso negado ou sessão encerrada.')
            if path=='/sair':
                with self.server.lock:self.server.sessoes.pop(key,None)
                ck='sid=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0'
                if self.wants_json(): self.resposta(True,'Sessão encerrada.',dest='/',cookie=ck)
                else: self.redirect('/',ck)
                return
            dest='/estoque'; msg='Operação concluída.'
            if path in ('/produto','/editar'): s.produto(u,g('id'),g('nome'),g('unidade'),int(g('minimo')) if g('minimo') else None,path=='/editar',g('ativo','1')=='1')
            elif path=='/usuario': s.criar_usuario(u,g('login'),g('senha'),g('perfil')); dest='/usuarios'
            elif path=='/usuario-editar':
                id=int(g('id')); s.alterar_usuario(u,id,g('perfil'),int(g('estado')),g('senha')); dest='/usuarios'
                with self.server.lock:
                    for sid,sess in list(self.server.sessoes.items()):
                        if sess[0]==id: self.server.sessoes.pop(sid,None)
            elif path=='/backup': s.backup(u); dest='/backup'
            elif path=='/entrada': s.entrada(u,g('id'),g('quantidade'))
            elif path=='/retirada': s.retirada(u,g('id'),g('quantidade'),g('justificativa')); msg='Retirada registrada.'
            elif path=='/estorno': s.estornar(u,int(g('id')),g('justificativa'))
            elif path=='/referencia': s.referencia(u,g('id'),g('tipo'),g('codigo')); dest='/consumo'
            elif path=='/consumo':
                if g('confirmado')!='1' or len(data.get('produto',[]))!=len(data.get('quantidade',[])): raise ValueError('Confira os itens antes de confirmar.')
                msg='Consumo confirmado. Protocolo: '+s.consumo(u,g('ref'),zip(data.get('produto',[]),data.get('quantidade',[])),g('chave')); dest='/consumo'
            else: raise ValueError('Operação desconhecida.')
            if self.wants_json(): self.resposta(True,msg,dest=dest)
            else: self.redirect(dest+'?'+urlencode({'msg':msg}))
        except (ValueError,PermissionError,sqlite3.Error) as ex:
            msg='Não foi possível gravar. Nenhuma alteração parcial foi confirmada.' if isinstance(ex,sqlite3.Error) else str(ex)
            status=403 if isinstance(ex,PermissionError) else 400
            if self.wants_json(): self.resposta(False,msg,status)
            else: self.send(page('Operação não concluída','<p><a href="/">Voltar ao início</a></p>',u,csrf,msg),status)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8000); p.add_argument('--db',default=str(ROOT/'data/scalibur.db')); args=p.parse_args(); repo=Repositorio(args.db); repo.iniciar(); repo.carga_demo(); server=Aplicacao(('127.0.0.1',args.port),repo); print(f'Hotel Scalibur: http://127.0.0.1:{args.port}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
if __name__=='__main__': main()
