# -*- coding: utf-8 -*-
"""29/12/2026 (Joao: "Pode lançar a lavanderia em novembro e publicar"). Topazio e consolidado, nov/26: entra a lavanderia do mes, 6.840,29
   (titulo 3148651632 do Omie, pago em 14/12, nota pendente). O servico de cada mes e pago no mes seguinte. No Omie a data segue 14/12:
   no fechamento de dezembro este titulo NAO entra na DRE. Caixa nao muda. Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/lavanderia_nov26.py"""
import os,sys,json,copy
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"csc_29_12_nov26.py"),encoding="utf-8").read().split('\nif __name__=="__main__":')[0])
M="11"; CAT="Lavanderia"; V=6840.29
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq); D0=copy.deepcopy(D)
        if D["entities"]["topazio"]["tx"][M].get(CAT): print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("topazio","consol"):
            E=D["entities"][e]; pg=[t for t in E["txp"]["12"][CAT] if t["v"]==-V]; assert len(pg)==1 and not E["tx"][M].get(CAT)
            assert not any(t["v"]==-V for m in m26 for t in E["tx"].get(m,{}).get(CAT,[]))
            E["tx"][M][CAT]=[{"d":"30/11","p":"ATLANTIC LAUNDRY NORONHA LTDA · serviço de novembro, pago em 14/12, nota pendente","nf":"","v":-V,"b":"","c":pg[0]["c"],"o":pg[0]["o"]}]
            soma_cat(E,CAT,-V)
            for T,ms in((M,None),("T",m26),("TT",m26+m25)):
                if ms:
                    arv={}; txa={}
                    for m in ms:
                        Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                        for cat in cats_do_mes(Am):
                            if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                    E["dre"][T]=arv; E["tx"][T]=txa
                ordena(E["dre"][T]); old=D["resumo"][e][T]; E["dre_result"][T]=tot(E["dre"][T])
                D["resumo"][e][T],E["comp"][T]=kpis(E["dre"][T],old.get("oc"),old.get("adr"))
        for e in D["entities"]:
            for k in D["entities"][e]:
                if k not in("dre","tx","dre_result","comp") or e=="amana": assert D["entities"][e][k]==D0["entities"][e][k],(e,k)
            for m,x in D0["resumo"][e].items():
                y=D["resumo"][e][m]
                if e=="amana" or m not in(M,"T","TT"): assert x==y,(e,m); continue
                assert abs(y["res"]-x["res"]+V)<.011 and abs(y["ebitda"]-x["ebitda"]+V)<.011 and abs(D["entities"][e]["dre_result"][m]-y["res"])<.011,(e,m)
                print(arq,e,m,"EBITDA",x["ebitda"],"->",y["ebitda"],"| resultado",x["res"],"->",y["res"])
        for k in D:
            if k not in("entities","resumo"): assert D[k]==D0[k],k
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]); print("gravado",arq)
