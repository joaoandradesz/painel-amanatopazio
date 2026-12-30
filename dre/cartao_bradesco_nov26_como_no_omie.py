# -*- coding: utf-8 -*-
"""30/12/2026 (Joao: "revisar a categorizacao dos cartoes e liberar o painel atualizado do jeito que o pessoal colocou no Omie").
   nov/26, Amana e consolidado, cartao Bradesco: duas compras passam de despesa para investimento, como a categoria do Omie.
   Frigideiras 397,94 (NF 3566 157,98 + NF 128067 239,96) = Maquinas e Equipamentos; os copos, 78,99, ficam em despesa.
   Linus 664,00 = Uniforme / Fardamento, que no painel e investimento.
   EBITDA +1.061,94; resultado apos investimentos igual. O caixa nao muda.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/cartao_bradesco_nov26_como_no_omie.py"""
import os,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"fatura_bradesco_nov26_classificada.py"),encoding="utf-8").read().split('if __name__=="__main__":\n    for arq')[0])
JUNTO="Mercado Livre · copos e frigideiras"; DELTA=1061.94
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if not any(t["p"].endswith(JUNTO) for t in D["entities"]["amana"]["tx"][M][DESP]): print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("amana","consol"):
            E=D["entities"][e]; X=E["tx"][M]; A=E["dre"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            t,=[t for t in X[DESP] if t["p"].endswith(JUNTO)]; assert t["v"]==-476.93
            t["v"]=-78.99; t["p"]=t["p"].replace(JUNTO,"Mercado Livre · copos")
            f=dict(t); f["v"]=-397.94; f["p"]=t["p"].replace("· copos","· frigideiras"); X[INV].append(f)
            l,=[t for t in X[DESP] if "Linus ·" in t["p"]]; assert l["v"]==-664.0; X[DESP].remove(l); X[INV].append(l)
            soma(A,DESP,DELTA); soma(A,INV,-DELTA)
            for c in(DESP,INV):
                X[c].sort(key=dia)
                x,=[x for gs in A.values() for cs in gs.values() for l in cs.values() for x in l if x["cat"]==c]; assert abs(x["v"]-sum(t["v"] for t in X[c]))<.006,(e,c); print("  ",c,x["v"])
            ordena(A); E["dre_result"][M]=tot(A); assert abs(tot(A)-r0)<.006
            r,c=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c
            assert abs(r["ebitda"]-antes["ebitda"]-DELTA)<.006 and abs(r["res"]-antes["res"])<.006
            print(arq,e,"EBITDA",antes["ebitda"],"->",r["ebitda"],"| resultado",antes["res"],"->",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; r1=E["dre_result"][T]
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); assert abs(r1-tot(arv))<.02
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; assert abs(rt["ebitda"]-old["ebitda"]-DELTA)<.02
                print("   ",T,"EBITDA",old["ebitda"],"->",rt["ebitda"],"| resultado",rt["res"])
        s=s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
