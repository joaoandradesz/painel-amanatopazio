# -*- coding: utf-8 -*-
"""Fatura Bradesco de nov/26 da Amana aberta item a item (pedido do Tiago, 23/12/2026).
   Titulo 5308283260 lancado por 15.068,82. As tres faturas anexadas somam 14.259,52:
   Marcela 14.630,54 + geral 33,63 - Renato 404,65 (saldo CREDOR; foi somado em vez de abatido).
   Produto identificado pela NF-e recebida no Omie (parcela x quantidade = valor da nota).
     Fatura do cartao - Despesas       2.579,23
     Fatura do cartao - Investimento   1.880,57
     a identificar                     2.359,85  (fica em "Fatura de cartao de credito")
     ja no DRE de jun/set/out          7.439,87  (sai da fatura para nao dobrar; regra de 30/11)
   A fatura Santander (17.072,58) nao tem documento: fica como esta.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 fatura_cartao_nov26.py"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"publica_set.py")
g={"__file__":_p}; exec(open(_p,encoding="utf-8").read().rsplit("\nmain()",1)[0],g)
kpis,soma_em,ordena,cats_do_mes,carrega,R2=g["kpis"],g["soma_em"],g["ordena"],g["cats_do_mes"],g["carrega"],g["R2"]
PAINEL=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
M="11"; ORIG="Fatura de cartão de crédito"; DESP="Fatura do cartão – Despesas"; INV="Fatura do cartão – Investimento"
NO_DESP=("2. Despesas","11. Fixas","03. Despesas Administrativas"); NO_INV=("3. Investimentos","01. Investimentos","01. Ativos")
L=[("M","20/06","Mercado Livre 6/10 máquina de lavar",230.79,"X"),("M","08/09","Mercado Livre 3/3 notebook",1538.89,"X"),
 ("M","28/10","Bambu Fabrício 1/2",5400.00,"X"),("M","29/10","Mercado Livre resistência do boiler",270.19,"X"),
 ("M","21/10","Mercado Livre kit espuma (estorno)",-275.96,"I"),("M","22/10","Diviplus 2/6 drywall",1376.26,"I"),
 ("M","09/11","Mercado Livre luminárias de jardim",200.00,"I"),("M","16/11","Mercado Livre 1/10 geladeira",249.69,"I"),
 ("M","18/11","Ferreira Costa 1/10 sofá",401.92,"I"),("M","18/11","Ferreira Costa conexões hidráulicas",185.77,"I"),
 ("M","25/11","Frigelar 1/8 ar-condicionado",403.47,"I"),
 ("M","28/10","Atacadão",80.95,"D"),("M","05/11","Facebook",1500.00,"D"),("M","24/11","Pandurata mini chocottone",580.58,"D"),
 ("M","03/11","MP*LINUS",664.00,"A"),("M","11/11","Mercado Livre",476.93,"A"),("M","19/11","Mercado Livre Deckcasa",860.09,"A"),
 ("M","25/11","Mercado Livre Deckcasa (estorno)",-111.11,"A"),("M","21/11","Comercial São Fel 1/2",32.00,"A"),
 ("M","21/11","GuidanWu 1/2",66.68,"A"),("M","21/11","Fortune Comércio 1/2",103.40,"A"),("M","24/11","Remag Whatsap",396.00,"A"),
 ("R","05/08","REFRISOL 4/12 forno elétrico",502.35,"I"),("R","31/10","Mercado Livre jogo de travessa (estorno)",-1017.04,"I"),
 ("R","16/11","Mercado Livre porta-retrato (estorno)",-61.00,"I"),("R","16/11","Mercado Livre interruptor (estorno)",-84.89,"I"),
 ("R","31/08","MP*HAOMA 3/3 chocolate revenda",249.90,"D"),("R","04/09","JIM.COM ALFERR 3/5 dentista (adiantamento)",360.00,"D"),
 ("R","07/11","Curso de IA 1/12",41.46,"D"),("R","16/11","Mercado Livre kit de tomada (estorno)",-79.80,"D"),
 ("R","16/11","Mercado Livre bomba costal (estorno)",-187.49,"D"),
 ("R","05/11","Pro Farmer",5.75,"A"),("R","12/11","Mercado Livre (estorno)",-98.00,"A"),("R","12/11","Mercado Livre (estorno)",-35.89,"A"),
 ("G","06/11","IOF e encargos",33.63,"D")]
NOME={"R":"Bradesco Renato","M":"Bradesco Marcela","G":"Bradesco geral"}
def linhas(k): return [{"d":d,"p":NOME[c]+" · "+h+(" · a identificar" if k=="A" else ""),"nf":"","v":-R2(v),"b":""} for c,d,h,v,x in L if x==k]
tot_=lambda k: R2(sum(v for c,d,h,v,x in L if x==k))
for c,v in (("M",14630.54),("R",-404.65),("G",33.63)): assert R2(sum(x[3] for x in L if x[0]==c))==v,c
assert (tot_("D"),tot_("I"),tot_("A"),tot_("X"))==(2579.23,1880.57,2359.85,7439.87)
def tot(A): return R2(sum(x["v"] for t,gs in A.items() for gg,cos in gs.items() for co,l in cos.items() for x in l))
def no(A,path): return A.setdefault(path[0],{}).setdefault(path[1],{}).setdefault(path[2],[])
def soma_cat(A,cat,dv):
    for gs in A.values():
        for cos in gs.values():
            for it in cos.values():
                for x in it:
                    if x["cat"]==cat: x["v"]=R2(x["v"]+dv); return True
    return False
for arq in ("index.html","socios.html"):
    s,a,b,D=carrega(PAINEL+arq); mexeu=[]
    for e in ("amana","consol"):
        E=D["entities"][e]; A=E["dre"][M]; X=E["tx"][M]
        if DESP in X: continue
        l=X[ORIG]; i=next(k for k,t in enumerate(l) if abs(t["v"]+15068.82)<0.005); l.pop(i)
        l.extend(linhas("A")); assert soma_cat(A,ORIG,15068.82-tot_("A"))
        no(A,NO_DESP).append({"cat":DESP,"v":-tot_("D")}); X[DESP]=linhas("D")
        no(A,NO_INV).append({"cat":INV,"v":-tot_("I")}); X[INV]=linhas("I")
        antes=dict(D["resumo"][e][M]); E["dre_result"][M]=tot(A); ordena(A)
        r,c=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c; mexeu.append((e,antes,r))
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for T,meses in (("T",m26),("TT",m26+m25)):
            arv={}; txa={}
            for m in meses:
                Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                for cat in cats_do_mes(Am):
                    if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
            ordena(arv); old=D["resumo"][e].get(T) or {}
            if e=="consol" or e=="amana": print("   ",arq,e,T,"ebitda antes",old.get("ebitda"),end=" ")
            E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv)
            rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; print("->",rt["ebitda"])
    for e,antes,r in mexeu: print(arq,e,"ebitda",antes["ebitda"],"->",r["ebitda"],"| res",antes["res"],"->",r["res"])
    if os.environ.get("GRAVA") and mexeu: open(PAINEL+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:])
