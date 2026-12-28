# -*- coding: utf-8 -*-
"""Caixa de nov/26 da Amana: o PIX de 7.000,00 da Boldro (17/11) sai de Receita de Hospedagem e vai para
   Reembolso de Despesas do Grupo, como no Omie desde 28/12/2026 (Joao). Na Boldro e o Rateio CSC de out/26.
   Muda so de grupo: resultado, saldos e a DRE ficam iguais.   PAINEL=<dir> GRAVA=1 python3 -B dre/caixa_nov26_rateio_boldro.py"""
import os,json,copy
AQ=os.path.dirname(os.path.abspath(__file__)); os.environ["MES"]="11"; os.environ["DFC"]=os.devnull
g={"__file__":os.path.join(AQ,"refaz_caixa_mes.py")}
exec(open(g["__file__"],encoding="utf-8").read().rsplit("\nmain()",1)[0].replace('json.load(open(os.environ["DFC"]))',"{}"),g)
carrega,R2,f,canon=(g[k] for k in("carrega","R2","f","canon")); P=os.environ.get("PAINEL",os.path.dirname(AQ)).rstrip("/")+"/"
DE,PARA,V="Receita de Hospedagem","Reembolso de Despesas do Grupo",7000.0; GDE,GPARA="1.1 Receita bruta de vendas","2.8 Recuperação de despesas"
D=carrega(P+"index.html")[3]; D0=copy.deepcopy(D); D["obs"].append("BOLDRO PRAIA EMPREENDIMENTOS LTDA - RATEIO COMP 10.2026 DO BOLDRO PRA AMANA"); o=len(D["obs"])-1
tot=lambda N:R2(sum(x["total"] for s in("receitas","despesas") for x in N[s].values()))
for e in("amana","consol"):
    for m in("11","T","TT"):
        E=D["entities"][e]; N,X=E["dfc"][m],E["txp"][m]; a=tot(N)
        i=[k for k,t in enumerate(X[DE]) if t["d"]=="17/11" and t["p"].startswith("BOLDRO PRAIA") and t["v"]==V]; assert len(i)==1,(e,m,i)
        X.setdefault(PARA,[]).append(dict(X[DE].pop(i[0]),o=o)); X[PARA].sort(key=lambda x:x["d"][3:]+x["d"][:2]) if m=="11" else None
        r=N["receitas"][GDE]; d=N["despesas"][GPARA]; c=d["cats"].setdefault(PARA,{"total":0.0})
        for y,s in((r,-V),(r["cats"][DE],-V),(d,V),(c,V)): y["total"]=R2(y["total"]+s)
        assert tot(N)==a and abs(sum(t["v"] for t in X[DE])-r["cats"][DE]["total"])<.011 and abs(sum(t["v"] for t in X[PARA])-c["total"])<.011,(e,m)
        print("%-7s %-3s hospedagem %s | reembolso do grupo %s"%(e,m,f(r["cats"][DE]["total"]),f(c["total"])))
def tira(X):
    X=copy.deepcopy(X); X["obs"]=X["obs"][:len(D0["obs"])]
    for e in("amana","consol"):
        for m in("11","T","TT"):
            for s,k in(("receitas",GDE),("despesas",GPARA)): X["entities"][e]["dfc"][m][s].pop(k)
            for k in(DE,PARA): X["entities"][e]["txp"][m].pop(k,None)
    return canon(X)
assert tira(D)==tira(D0),"mudou algo fora das duas linhas"
if os.environ.get("GRAVA"):
    blob=json.dumps(D,ensure_ascii=False)
    for arq in("index.html","socios.html"):
        t,x,y,Q=carrega(P+arq); assert canon(Q)==canon(D0),arq; open(P+arq,"w",encoding="utf-8").write(t[:x]+blob+t[y:]); print("gravado",arq)
