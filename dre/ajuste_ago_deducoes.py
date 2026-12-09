# -*- coding: utf-8 -*-
"""Agosto/2026 (decisao do Joao, 09/12/2026): a NFS-e 129 CONTA na receita bruta, mas nao
conta da receita bruta para baixo (receita liquida, EBITDA, resultado iguais ao entregue).

Roda depois de dre/retifica_ago_linhas.py: tira a linha de ajuste de -17.155,91 de dentro de
"01. Receita Bruta de Vendas" e a poe logo abaixo, em "03. Deducoes de Receita".
Receita bruta de agosto +17.155,91; deducoes -17.155,91; receita liquida e EBITDA iguais.
Mes 8 e acumulados T/TT (Amana e consolidado), resumo e comp refeitos pela regra do publica_set.
   python3 dre/ajuste_ago_deducoes.py            -> mostra
   GRAVA=1 python3 dre/ajuste_ago_deducoes.py    -> grava index.html e socios.html"""
import json,os,sys,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from consolida import carrega
P=os.path.expanduser("~/painel-amanatopazio/")
_p=P+"dre/publica_set.py"; _g={"__file__":_p}; exec(open(_p,encoding="utf-8").read().rsplit("\nmain()",1)[0],_g)
kpis=_g["kpis"]
R2=lambda v: round((v or 0)+0.0,2)
f=lambda v: format(R2(v),",.2f").replace(",","@").replace(".",",").replace("@",".")
AJ="(−) NFS-e 129 de agosto, a reconhecer no fechamento de dez/26"; NF129=17155.91
T1,G1="1. Lucro Bruto","01. Receita Líquida Operacional"; RB,DED="01. Receita Bruta de Vendas","03. Deduções de Receita"

def aplica(D):
    out=[]
    for e,suf in (("amana",""),("consol"," (Amana)")):
        E=D["entities"][e]
        for m in ("8","T","TT"):
            if m not in E["dre"]: continue
            no=E["dre"][m][T1][G1]
            x=[y for y in no[RB] if y["cat"]==AJ+suf]
            assert len(x)==1 and abs(x[0]["v"]+NF129)<0.01, "%s %s: linha de ajuste nao esta na receita bruta"%(e,m)
            no[RB].remove(x[0]); no.setdefault(DED,[]).append(x[0]); no[DED].sort(key=lambda y:-abs(y["v"]))
            old=D["resumo"][e].get(m) or {}; antes=dict(old)
            r,c=kpis(E["dre"][m],old.get("oc"),old.get("adr"))
            D["resumo"][e][m]=r; E["comp"][m]=c; E["dre_result"][m]=r["res"]
            assert abs(r["rb"]-antes["rb"]-NF129)<0.01 and abs(r["ebitda"]-antes["ebitda"])<0.01 and abs(r["res"]-antes["res"])<0.01
            out.append((e,m,antes["rb"],r["rb"],antes["ebitda"],r["ebitda"],c["rl"]))
    return out

if __name__=="__main__":
    s,a,b,D=carrega(P+"index.html"); D0=copy.deepcopy(D)
    for e,m,rb0,rb1,eb0,eb1,rl in aplica(D):
        print("  %-7s %-3s receita bruta %14s -> %14s | receita liquida %14s | EBITDA %14s -> %14s"%(e,m,f(rb0),f(rb1),f(rl),f(eb0),f(eb1)))
    # fora de dre/resumo/comp/dre_result nada muda
    X0=copy.deepcopy(D0); X1=copy.deepcopy(D)
    for X in (X0,X1):
        for e in X["entities"]:
            for k in ("dre","comp","dre_result"): X["entities"][e][k]=None
        X["resumo"]=None
    assert json.dumps(X0,sort_keys=True)==json.dumps(X1,sort_keys=True), "algo fora da DRE mudou"
    print("  trava: EBITDA e resultado iguais; fora da DRE nada mudou")
    if os.environ.get("GRAVA"):
        blob=json.dumps(D,ensure_ascii=False)
        for arq in ("index.html","socios.html"):
            t,x,y,_=carrega(P+arq); open(P+arq,"w",encoding="utf-8").write(t[:x]+blob+t[y:]); print("  gravado",arq)
