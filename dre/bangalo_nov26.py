# -*- coding: utf-8 -*-
"""30/12/2026 (Tiago: "Estes itens sao investimento do bangalo. Precisa colocar dentro"; ok do Joao). Amana, Topazio e consolidado.
   DRE nov/26: Moveis 2.935,00 + Maquinas 2.915,00 + Material Obras 3.800,00 + Material de construcao 1.691,20 + cartao 7.579,83
   = 18.921,03 passam para Investimento Bangalo. Ficam na linha do cartao as sandalias (664,00, fardamento) e o forno da cozinha (502,35).
   Caixa nov e dez: os mesmos titulos ja pagos em linha propria. So muda a linha: EBITDA, resultado e saldo iguais.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/bangalo_nov26.py"""
import os,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"tiago_24_12_2026.py"),encoding="utf-8").read().split('if __name__=="__main__":')[0])
BG="Investimento Bangalô"; CO="Material de construção"; MA_="Máquinas e Equipamentos"; MO="Móveis e Utensílios"; OB="Material Obras Investimento"
FICA=("sandálias da Topázio","forno elétrico")
SAI={"amana":[(MO,2935.00),(MA_,2915.00),(CO,1691.20),(INV,7579.83)],"topazio":[(OB,3800.00)]}; SAI["consol"]=SAI["amana"]+SAI["topazio"]
CX={"11":[(MO,2935.00,"ARMENIA"),(CO,169.50,"MAFEMA")],"12":[(MA_,821.68,"Loja das Bombas"),(CO,1521.70,"ALEM MAR CONSTRUCOES")]}
fica=lambda t:any(w in t["p"] for w in FICA)
def confere(X,A):
    for gs in A.values():
        for cs in gs.values():
            for l in cs.values():
                for x in l:
                    if x["cat"] in(BG,CO,MA_,MO,OB,INV): assert abs(x["v"]-sum(t["v"] for t in X[x["cat"]]))<.006,x
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if OB not in D["entities"]["topazio"]["tx"][M]: print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("amana","topazio","consol"):
            E=D["entities"][e]; X=E["tx"][M]; A=E["dre"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            for de,v in SAI[e]: leva(X,de,BG,v,lambda t:not(de==INV and fica(t))); soma(A,de,v); soma(A,BG,-v)
            confere(X,A); ordena(A); assert abs(tot(A)-r0)<.006; E["dre_result"][M]=tot(A)
            r,c=kpis(A,antes.get("oc"),antes.get("adr")); assert abs(r["ebitda"]-antes["ebitda"])<.006 and abs(r["res"]-antes["res"])<.006
            D["resumo"][e][M]=r; E["comp"][M]=c; print(arq,e,"bangalo",R2(sum(t["v"] for t in X[BG])),"cartao",R2(sum(t["v"] for t in X.get(INV,[]))),"EBITDA",r["ebitda"],"resultado",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; assert abs(tot(arv)-E["dre_result"][T])<.02
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv)
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); assert abs(rt["ebitda"]-old["ebitda"])<.02; D["resumo"][e][T]=rt; E["comp"][T]=ct
            if e=="topazio": continue
            sd=lambda n: R2(sum(x["total"] for q in("receitas","despesas") for x in n[q].values()))
            for m,L_ in CX.items():
                N=E["dfc"][m]; s0=sd(N)
                for de,v,quem in L_: leva(E["txp"][m],de,BG,v,lambda t:t["p"].startswith(quem)); soma_dfc(N,de,v); soma_dfc(N,BG,-v,"2.7 Investimentos")
                assert abs(sd(N)-s0)<.011
                print("    caixa",m,BG,N["despesas"]["2.7 Investimentos"]["cats"][BG]["total"])
            for T,ms in(("T",[str(x) for x in D["months"]]),("TT",[str(x) for x in D["months_25"]+D["months"]])):
                old=E["dfc"][T]; o,tx=soma_meses(E,ms); o["contas"]=old["contas"]
                assert abs(o["resultado"]-old["resultado"])<.02 and abs(o["acumulado"]-old["acumulado"])<.02,(e,T); E["dfc"][T]=o; E["txp"][T]=tx
        s=s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
