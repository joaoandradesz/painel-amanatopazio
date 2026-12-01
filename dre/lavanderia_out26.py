# -*- coding: utf-8 -*-
"""Lavanderia de out/26 da Topazio em outubro (Joao, 01/12/2026: "jogue em outubro, como tem sido com os demais meses").
   Titulo 3138806045, ATLANTIC LAUNDRY NORONHA, NFS-e 89 de R$ 6.069,00, emitida em 04/11 (boleto 02/11, pago 06/11).
   No Omie a emissao e 09/11, por isso caia em novembro; ago (NF de 31/08) e set (NF 50, "referente a setembro", 30/09)
   estao no ultimo dia do mes do servico. Mexe so no painel (topazio e consol), o Omie fica como esta.
   EBITDA out/26 da Topazio e do consolidado: -6.069,00. Idempotente.  PAINEL=<dir> GRAVA=1 python3 lavanderia_out26.py"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"publica_set.py")
g={"__file__":_p}; exec(open(_p,encoding="utf-8").read().rsplit("\nmain()",1)[0],g)
kpis,soma_em,ordena,cats_do_mes,carrega,R2=g["kpis"],g["soma_em"],g["ordena"],g["cats_do_mes"],g["carrega"],g["R2"]
PAINEL=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
M="10"; CAT="Lavanderia"; V=6069.00; NO=("1. Lucro Bruto","21. Custos","07. Lavanderia")
TX=[{"d":"31/10","p":"ATLANTIC LAUNDRY NORONHA LTDA · NFS-e 89 (emitida 04/11, serviço de outubro)","nf":"89","v":-V,"b":""}]
def tot(A): return R2(sum(x["v"] for t,gs in A.items() for gg,cos in gs.items() for co,l in cos.items() for x in l))
for arq in ("index.html","socios.html"):
    s,a,b,D=carrega(PAINEL+arq); mexeu=[]
    for e in ("topazio","consol"):
        E=D["entities"][e]; A=E["dre"][M]; X=E["tx"][M]
        if X.get(CAT): continue
        A.setdefault(NO[0],{}).setdefault(NO[1],{}).setdefault(NO[2],[]).append({"cat":CAT,"v":-V}); X[CAT]=list(TX)
        antes=dict(D["resumo"][e][M]); E["dre_result"][M]=tot(A)
        r,c=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c; mexeu.append((e,antes,r))
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for T,meses in (("T",m26),("TT",m26+m25)):
            arv={}; txa={}
            for m in meses:
                Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                for cat in cats_do_mes(Am):
                    if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
            ordena(arv); E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv)
            old=D["resumo"][e].get(T) or {}; rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct
        ordena(A)
    for e,antes,r in mexeu: print(arq,e,"ebitda",antes["ebitda"],"->",r["ebitda"],"| res",antes["res"],"->",r["res"])
    if os.environ.get("GRAVA") and mexeu: open(PAINEL+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:])
