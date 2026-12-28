# -*- coding: utf-8 -*-
"""Joao, 28/12/2026: o rateio de 7.000,00 da Boldro entra na DRE da Amana em out/26, o mesmo mes em que esta na
   Boldro (Rateio CSC, 31/10). Linha Reembolso de Despesas do Grupo, a categoria do titulo 5338860409 no Omie.
   Fica abaixo do EBITDA, como em jan, mar e abr. O caixa nao muda: o PIX segue em 17/11.   Idempotente.  PAINEL=<dir> GRAVA=1 python3 -B dre/rateio_boldro_out26.py"""
import os,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"tiago_24_12_2026.py"),encoding="utf-8").read().split('if __name__=="__main__":')[0])
M="10"; CAT,V="Reembolso de Despesas do Grupo",7000.0; T0,G0,C0="2. Despesas","01. Variáveis","02. Recuperação de Despesas Variáveis"
OBS="BOLDRO PRAIA EMPREENDIMENTOS LTDA - RATEIO COMP 10.2026 DO BOLDRO PRA AMANA"
def idx(L,x):
    if x not in L: L.append(x)
    return L.index(x)
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if CAT in D["entities"]["amana"]["tx"][M]: print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("amana","consol"):
            E=D["entities"][e]; A=E["dre"][M]; X=E["tx"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            A[T0][G0][C0].append({"cat":CAT,"v":V}); assert CAT not in X
            X[CAT]=[{"d":"31/10","p":"BOLDRO PRAIA EMPREENDIMENTOS LTDA","nf":"","v":V,"b":"","c":idx(D["ctas"],("Amana · " if e=="consol" else "")+"Santander c/c"),"o":idx(D["obs"],OBS)}]
            ordena(A); E["dre_result"][M]=tot(A); assert abs(E["dre_result"][M]-r0-V)<.006
            r,c=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c; assert r["ebitda"]==antes["ebitda"] and abs(r["res"]-antes["res"]-V)<.006   # reembolso do grupo e receita nao operacional
            print(arq,e,"EBITDA out",antes["ebitda"],"->",r["ebitda"],"| resultado",antes["res"],"->",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; r1=E["dre_result"][T]
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); assert abs(r1+V-tot(arv))<.02,(e,T,r1,tot(arv))
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; print("     ",T,"EBITDA",old.get("ebitda"),"->",rt["ebitda"])
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]); print("gravado",arq)
