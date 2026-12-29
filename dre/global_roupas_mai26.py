# -*- coding: utf-8 -*-
"""29/12/2026 (Joao: "Pode excluir as duas da Global Roupas e publicar"). As NF 3846 (1.064,00) e 3847 (13.192,00), de 08/05/2026,
   substituem a 4526 e a 3570, ja lancadas em marco e fevereiro: saem de Uniforme / Fardamento em mai/26, na Topazio e no consolidado.
   So investimento: EBITDA e caixa nao mudam (as duas nunca passaram pelo banco).
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/global_roupas_mai26.py"""
import os,sys,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"csc_29_12_nov26.py"),encoding="utf-8").read().split('\nif __name__=="__main__":')[0])
M="5"; UNI="Uniforme / Fardamento"; SAI={"000003846/1":-1064.0,"000003847/1":-13192.0}; V=14256.0
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if not any(t["nf"] in SAI for t in D["entities"]["topazio"]["tx"][M][UNI]): print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("topazio","consol"):
            E=D["entities"][e]; X=E["tx"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            fora=[t for t in X[UNI] if t["nf"] in SAI]; assert len(fora)==2 and all(t["v"]==SAI[t["nf"]] for t in fora)
            X[UNI]=[t for t in X[UNI] if t["nf"] not in SAI]; soma_cat(E,UNI,V)
            t,g,c=folha(E,UNI); no=next(x for x in E["dre"][M][t][g][c] if x["cat"]==UNI); assert abs(no["v"]-sum(x["v"] for x in X[UNI]))<.006
            ordena(E["dre"][M]); E["dre_result"][M]=tot(E["dre"][M]); assert abs(E["dre_result"][M]-(r0+V))<.006
            r,k=kpis(E["dre"][M],antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=k; assert abs(r["ebitda"]-antes["ebitda"])<.006
            print(arq,e,"mai EBITDA",r["ebitda"],"| resultado",antes["res"],"->",r["res"],"| uniforme",no["v"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; r1=E["dre_result"][T]
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); assert abs(r1+V-tot(arv))<.02,(e,T,r1,tot(arv))
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; assert abs(rt["ebitda"]-old["ebitda"])<.02
                print("   ",T,"resultado",old["res"],"->",rt["res"])
        s=s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
