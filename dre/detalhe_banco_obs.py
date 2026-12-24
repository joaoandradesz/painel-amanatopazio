# -*- coding: utf-8 -*-
"""Poe a conta que pagou (c) e a observacao do Omie (o) em cada lancamento do clique, DRE e fluxo.

Uso: python3 dre/detalhe_banco_obs.py PASTA [--grava]    (PASTA = saida do puxa_banco_obs.py)
Rodar DEPOIS de qualquer atualizacao dos lancamentos: item novo nasce sem os dois campos.

c e o sao indices de D.ctas e D.obs: a mesma observacao aparece no mes, no acumulado e no
consolidado, e repetir o texto dobraria a pagina. O campo b NAO muda: a tabela "vendas por
meio" soma por ele. Trava: tirando c, o, ctas e obs, o D tem que ser identico ao de antes.
"""
import collections, datetime, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mascara
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# a pagina e publica: o que identifica ou da acesso a pessoa nao vai junto
MASC = [(re.compile(r'\S+@\S+'), '[e-mail]'),
        (re.compile(r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f-]{18,}\b', re.I), '[chave]'),
        (re.compile(r'(?<![\d/.-])\d{3}\.\d{3}\.\d{3}-?\d{2}(?![\d/])'), '[CPF]'),
        (re.compile(r'(?<!\d)(?:\+?55\s?)?\(?\d{2}\)?\s?9\s?\d{4}[-\s]?\d{4}(?!\d)'), '[telefone]'),
        (re.compile(r'\+55\s?\(?\d{2}\)?\s?\d{4,5}[-\s]?\d{4}(?!\d)|\(\d{2}\)\s?\d{4,5}-?\d{4}(?!\d)|(?<!\d)\d{2} \d{4,5}-\d{4}(?!\d)'), '[telefone]'),
        (re.compile(r'((?:pix|cpf|chave|cel(?:ular)?|tel(?:efone)?|fone|whats\w*)\W{0,12})\d[\d .()/-]{7,}\d', re.I), r'\1[oculto]'),
        (re.compile(r'((?:ag(?:[eê]ncia)?|conta|c/c|cc)\W{1,4})\d[\d.-]{2,}\d', re.I), r'\1[oculto]')]


RESERVADO = re.compile(r'pens[aã]o\s+aliment|atestad|doen[cç]a|afast\w*\W+inss|\bpor fora\b|fora da folha|n[aã]o estava na folha|sem nota', re.I)
RUIDO = re.compile(r'^Conta a (?:Pagar|Receber) importada automaticamente[^|]*(?:\||$)|\|\s*concilia[cç][aã]o .*$'
                   r'|\|?\s*(?:chave\s+)?pix\W{0,4}\S*(?:br\.gov\.bcb|00020[12]).*$', re.I)


# estadia: data em que a pessoa esta (ou estara) na pousada, quem vai junto, voucher e codigo que abre a nota
ESTADIA = re.compile(r'h[oó]spedes?\s*:[^|]*?(?=check|\||$)|per[ií]odo\s*:?\s*\d\d/\d\d[^|]*|check(?:\W{0,3}(?:in|out))?\b\W*(?:\d\d/\d\d(?:/\d{2,4})?)?'
                     r'|(?<=\|)\s*\d\d/\d\d(?:/\d{2,4})?\s*(?:a|até|-)\s*\d\d/\d\d[^|]*|vouch\w*\s*:?[^|]*|c[oó]digo de verifica\w*\s*:?\s*\w*', re.I)


def cpf(m):
    """11 digitos soltos: so mascara se os digitos verificadores forem de CPF"""
    d = [int(c) for c in m.group()]
    dv = lambda n: (sum(x * (n + 1 - i) for i, x in enumerate(d[:n])) * 10 % 11) % 10
    return '[CPF]' if dv(9) == d[9] and dv(10) == d[10] else m.group()


VER = 'Observação reservada: ver no Omie'


def limpa(s):
    s = re.sub(r'\s+', ' ', html.unescape(str(s or '')))
    if RESERVADO.search(s):
        return VER
    s = ESTADIA.sub('', RUIDO.sub('', RUIDO.sub('', s)))
    for rx, por in MASC:
        s = rx.sub(por, s)
    s = re.sub(r'(?<!\d)\d{11}(?!\d)', cpf, s)
    s = s.translate(str.maketrans('{}<>', '()()'))     # o conferidor conta chaves no HTML
    return re.sub(r'\s*\|[\s|]*', ' | ', s).strip(' |')[:300]


def cent(v): return int(round(abs(v or 0) * 100))
def data(s): return datetime.date(int(s[6:10]), int(s[3:5]), int(s[:2]))
def norm(s): return re.sub(r'[^A-Z0-9]+', ' ', unicodedata.normalize('NFKD', html.unescape(str(s or ''))).encode('ascii', 'ignore').decode().upper()).strip()
def num(s): return re.sub(r'\D', '', mascara.texto(str(s or ''))).lstrip('0')     # o painel guarda CPF mascarado: comparar igual
VAZIAS = set('LTDA EIRELI COMERCIO SERVICOS SERVICO DISTRIBUIDORA SILVA SANTOS PAGAMENTO PAGAMENTOS PARA CLIENTE CLIENTES CONSUMIDOR DIVERSOS TOMADOR BRASIL EMPREENDIMENTOS TRANSF NOTA'.split())
def fichas(s): return {w for w in norm(s).split() if len(w) > 3 and not w.isdigit() and w not in VAZIAS}


def conta(n):
    n = re.sub(r'_Top_[\d-]+', '', html.unescape(n or '')).strip()
    n = {'Infinit Pay': 'InfinitePay', 'Infinitepay': 'InfinitePay', 'Mercado Pago - Amana': 'Mercado Pago'}.get(n, n)
    return n + ' c/c' if n in ('Santander', 'Bradesco') else n


def base(pasta, e):
    le = lambda q: json.load(open(os.path.join(pasta, '%s_%s.json' % (e, q))))
    cad = le('cadastro'); cc = {k: conta(v) for k, v in cad.pop('cc').items()}
    cli = {c[0]: c[1:] for v in cad.values() for c in v}
    pagou = collections.defaultdict(list)
    for v in le('baixas').values():
        for x in v:
            n = cc.get(str(x['nCodCC']))
            if n and n not in pagou[x['nCodTitulo']]: pagou[x['nCodTitulo']].append(n)
    comp, cx = [], []
    for q, sg in (('pagar', -1), ('receber', 1)):
        for v in le(q).values():
            for t in v:
                if t.get('status_titulo') == 'CANCELADO': continue
                nm = cli.get(t.get('codigo_cliente_fornecedor'), ['', ''])
                c = pagou.get(t['codigo_lancamento_omie'])
                aberto = t.get('status_titulo') not in ('PAGO', 'RECEBIDO', 'LIQUIDADO')
                r = dict(d=data(t['data_emissao']), nomes={norm(n)[:40] for n in nm if n}, sg=sg,
                         c=' + '.join(c) if c else ('Em aberto' if aberto else ''), o=str(t.get('observacao') or ''),
                         nf={num(t.get('numero_documento')), num(t.get('numero_documento_fiscal'))} - {''})
                r['f'] = fichas(' '.join(nm) + ' ' + r['o'])
                for w in {cent(t['valor_documento'])} | {cent(k['valor']) for k in t.get('categorias') or []}: comp.append(dict(r, v=w, id=t['codigo_lancamento_omie']))
    # fatura de cartao baixada compra a compra: a observacao da baixa e a mesma em todas; vale a do
    # titulo pago naquele dia, daquele fornecedor e naquele valor
    pago = {(x['nCodTitulo'], x['dDtPagamento']) for v in le('baixas').values() for x in v}
    tit = [t for v in le('pagar').values() for t in v if t.get('observacao')]
    cart = collections.defaultdict(list); por = collections.defaultdict(list)
    for t in tit: por[t['codigo_lancamento_omie']].append(t)
    for i, d in sorted(pago):
        for t in por.get(i, ()): cart[t['codigo_cliente_fornecedor'], cent(t['valor_documento']), d].append(t['observacao'])
    for k, v in le('extrato').items():
        for x in v:
            if x.get('cSituacao') in (None, 'Previsto') or not x.get('nValorDocumento'): continue
            n = html.unescape(x.get('cDesCliente') or x.get('cRazCliente') or '')
            r = dict(d=data(x['dDataLancamento']), nomes={norm(n)[:40]} - {''}, sg=1 if x.get('cNatureza') == 'R' else -1, c=cc.get(k.split()[0], ''),
                     o=str(x.get('cObservacoes') or ''), nf={num(x.get('cNumero'))} - {''}, v=cent(x['nValorDocumento']), id='x%s' % x['nCodLancamento'])
            if r['o'].startswith('FATURA BRADESCO - DEBITO'):
                q = cart.get((x.get('nCodCliente'), r['v'], x['dDataLancamento']))
                q = q.pop(0) if q else ''
                if q and not q.startswith('Incluído a partir'): r['o'] = q
            r['f'] = fichas(n + ' ' + r['o'])
            cx.append(r)
            if x.get('cOrigem') not in ('Conta Paga', 'Conta Recebida'): comp.append(r)     # avulso: nao tem titulo
    return comp, cx


def casa(itens, pool):
    """itens = [(item, data)] de um regime. Devolve {id(item): (conta, observacao)}; a melhor evidencia escolhe primeiro."""
    por_v, por_n = collections.defaultdict(list), collections.defaultdict(list)
    for r in pool:
        por_v[r['v']].append(r)
        for n in r['nomes']: por_n[n].append(r)
    P = []
    for t, d in itens:
        nm, f, nf, sg = norm(t['p'].split(' · ')[0])[:40], fichas(t['p']), num(t.get('nf')), 1 if t['v'] > 0 else -1
        # 2025 nao esta no Omie: janela larga casaria dezembro com janeiro. Saida longe da data e coincidencia de valor
        C = [r for r in por_v.get(cent(t['v']), ()) if abs((r['d'] - d).days) <= (5 if d.year < 2026 else 62 if sg > 0 else 20)]
        so = len({r['id'] for r in C if r['d'] == d}) == 1
        for r in C:
            dd = abs((r['d'] - d).days)
            n = 5 if nm and any(nm[:min(len(x), 40)] == x[:len(nm)] for x in r['nomes']) else 3 if f & r['f'] else 0
            k = 3 if nf and nf in r['nf'] else 0
            b = 2 if t.get('b') and conta(t['b'].split(' · ')[-1]) == r['c'] else 0
            if n or k or (dd == 0 and so):
                P.append((-(n + k + b + (4 if dd == 0 else 2 if dd <= 5 else 0) - (3 if sg != r['sg'] else 0)), dd, id(t), id(r), t, r))
    P.sort(key=lambda x: x[:2])
    A, usado = {}, set()
    for s, dd, i, j, t, r in P:
        if i not in A and (r['id'], r['v']) not in usado and s <= -4:
            A[i] = (r['c'], r['o']); usado.add((r['id'], r['v'])); PROVA[i] = (s, r)
    n1 = len(A)
    # rateio, parcela ou nota com valor diferente do titulo: mesmo nome e mesma data (ou nota). So leva
    # a observacao quando ela e unica; com mais de uma nao da para saber qual e a do lancamento.
    for t, d in itens:
        if id(t) in A or d.year < 2026: continue
        nm, nf, sg = norm(t['p'].split(' · ')[0])[:40], num(t.get('nf')), 1 if t['v'] > 0 else -1
        C = [r for r in por_n.get(nm, ()) if r['sg'] == sg and abs((r['d'] - d).days) <= 62]
        for G in ([r for r in C if nf and nf in r['nf']], [r for r in C if r['d'] == d and (not t.get('b') or conta(t['b'].split(' · ')[-1]) == r['c'])]):
            if G and nm not in ('CLIENTE CONSUMIDOR SEM TOMADOR', 'CLIENTES DIVERSOS'):
                cs = sorted({x for r in G for x in r['c'].split(' + ') if x}); os_ = {r['o'].strip() for r in G}
                A[id(t)] = (' + '.join(cs) if len(cs) < 3 else '', os_.pop() if len(os_) == 1 else ''); break
    # nota de hospedagem paga antes, como adiantamento: nao ha titulo com o numero dela, mas o hospede
    # e o mesmo. Vale a conta em que ele pagou; a observacao, so se for unica.
    for t, d in itens:
        nm = norm(t['p'].split(' · ')[0])[:40]
        if id(t) in A or d.year < 2026 or t['v'] <= 0 or not num(t.get('nf')) or len(nm.split()) < 2 or nm.startswith(('CLIENTE', 'AMANA', 'POUSADA')): continue
        C = [r for r in por_n.get(nm, ()) if r['sg'] > 0 and -200 <= (r['d'] - d).days <= 62]
        cs = sorted({x for r in C for x in r['c'].split(' + ') if x and x != 'Em aberto'}); os_ = {r['o'].strip() for r in C}
        if C and len(cs) < 3: A[id(t)] = (' + '.join(cs), os_.pop() if len(os_) == 1 else '')
    return A, n1


def obs_de(t, texto):
    """entrada sem cadastro proprio: a observacao traz o nome do hospede ou do investidor, que o painel nao mostra"""
    o = limpa(texto)
    return VER if o and t['v'] > 0 and re.match('Clientes? (Consumidor|Diversos)', t['p']) else o


def ano(mk, d):
    a, m = (2025, int(mk[2:])) if len(mk) == 4 else (2026, int(mk))
    x = int(d[3:5])
    return a - 1 if x - m > 6 else a + 1 if m - x > 6 else a


def enriquece(D, pasta):
    for x in ('ctas', 'obs'): D.pop(x, None)
    IC, IO = {}, {}
    poe = lambda I, s: I.setdefault(s, len(I))
    ES = D['entities']
    for E in ES.values():
        for q in ('tx', 'txp'):
            for T in E[q].values():
                for L in T.values():
                    for t in L: t.pop('c', None); t.pop('o', None)
    K = lambda t: (t['d'], t['p'], cent(t['v']), t['v'] > 0, t.get('nf') or '')
    for q in ('tx', 'txp'):
        doc = {}
        for e in ('amana', 'topazio'):
            comp, cx = base(pasta, e) if e not in CACHE else CACHE[e]
            CACHE[e] = (comp, cx)
            it, mes = [], {}
            for mk, T in ES[e][q].items():
                if not mk.isdigit(): continue
                for c, L in T.items():
                    for t in L:
                        if not re.match(r'\d\d/\d\d$', t['d'] or ''): continue
                        try: d = datetime.date(ano(mk, t['d']), int(t['d'][3:5]), int(t['d'][:2]))
                        except ValueError: continue
                        it.append((t, d)); mes[id(t)] = (mk, c)
            # 2025 e regime de caixa nas duas listas
            A = {}; n1 = 0
            for pool, sel in ((comp if q == 'tx' else cx, [x for x in it if len(mes[id(x[0])][0]) < 4]), (cx, [x for x in it if len(mes[id(x[0])][0]) == 4])):
                a, k = casa(sel, pool); A.update(a); n1 += k
            meu = collections.defaultdict(list)
            for t, d in it:
                c, o = A.get(id(t), ('', ''))
                m = re.match(r'(Bradesco|Santander) [^·]+ · ', t['p'])
                c = c or (conta(t['b']) if t.get('b') else '') or ('Cartão ' + m[1] if m else '')
                if t.get('b'): c = conta(t['b'])
                o = obs_de(t, o)
                if c: t['c'] = poe(IC, c)
                if o: t['o'] = poe(IO, o)
                meu[K(t)].append((mes[id(t)], c, o, e))
            for mk, T in ES[e][q].items():
                if mk.isdigit(): continue
                fila = {k: list(v) for k, v in meu.items()}
                for cat, L in T.items():
                    for t in L:
                        F = fila.get(K(t))
                        if F:
                            x = next((x for x in F if x[0][1] == cat), F[0]); F.remove(x)
                            if x[1]: t['c'] = poe(IC, x[1])
                            if x[2]: t['o'] = poe(IO, x[2])
            for k, v in meu.items(): doc.setdefault(k, []).extend(v)
            n = len(it); print(e, q, n, 'casou', len(A), 'exato', n1, 'conta', sum('c' in t for t, _ in it), 'obs', sum('o' in t for t, _ in it))
        n = c1 = o1 = 0
        for mk, T in ES['consol'][q].items():
            fila = {k: list(v) for k, v in doc.items()}
            for cat, L in T.items():
                for t in L:
                    n += 1; F = fila.get(K(t))
                    if not F: continue
                    x = next((x for x in F if x[0][0] == mk), F[0]); F.remove(x)
                    emp = {'amana': 'Amana', 'topazio': 'Topázio'}[x[3]]
                    t['c'] = poe(IC, emp + ' · ' + x[1] if x[1] else emp + ' · —'); c1 += bool(x[1])
                    if x[2]: t['o'] = poe(IO, x[2]); o1 += 1
        print('consol', q, n, 'conta', c1, 'obs', o1)
    D['ctas'], D['obs'] = list(IC), list(IO)


CACHE, PROVA = {}, {}


def le(arq):
    s = open(arq, encoding='utf-8').read(); i = s.index('const D=') + 8
    D, n = json.JSONDecoder().raw_decode(s[i:])
    return s, i, i + n, D


def nu(D):
    D = json.loads(json.dumps(D)); D.pop('ctas', None); D.pop('obs', None)
    for E in D['entities'].values():
        for q in ('tx', 'txp'):
            for T in E[q].values():
                for L in T.values():
                    for t in L: t.pop('c', None); t.pop('o', None)
    return D


if __name__ == '__main__':
    s, i, j, D = le(os.path.join(RAIZ, 'index.html')); antes = nu(D)
    enriquece(D, sys.argv[1])
    assert nu(D) == antes, 'mudou algo alem de conta e observacao'
    novo = json.dumps(D, ensure_ascii=False).replace('</', '<\\/')
    print('contas', len(D['ctas']), 'observacoes', len(D['obs']), 'pagina +%d KB' % ((len(novo) - (j - i)) // 1024))
    if '--grava' in sys.argv:
        for arq in ('index.html', 'socios.html'):
            s, i, j, X = le(os.path.join(RAIZ, arq)); assert nu(X) == antes, arq + ': dados diferentes do index'
            open(os.path.join(RAIZ, arq), 'w', encoding='utf-8').write(s[:i] + novo + s[j:])
        print('gravado')
