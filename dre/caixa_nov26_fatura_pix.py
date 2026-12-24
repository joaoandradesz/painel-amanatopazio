# -*- coding: utf-8 -*-
"""Caixa de nov/26 da Amana: entra o que foi lancado no Omie em 23/12/2026 a noite (Joao) --
   fatura do cartao Bradesco paga em 10/11 (17.802,35, 52 compras) e 10 PIX da InfinitePay (4.920,00).
   So soma: a DRE nao muda (as compras ja estavam nela). Dezembro muda so de saldo inicial e final.
   Trava: Bradesco e InfinitePay de nov/26 no painel = extrato do Omie, lancamento a lancamento.

   PAINEL=<dir> GRAVA=1 python3 -B dre/caixa_nov26_fatura_pix.py PASTA
   PASTA tem depois_<conta>.json (ListarExtrato de 01 a 30/11 das duas contas)."""
import os,sys,json,copy,collections
AQ=os.path.dirname(os.path.abspath(__file__)); os.environ["MES"]="11"; os.environ["DFC"]=os.devnull
g={"__file__":os.path.join(AQ,"refaz_caixa_mes.py")}
fonte=open(g["__file__"],encoding="utf-8").read().rsplit("\nmain()",1)[0].replace('json.load(open(os.environ["DFC"]))',"{}")
exec(fonte,g)
carrega,soma_meses,R2,f,canon,depara=(g[k] for k in("carrega","soma_meses","R2","f","canon","depara"))
PASTA=sys.argv[1]; P=os.environ.get("PAINEL",os.path.dirname(AQ)).rstrip("/")+"/"
CT={"Bradesco":(5177543696,-17802.35,1.00),"Infinit Pay":(5177550204,4920.00,9052.41)}
REN=g["RENOMES"]["amana"]
s,a,b,D=carrega(P+"index.html"); D0=copy.deepcopy(D)
A=D["entities"]["amana"]; novos=[]
for conta,(cc,tot,fim) in CT.items():
    M=json.load(open(os.path.join(PASTA,"depois_%s.json"%cc)))
    ex=[m for m in M["listaMovimentos"] if m.get("cOrigem") in("Conta Paga","Conta Recebida")]
    ja=collections.Counter((t["d"],R2(t["v"])) for l in A["txp"]["11"].values() for t in l if t["b"]==conta)
    n=[]
    for m in ex:
        k=(m["dDataLancamento"][:5],R2(m["nValorDocumento"]))
        if ja[k]>0: ja[k]-=1
        else: n.append((REN.get(m["cDesCategoria"],m["cDesCategoria"]),{"d":k[0],"p":m["cRazCliente"],"b":conta,"nf":"","v":k[1]}))
    if not n: raise SystemExit("ja aplicado: "+conta)
    assert R2(sum(x["v"] for _,x in n))==tot,(conta,R2(sum(x["v"] for _,x in n)),tot); assert R2(M["nSaldoAtual"])==fim
    novos+=n
assert len(novos)==62
delta={c:v[1] for c,v in CT.items()}; dt=R2(sum(delta.values()))
meses=[str(x) for x in D["months"]]; m25=[str(x) for x in D["months_25"]]; assert meses[-1]=="12"
for e,pre in(("amana",""),("consol","Amana · ")):
    E=D["entities"][e]; pc=depara(D,[e,"amana"]); N=E["dfc"]["11"]
    for c,t in novos:
        sec,gr=pc[c]; no=N[sec].setdefault(gr,{"total":0.0,"cats":{}}); cd=no["cats"].setdefault(c,{"total":0.0})
        cd["total"]=R2(cd["total"]+t["v"]); no["total"]=R2(no["total"]+t["v"])
        E["txp"]["11"].setdefault(c,[]).append(dict(t,b=pre+t["b"]))
    for c in {c for c,_ in novos}: E["txp"]["11"][c].sort(key=lambda x:x["d"][3:]+x["d"][:2])
    N["resultado"]=R2(N["resultado"]+dt); N["acumulado"]=R2(N["acumulado"]+dt)
    Z=E["dfc"]["12"]; Z["saldo_inicial"]=R2(Z["saldo_inicial"]+dt); Z["acumulado"]=R2(Z["acumulado"]+dt)
    for nome,v in delta.items():
        for mes,cps in(("11",("sf",)),("12",("si","sf"))):
            x=next(x for x in E["dfc"][mes]["contas"] if x["n"]==pre+nome)
            for k in cps: x[k]=R2(x[k]+v)
        for mes in("11","12","T","TT"):
            x=next(x for x in D["saldo_contas"][e]["banco"][mes] if x["n"]==pre+nome); x["v"]=R2(x["v"]+v)
    for tot,ms in(("T",meses),("TT",m25+meses)):
        o,tx=soma_meses(E,ms); sf={c["n"]:c["sf"] for c in E["dfc"]["12"]["contas"]}
        o["contas"]=[{"n":c["n"],"si":c["si"],"sf":sf.get(c["n"],c["sf"])} for c in E["dfc"][tot]["contas"]]
        E["dfc"][tot]=o; E["txp"][tot]=tx
    for mes in("11","12"):
        d=E["dfc"][mes]; assert abs(d["saldo_inicial"]+d["resultado"]-d["acumulado"])<.011 and abs(sum(c["sf"] for c in d["contas"])-d["acumulado"])<.011,(e,mes)
    assert E["dfc"]["11"]["acumulado"]==E["dfc"]["12"]["saldo_inicial"]
    print("%-7s nov: %s -> %s | dez: %s -> %s"%(e,f(D0["entities"][e]["dfc"]["11"]["acumulado"]),f(N["acumulado"]),f(D0["entities"][e]["dfc"]["12"]["acumulado"]),f(Z["acumulado"])))
def tira(X):
    X=copy.deepcopy(X)
    for e in("amana","consol"):
        for k in("11","T","TT"): X["entities"][e]["dfc"].pop(k); X["entities"][e]["txp"].pop(k)
        for k in("saldo_inicial","acumulado","contas"): X["entities"][e]["dfc"]["12"].pop(k)
        for k in("11","12","T","TT"): X["saldo_contas"][e]["banco"].pop(k)
    return canon(X)
assert tira(D)==tira(D0),"mudou algo fora do caixa de nov e dos saldos"
c=collections.Counter()
for k,t in novos: c[k]+=t["v"]
for k,v in sorted(c.items(),key=lambda x:x[1]): print("   %-34s %12s"%(k,f(v)))
VELHO="Amana: constam no extrato do banco e ainda não no Omie a fatura do cartão Bradesco de R$ 17.802,35 (10/11) e dez PIX recebidos na InfinitePay que somam R$ 4.920,00. DRE:"
NOVO="Amana: da fatura do cartão Bradesco paga em 10/11 (R$ 17.802,35), R$ 899,72 ainda estão sem categoria definida, na linha Fatura de cartão de crédito do caixa. DRE:"
if os.environ.get("GRAVA"):
    blob=json.dumps(D,ensure_ascii=False)
    for arq in("index.html","socios.html"):
        t,x,y,Q=carrega(P+arq); assert canon(Q)==canon(D0),arq; r=t[:x]+blob+t[y:]
        assert r.count(VELHO)==1; open(P+arq,"w",encoding="utf-8").write(r.replace(VELHO,NOVO)); print("gravado",arq)
