# -*- coding: utf-8 -*-
"""29/12/2026 (Joao: "Pode incluir os quatro de novembro e os dois fretes e publicar"). O que o CSC lancou no Omie, em nov/26:
   1) Amana: esquadrias do bangalo, NF 1099, 22.633,57 em 3 parcelas (5351497509/11/13) = investimento.
   2) Topazio: madeira do bangalo, NF 413, 3.800,00 (3152345155) = investimento.
   3) Amana: teclado do CSC, 121,99 (5334524432), de Moveis e Utensilios para Material de Escritorio, na DRE e no caixa.
   4) Consolidado: a energia da pousada diz "Topazio · Em aberto", como as outras linhas.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/csc_29_12_nov26.py"""
import os,sys,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"tiago_24_12_2026.py"),encoding="utf-8").read().split('if __name__=="__main__":')[0])
M="11"; BAN,OBR,MOV,ESC="Investimento Bangalô","Material Obras Investimento","Móveis e Utensílios","Material de Escritório"
O99="NF 1099 - COMPRA DE ESQUADRIAS DE JATOBA COM VIDRO - 04 PORTAS E 03 JANELAS PARA CONSTRUCAO DO BANGALO - VALOR TOTAL R$ 22.633,57 - PARC %d/3"
NOVO=[("amana",BAN,"10/11","CAIO FREIRE DIAS BARBOZA","000001099",v,c,O99%n) for n,v,c in((1,11000.0,"Santander c/c"),(2,5000.0,"Santander c/c"),(3,6633.57,"Em aberto"))]
NOVO+=[("topazio",OBR,"27/11","A FERREIRA COMERCIO DE MADEIRAS LTDA","000000413",3800.0,"Em aberto","A FERREIRA COMERCIO DE MADEIRAS LTDA - NF 413 - COMPRA DE MADEIRA MACARANDUBA PARA FABRICACAO DOS PORTAIS DAS PORTAS DO BANGALO - VALOR TOTAL R$ 3.800,00")]
NOME={"amana":"Amana · ","topazio":"Topázio · "}; dia=lambda x:x["d"][3:]+x["d"][:2]
def idx(L,x):
    if x not in L: L.append(x)
    return L.index(x)
def folha(E,cat):
    """(t,g,c) onde a categoria mora na arvore, por qualquer mes"""
    return next((t,g,c) for A in E["dre"].values() for t,gs in A.items() for g,cs in gs.items() for c,l in cs.items() if any(x["cat"]==cat for x in l))
def soma_cat(E,cat,v):
    t,g,c=folha(E,cat); l=E["dre"][M].setdefault(t,{}).setdefault(g,{}).setdefault(c,[]); x=next((x for x in l if x["cat"]==cat),None)
    if x: x["v"]=R2(x["v"]+v)
    else: l.append({"cat":cat,"v":R2(v)})
def move(X,v,quem):
    l=[t for t in X[MOV] if abs(t["v"]+v)<.005 and quem in t["p"]]; assert len(l)==1; X[MOV].remove(l[0]); X.setdefault(ESC,[]).append(l[0]); X[ESC].sort(key=dia)
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if any(t["nf"]=="000001099" for t in D["entities"]["amana"]["tx"][M][BAN]): print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("amana","topazio","consol"):
            E=D["entities"][e]; X=E["tx"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]; inv=0; tec=0
            for q,cat,d,p,nf,v,conta,obs in NOVO:
                if e not in(q,"consol"): continue
                folha(E,cat) if e!="consol" else None
                soma_cat(E,cat,-v); X.setdefault(cat,[]).append({"d":d,"p":p,"nf":nf,"v":-v,"b":"","c":idx(D["ctas"],(NOME[q] if e=="consol" else "")+conta),"o":idx(D["obs"],obs)}); X[cat].sort(key=dia); inv=R2(inv+v)
            if e!="topazio":
                tec=121.99; move(X,tec,"EBAZAR"); soma_cat(E,MOV,tec); soma_cat(E,ESC,-tec)
                for k in("11","T","TT"):
                    F=E["dfc"][k]["despesas"]; de=next(g for g in F.values() if MOV in g["cats"]); pa=next(g for g in F.values() if ESC in g["cats"]); t0=R2(de["total"]+pa["total"])
                    for g,c,x in((de,MOV,tec),(pa,ESC,-tec)): g["cats"][c]["total"]=R2(g["cats"][c]["total"]+x); g["total"]=R2(g["total"]+x)
                    assert abs(de["total"]+pa["total"]-t0)<.006
                move(E["txp"]["11"],tec,"EBAZAR")
                # o caixa ja tem dezembro: T e TT = soma dos meses, na mesma lista de lancamentos
                for k in("T","TT"): move(E["txp"][k],tec,"EBAZAR")
            if e=="consol":
                en=X["Energia Elétrica"]; assert len(en)==1; en[0]["c"]=idx(D["ctas"],"Topázio · Em aberto")
            ordena(E["dre"][M]); E["dre_result"][M]=tot(E["dre"][M]); assert abs(E["dre_result"][M]-(r0-inv))<.006
            r,c=kpis(E["dre"][M],antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c
            assert abs(r["ebitda"]-(antes["ebitda"]-tec))<.006
            print(arq,e,"EBITDA",antes["ebitda"],"->",r["ebitda"],"| resultado",antes["res"],"->",r["res"],"| investimento novo",inv)
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; r1=E["dre_result"][T]
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); assert abs(r1-inv-tot(arv))<.02,(e,T,r1,tot(arv))
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; assert abs(rt["ebitda"]-(old["ebitda"]-tec))<.02
        s=s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
