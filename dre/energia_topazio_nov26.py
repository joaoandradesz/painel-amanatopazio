# -*- coding: utf-8 -*-
"""29/12/2026 (Joao: "Ok! Pode trocar"): energia da pousada ref. 11/2026, NF 440411454, 3.473,50, entra em nov/26
   na Topazio e no consolidado, como no Omie (titulo 3153156752, emissao 30/11). So DRE: vence 07/01/2027.
   Tira o aviso de que faltava a conta. Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/energia_topazio_nov26.py"""
import os,sys,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"tiago_24_12_2026.py"),encoding="utf-8").read().split('if __name__=="__main__":')[0])
M,CAT,V="11","Energia Elétrica",3473.50
OBS="NEOENERGIA S.A - EM NOME DA POUSADA TOPAZIO - CODIGO CLIENTE 7067920648 - COMP 11/2026"
AVISO=". Na Topázio, não há conta de energia lançada em novembro'"
def idx(L,x):
    if x not in L: L.append(x)
    return L.index(x)
def onde(A):
    return next((t,g,c) for t,gs in A.items() for g,cs in gs.items() for c,l in cs.items() if any(x["cat"]==CAT for x in l))
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if CAT in D["entities"]["topazio"]["tx"][M]: print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("topazio","consol"):
            E=D["entities"][e]; A=E["dre"][M]; X=E["tx"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            t,g,c=onde(E["dre"]["10"]); mod=E["tx"]["10"][CAT][0]; assert CAT not in X
            A.setdefault(t,{}).setdefault(g,{}).setdefault(c,[]).append({"cat":CAT,"v":-V})
            X[CAT]=[{"d":"30/11","p":mod["p"],"nf":"440411454","v":-V,"b":"","c":idx(D["ctas"],"Em aberto"),"o":idx(D["obs"],OBS)}]
            ordena(A); E["dre_result"][M]=tot(A); assert abs(E["dre_result"][M]-(r0-V))<.006
            r,k=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=k
            assert abs(r["ebitda"]-(antes["ebitda"]-V))<.006 and abs(r["res"]-(antes["res"]-V))<.006
            print(arq,e,(t,g,c),"EBITDA",antes["ebitda"],"->",r["ebitda"],"| resultado",antes["res"],"->",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; r1=E["dre_result"][T]
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); assert abs(r1-V-tot(arv))<.02,(e,T,r1,tot(arv))
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; print("     ",T,"EBITDA",old.get("ebitda"),"->",rt["ebitda"])
        pos=s[b:]; assert pos.count(AVISO)==1; pos=pos.replace(AVISO,"'")
        s=s[:a]+json.dumps(D,ensure_ascii=False)+pos
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
