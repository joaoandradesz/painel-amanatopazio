# -*- coding: utf-8 -*-
"""29/12/2026 (Joao: "Pode tirar a lavanderia de novembro e a bicicleta da Topazio"). Topazio e consolidado:
   1) nov/26: sai a NFS-e 89 de lavanderia (6.069,00), servico de outubro que ja esta em 31/10. EBITDA e resultado +6.069,00.
   2) mar/26: sai a bicicleta eletrica, NF 85735 (7.397,83). Quem pagou foi a Amana, no cartao, e as 6 parcelas (7.397,83) ja estao la.
      E investimento: o EBITDA nao muda. Amana e caixa nao mudam em nada.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/lavanderia_e_bicicleta.py"""
import os,sys,json,copy
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"csc_29_12_nov26.py"),encoding="utf-8").read().split('\nif __name__=="__main__":')[0])
SAI=(("3","Veículos","000085735/1","17/03",7397.83,0.0),("11","Lavanderia","89","09/11",6069.0,6069.0))   # mes, categoria, nota, dia, valor, efeito no EBITDA
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq); D0=copy.deepcopy(D); fez=[]
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        assert any(t["nf"]=="89" and t["v"]==-6069.0 for t in D["entities"]["topazio"]["tx"]["10"]["Lavanderia"])
        bic=sum(t["v"] for m in m26 for l in D["entities"]["amana"]["tx"][m].values() for t in l if t["v"] in(-1232.97,-1232.98)); assert abs(bic+7397.83)<.005,bic
        for M,cat,nf,dd,v,eb in SAI:
            for e in("topazio","consol"):
                E=D["entities"][e]; X=E["tx"][M]; fora=[t for t in X.get(cat,[]) if t["nf"]==nf and t["d"]==dd and t["v"]==-v]
                if not fora: continue
                assert len(fora)==1; X[cat].remove(fora[0]); soma_cat(E,cat,v); t,g,c=folha(E,cat); l=E["dre"][M][t][g][c]; no=next(x for x in l if x["cat"]==cat)
                assert abs(no["v"]-sum(x["v"] for x in X[cat]))<.006
                if not X[cat]:      # linha que zerou some da arvore e da lista
                    del X[cat]; l.remove(no)
                    if not l: del E["dre"][M][t][g][c]
                ordena(E["dre"][M]); E["dre_result"][M]=tot(E["dre"][M]); r=D["resumo"][e][M]
                D["resumo"][e][M],E["comp"][M]=kpis(E["dre"][M],r.get("oc"),r.get("adr")); fez.append((e,M,v,eb))
        if not fez: print(arq,"ja aplicado"); continue
        for e in("topazio","consol"):
            E=D["entities"][e]
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); D["resumo"][e][T],E["comp"][T]=kpis(arv,old.get("oc"),old.get("adr"))
        # prova: so muda o que foi pedido
        for e in D["entities"]:
            for k in D["entities"][e]:
                if k not in("dre","tx","dre_result","comp") or e=="amana": assert D["entities"][e][k]==D0["entities"][e][k],(e,k)
            for m,x in D0["resumo"][e].items():
                y=D["resumo"][e][m]; f=[z for z in fez if z[0]==e and (z[1]==m or m in("T","TT"))]
                if not f: assert x==y,(e,m); continue
                dr,de=sum(z[2] for z in f),sum(z[3] for z in f)
                assert abs(y["res"]-x["res"]-dr)<.011 and abs(y["ebitda"]-x["ebitda"]-de)<.011 and abs(D["entities"][e]["dre_result"][m]-y["res"])<.011,(e,m)
                print(arq,e,m,"EBITDA",x["ebitda"],"->",y["ebitda"],"| resultado",x["res"],"->",y["res"])
        for k in D:
            if k not in("entities","resumo"): assert D[k]==D0[k],k
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]); print("gravado",arq)
