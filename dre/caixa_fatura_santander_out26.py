# -*- coding: utf-8 -*-
"""28/12/2026 (Joao: "Sim"). O painel acompanha o que ja esta no Omie, sem mudar saldo nem valor da DRE:
   1) caixa de nov/26, Amana e consolidado: a fatura Santander de out (3.383,68, debito de 11/11) sai inteira de
      "Investimento Diversos" e entra compra a compra, na categoria do Omie (31 baixas).
   2) caixa de out/26, Topazio e consolidado: alojamento do gerente (3.100,00, 07/10) de "Aluguel" para "Custo de Alojamento".
   3) coluna Banco das compras dessa fatura na DRE: "Em aberto" -> "Santander c/c".
   Idempotente.  GRAVA=1 python3 -B dre/caixa_fatura_santander_out26.py EXTRATO.json TITULOS.json
   EXTRATO = ListarExtrato da Santander (01 a 30/11); TITULOS = copia dos 31 titulos (log da baixa)."""
import os,sys,json,copy
AQ=os.path.dirname(os.path.abspath(__file__)); os.environ["MES"]="11"; os.environ["DFC"]=os.devnull; sys.path.insert(0,AQ)
g={"__file__":os.path.join(AQ,"refaz_caixa_mes.py")}
exec(open(g["__file__"],encoding="utf-8").read().rsplit("\nmain()",1)[0].replace('json.load(open(os.environ["DFC"]))',"{}"),g)
carrega,soma_meses,R2,canon,depara=(g[k] for k in("carrega","soma_meses","R2","canon","depara"))
from detalhe_banco_obs import limpa
P=os.environ.get("PAINEL",os.path.dirname(AQ)).rstrip("/")+"/"; VAL=3383.68; REN=g["RENOMES"]["amana"]
EX=json.load(open(sys.argv[1])); J=json.load(open(sys.argv[2]))
M=[m for m in EX["listaMovimentos"] if "DEBITO DE R$ 3.383,68" in str(m.get("cObservacoes")).upper()]
assert len(M)==31 and R2(sum(m["nValorDocumento"] for m in M))==-VAL and {m["dDataLancamento"] for m in M}=={"11/11/2026"} and R2(EX["nSaldoAtual"])==0
TIT=[J["antes"][str(i)] for i,_ in J["ids"]]; novos=[]
for m in M:      # observacao vem do titulo: mesmo cliente e mesmo valor
    t=next(t for t in TIT if t["codigo_cliente_fornecedor"]==m["nCodCliente"] and abs(t["valor_documento"]+m["nValorDocumento"])<.005); TIT.remove(t)
    novos.append((REN.get(m["cDesCategoria"],m["cDesCategoria"]),m["cRazCliente"],R2(m["nValorDocumento"]),limpa(t["observacao"])))
assert not TIT
dia=lambda t:t["d"][3:]+t["d"][:2]
def soma(N,pc,c,v):
    sec,gr=pc[c]; no=N[sec].setdefault(gr,{"total":0.0,"cats":{}}); cd=no["cats"].setdefault(c,{"total":0.0})
    cd["total"]=R2(cd["total"]+v); no["total"]=R2(no["total"]+v)
    if not cd["total"]: del no["cats"][c]
    if not no["cats"]: del N[sec][gr]
def tira(X,c,v,d,quem):
    l=[t for t in X.get(c,[]) if abs(t["v"]+v)<.005 and t["d"]==d and quem in t["p"]]
    if not l: return None
    assert len(l)==1; X[c].remove(l[0])
    if not X[c]: del X[c]
    return l[0]
def poe(X,c,t): X.setdefault(c,[]).append(t); X[c].sort(key=dia)
def total(E,D,confere=False):
    m26=[str(x) for x in D["months"]]; m25=[str(x) for x in D["months_25"]]; assert m26[-1]=="12"
    for T,ms in(("T",m26),("TT",m25+m26)):
        o,tx=soma_meses(E,ms); o["contas"]=E["dfc"][T]["contas"]
        if confere: assert canon(o)==canon(E["dfc"][T]) and {c:len(l) for c,l in tx.items()}=={c:len(l) for c,l in E["txp"][T].items()},T
        else: E["dfc"][T]=o; E["txp"][T]=tx
for arq in("index.html","socios.html"):
    s,a,b,D=carrega(P+arq); D0=copy.deepcopy(D); ct=D["ctas"].index; ix={o:i for i,o in enumerate(D["obs"])}; feito=[]
    def obs(o):
        if o not in ix: ix[o]=len(D["obs"]); D["obs"].append(o)
        return ix[o]
    for e,pre in(("amana",""),("consol","Amana · ")):
        E=D["entities"][e]; pc=depara(D,[e,"amana"])
        if tira(E["txp"]["11"],"Investimento Diversos",VAL,"11/11","BANCO SANTANDER"):
            total(D0["entities"][e],D0,True); soma(E["dfc"]["11"],pc,"Investimento Diversos",VAL)
            for c,p,v,o in novos:
                soma(E["dfc"]["11"],pc,c,v); poe(E["txp"]["11"],c,{"d":"11/11","p":p,"b":pre+"Santander","nf":"","v":v,"c":ct(pre+"Santander c/c"),"o":obs(o)})
            total(E,D); feito.append("fatura "+e)
        n=[t for m in("10","11","T","TT") for l in E["tx"][m].values() for t in l
           if t.get("c")==ct(pre+"Em aberto") and "SANTANDER" in (t["p"]+" "+(D["obs"][t["o"]] if t.get("o") else "")).upper() and "COMP 09" not in (D["obs"][t["o"]] if t.get("o") else "")]
        if n:
            assert len(n)==90 and R2(sum(t["v"] for t in n)/3)==R2(-(VAL+30-34.10)),(e,len(n),R2(sum(t["v"] for t in n)/3))
            for t in n: t["c"]=ct(pre+"Santander c/c")
            feito.append("banco %s %d"%(e,len(n)//3))
    for e in("topazio","consol"):
        E=D["entities"][e]; t=tira(E["txp"]["10"],"Aluguel",3100.0,"07/10","JOADAN")
        if t:
            pc=depara(D,[e]); soma(E["dfc"]["10"],pc,"Aluguel",3100.0); soma(E["dfc"]["10"],pc,"Custo de Alojamento",-3100.0)
            poe(E["txp"]["10"],"Custo de Alojamento",t); total(E,D); feito.append("alojamento "+e)
    # travas: saldo e resultado do caixa iguais, DRE identica (fora a coluna Banco), detalhe = linha
    for e,E in D["entities"].items():
        O=D0["entities"][e]; assert E["dre"]==O["dre"] and D["resumo"]==D0["resumo"]
        for m,x in E["dfc"].items():
            y=O["dfc"][m]; assert all(x[k]==y[k] for k in("resultado","saldo_inicial","acumulado","contas")),(e,m)
            assert abs(sum(v["total"] for k in("receitas","despesas") for v in x[k].values())-sum(v["total"] for k in("receitas","despesas") for v in y[k].values()))<.02,(e,m)
            for gr in x["despesas"].values():
                assert abs(gr["total"]-sum(c["total"] for c in gr["cats"].values()))<.02
    print(arq,feito or "nada a fazer")
    if os.environ.get("GRAVA") and feito: open(P+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:])
