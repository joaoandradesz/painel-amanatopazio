# -*- coding: utf-8 -*-
"""30/12/2026 (Joao: "Pode lancar as compras do Bradesco no Omie, decoracao e despesa"). nov/26, Amana e consolidado.
   As compras do cartao Bradesco que estavam "a identificar" foram classificadas pelo CSC e ja estao no Omie:
   Deckcasa 860,09 e o estorno de 111,11 = investimento (bangalo); o resto = despesa. So o Pro Farmer (5,75) segue sem identificacao.
   EBITDA +748,98; resultado apos investimentos igual. O caixa nao muda.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/fatura_bradesco_nov26_classificada.py"""
import os,sys,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"tiago_24_12_2026.py"),encoding="utf-8").read().split('if __name__=="__main__":')[0])
M="11"; ORIG="Fatura de cartão de crédito"; DESP="Fatura do cartão – Despesas"; INV="Fatura do cartão – Investimento"
B=" · a identificar"
# (texto na tela, valor na tela) -> (categoria, texto novo)
T_=[("MP*LINUS",-664.0,DESP,"Linus · sandálias da Topázio (fardamento)"),
 ("Mercado Livre",-476.93,DESP,"Mercado Livre · copos e frigideiras"),
 ("Mercado Livre Deckcasa",-860.09,INV,"Mercado Livre Deckcasa · material do bangalô"),
 ("Mercado Livre Deckcasa (estorno)",111.11,INV,"Mercado Livre Deckcasa · material do bangalô (estorno)"),
 ("Comercial São Fel 1/2",-32.0,DESP,"Comercial São Fel 1/2 · decoração de Natal"),
 ("GuidanWu 1/2",-66.68,DESP,"GuidanWu 1/2 · decoração de Natal"),
 ("Fortune Comércio 1/2",-103.4,DESP,"Fortune Comércio 1/2 · decoração de Natal"),
 ("Remag Whatsap",-396.0,DESP,"Remag · caixas de madeira (brinde de Natal)"),
 ("Mercado Livre (estorno)",98.0,DESP,"Mercado Livre (estorno)"),
 ("Mercado Livre (estorno)",35.89,DESP,"Mercado Livre (estorno)")]
VELHA="R$ 2.359,85 de compras do cartão Bradesco e R$ 2.378,12 do Santander ainda em classificação"
NOVA="R$ 2.378,12 de compras do cartão Santander e R$ 5,75 do Bradesco ainda em classificação"
dia=lambda x:x["d"][3:]+x["d"][:2]
def soma(A,cat,v):
    x=[x for gs in A.values() for cs in gs.values() for l in cs.values() for x in l if x["cat"]==cat]; assert len(x)==1,cat; x[0]["v"]=R2(x[0]["v"]+v)
assert R2(sum(v for _,v,c,_n in T_ if c==INV))==-748.98 and R2(sum(v for _,v,_c,_n in T_))==-2354.10
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if not any("MP*LINUS"+B in t["p"] for t in D["entities"]["amana"]["tx"][M][ORIG]): print(arq,"ja aplicado"); continue
        assert s.count(VELHA)==1
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("amana","consol"):
            E=D["entities"][e]; X=E["tx"][M]; A=E["dre"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            for de,v,cat,novo in T_:
                l=[t for t in X[ORIG] if t["p"].startswith("Bradesco") and t["p"].endswith(" · "+de+B) and abs(t["v"]-v)<.005]; assert len(l)==1,(e,de,v,len(l))
                t=l[0]; X[ORIG].remove(t); t["p"]=t["p"].replace(de+B,novo); X[cat].append(t); soma(A,ORIG,-v); soma(A,cat,v)
            for c in(DESP,INV): X[c].sort(key=dia)
            for c in(ORIG,DESP,INV):
                x=next(x for gs in A.values() for cs in gs.values() for l in cs.values() for x in l if x["cat"]==c); assert abs(x["v"]-sum(t["v"] for t in X[c]))<.006,(e,c)
            ordena(A); E["dre_result"][M]=tot(A); assert abs(tot(A)-r0)<.006
            r,c=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c
            assert abs(r["ebitda"]-antes["ebitda"]-748.98)<.006 and abs(r["res"]-antes["res"])<.006
            print(arq,e,"EBITDA",antes["ebitda"],"->",r["ebitda"],"| resultado",antes["res"],"->",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; r1=E["dre_result"][T]
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); assert abs(r1-tot(arv))<.02
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; assert abs(rt["ebitda"]-old["ebitda"]-748.98)<.02
                print("   ",T,"EBITDA",old["ebitda"],"->",rt["ebitda"],"| resultado",rt["res"])
        s=(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]).replace(VELHA,NOVA)
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
