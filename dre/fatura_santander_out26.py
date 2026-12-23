# -*- coding: utf-8 -*-
"""Fatura Santander comp. 10/26 da Amana (vencimento 15/11, titulo 5320073042) aberta item a item (Joao, 23/12/2026).
   Estava inteira (3.383,68) em "Investimento Diversos". Linha a linha, pelo PDF da fatura:
     Fatura do cartao - Despesas       1.078,64  (feira e mercado 1.074,54 + 4,10 do Claude, titulo lancado por 113,01)
     a identificar (MP*DEPOSITO1804)     375,00  (fica em "Investimento Diversos", regra de 30/11)
     ja no DRE item a item             1.930,04  (788,84 em out + 1.141,20 em nov; sai da fatura para nao dobrar)
   EBITDA out/26 da Amana: -1.078,64. Resultado: +1.930,04. O caixa nao muda.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 fatura_santander_out26.py"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"publica_set.py")
g={"__file__":_p}; exec(open(_p,encoding="utf-8").read().rsplit("\nmain()",1)[0],g)
kpis,soma_em,ordena,cats_do_mes,carrega,R2=g["kpis"],g["soma_em"],g["ordena"],g["cats_do_mes"],g["carrega"],g["R2"]
PAINEL=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
M="10"; ORIG="Investimento Diversos"; DESP="Fatura do cartão – Despesas"; VAL=3383.68
L=[("F","13/10","Google Instagram",53.90,"X"),("F","26/10","Seguro do cartão",10.42,"X"),("F","01/11","Google Workspace",449.90,"X"),
 ("F","04/11","Recarga",30.00,"X"),("F","04/11","Recarga",30.00,"X"),("F","05/11","Mercado Livre clarificante de piscina",230.84,"X"),
 ("F","09/11","Anuidade",17.63,"X"),("F","29/10","Claude",113.01,"X"),("F","29/10","Claude (diferença do lançamento)",4.10,"D"),
 ("F","29/10","IOF",4.10,"X"),("M","16/10","Starlink",164.00,"X"),("M","17/10","Starlink",235.52,"X"),("M","18/10","Recarga",55.99,"X"),
 ("M","22/10","Naldo da Horta",120.00,"X"),("M","22/10","Mercadinho Boldró",30.00,"D"),("M","26/10","Mar de Frutas",25.84,"D"),
 ("M","26/10","Mercadinho Boldró",30.00,"D"),("M","27/10","Naldo da Horta",106.24,"D"),("M","27/10","Supermercado Alem Mar",78.48,"D"),
 ("M","28/10","Naldo da Horta",100.66,"D"),("M","29/10","Naldo da Horta",100.00,"D"),("M","29/10","Naldo da Horta",133.18,"D"),
 ("M","29/10","Quitanda do Naldo",100.00,"D"),("M","29/10","Supermercado Alem Mar",148.54,"D"),("M","30/10","Spotify",31.90,"X"),
 ("M","31/10","Naldo da Horta",203.60,"D"),("M","01/11","Mar de Frutas",89.40,"X"),("M","01/11","Mercadinho Boldró",18.00,"D"),
 ("M","01/11","MP*DEPOSITO1804",375.00,"A"),("M","05/11","Naldo da Horta",185.80,"X"),("M","05/11","Mercadinho Boldró",60.00,"X"),
 ("M","06/11","Mercadinho Boldró",30.00,"X"),("M","09/11","Anuidade",17.63,"X")]
NOME={"F":"Santander Francisco","M":"Santander Marcela"}
def linhas(k): return [{"d":d,"p":NOME[c]+" · "+h+(" · a identificar" if k=="A" else ""),"nf":"","v":-R2(v),"b":""} for c,d,h,v,x in L if x==k]
tot_=lambda k: R2(sum(v for c,d,h,v,x in L if x==k))
assert (tot_("D"),tot_("A"),tot_("X"))==(1078.64,375.00,1930.04) and R2(sum(x[3] for x in L))==VAL
# o que sai da fatura tem de estar mesmo no DRE, linha a linha (recarga, Starlink e anuidade entram como foram lancadas)
JA=[("10",53.90,"GOOGLE"),("10",10.42,"SANTANDER"),("10",113.01,"SANTANDER"),("10",4.10,"SANTANDER"),("10",399.52,"STARLINK"),
 ("10",55.99,"TIM"),("10",120.00,"DANTAS"),("10",31.90,"SPOTIFY"),("11",449.90,"GOOGLE"),("11",60.00,"TIM"),("11",230.84,"PRIMUS"),
 ("11",89.40,"FRUTAS"),("11",185.80,"DANTAS"),("11",60.00,"ALEJANDRA"),("11",30.00,"ALEJANDRA"),("11",17.63,"SANTANDER"),("11",17.63,"SANTANDER")]
assert R2(sum(v for m,v,p in JA))==tot_("X")
def confere_ja(X):
    from collections import Counter
    for (m,v,p),n in Counter(JA).items():
        k=sum(1 for l in X[m].values() for t in l if abs(t["v"]+v)<0.005 and p in (t.get("p") or "").upper())
        assert k>=n,(m,v,p,k)
def tot(A): return R2(sum(x["v"] for t,gs in A.items() for gg,cos in gs.items() for co,l in cos.items() for x in l))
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
        l=X[ORIG]; i=next((k for k,t in enumerate(l) if abs(t["v"]+VAL)<0.005 and t["p"]=="BANCO SANTANDER"),None)
        if i is None: continue
        confere_ja(E["tx"]); l.pop(i)
        l.extend(linhas("A")); assert soma_cat(A,ORIG,VAL-tot_("A"))
        X[DESP].extend(linhas("D")); assert soma_cat(A,DESP,-tot_("D"))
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
