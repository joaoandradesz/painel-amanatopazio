# -*- coding: utf-8 -*-
"""Pedidos do Tiago de 24/12/2026 sobre a DRE de nov/26 da Amana:
   1. fatura Santander venc. 15/12 (17.072,58) aberta compra a compra, pelo PDF. Produto do Mercado Livre pela NF-e
      recebida no Omie; carrinhos de 25/11 (1.448,98) e 30/11 (2.188,58) = soma exata das notas do dia.
      Nada dela estava lancado avulso, entao nada sai para nao dobrar. A fatura inteira fica em nov (comp. 11),
      como em outubro, inclusive 1.490,89 comprados de 01 a 06/12.
   2. "Mao de obra extra" (15.700,00, quatro pagamentos) vai para Investimento Bangalo.
   3. Castilho parcela 1/3 (8.720,93) sai de Advocacia para Investimento Diversos.
   2 e 3 mudam DRE e caixa (so de grupo no caixa: saldo igual) e dependem da troca de categoria no Omie.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/tiago_24_12_2026.py"""
import os,sys,json,copy
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ)
os.environ["MES"]="11"; os.environ["DFC"]=os.devnull
g={"__file__":os.path.join(AQ,"publica_set.py")}; exec(open(g["__file__"],encoding="utf-8").read().rsplit("\nmain()",1)[0],g)
h={"__file__":os.path.join(AQ,"refaz_caixa_mes.py")}
exec(open(h["__file__"],encoding="utf-8").read().rsplit("\nmain()",1)[0].replace('json.load(open(os.environ["DFC"]))',"{}"),h)
kpis,soma_em,ordena,cats_do_mes,carrega,R2=(g[k] for k in("kpis","soma_em","ordena","cats_do_mes","carrega","R2")); soma_meses=h["soma_meses"]
P=os.environ.get("PAINEL",os.path.dirname(AQ)).rstrip("/")+"/"; M="11"
ORIG="Fatura de cartão de crédito"; DESP="Fatura do cartão – Despesas"; INV="Fatura do cartão – Investimento"; VAL=17072.58
F,MA="Santander Francisco","Santander Marcela"
L=[(F,"11/11","Jonas Água e Gás · água",28.00,"D"),(F,"11/11","Mercado Livre · calçado Birken Dakota nº 41",94.90,"D"),
 (F,"12/11","Mercado Livre 1/2 · xícaras de chá",621.78,"I"),(F,"13/11","Google Instagram · anúncio",53.90,"D"),
 (F,"16/11","Mercado Livre Gadstore",93.79,"A"),(F,"16/11","Mercado Livre · ventilador de teto",1108.66,"I"),
 (F,"17/11","Mercado Livre · bebida YoPRO",297.80,"D"),(F,"17/11","Mercado Livre · YoPRO e bebida vegetal",259.74,"D"),
 (F,"17/11","Mercado Livre · saco de confeitar",133.02,"D"),(F,"18/11","Mercado Livre · válvula de ralo",73.90,"I"),
 (F,"18/11","Shopping do Papel · material de escritório",130.15,"D"),(F,"19/11","Mercado Livre",43.69,"A"),
 (F,"23/11","Mercado Livre 1/10 · TV 43 e cafeteira",244.80,"I"),(F,"24/11","Seguro do cartão",10.42,"D"),
 (F,"24/11","Mercado Livre · calçado Birken Dakota",146.90,"D"),(F,"24/11","Mercado Livre · 5 lixeiras",179.90,"I"),
 (F,"24/11","Mercado Livre · calçado de cozinha (EPI)",109.90,"D"),
 (F,"25/11","Mercado Livre · 10 kits de lâmpada",451.50,"I"),(F,"25/11","Mercado Livre · frigideira",137.35,"I"),
 (F,"25/11","Mercado Livre · adesivo epóxi",59.90,"I"),(F,"25/11","Mercado Livre · cola PU (12 un.)",196.50,"I"),
 (F,"25/11","Mercado Livre · adaptador de cápsula de café",83.83,"D"),(F,"25/11","Mercado Livre · cloro 10 kg",519.90,"D"),
 (F,"25/11","Mercado Livre",95.77,"A"),
 (F,"30/11","Mercado Livre · cabo elétrico 10 mm, 100 m",1287.49,"I"),(F,"30/11","Mercado Livre · jogo de travessas",292.41,"I"),
 (F,"30/11","Mercado Livre · porta-condimentos",185.18,"I"),(F,"30/11","Mercado Livre · impermeabilizante",143.37,"I"),
 (F,"30/11","Mercado Livre · 2 cuscuzeiras",71.95,"I"),(F,"30/11","Mercado Livre · clarificante de piscina",208.18,"D"),
 (F,"30/11","Mercado Livre 1/6",54.26,"A"),(F,"01/12","Mercado Livre",209.02,"A"),
 (F,"01/12","Google Workspace Topázio",449.90,"D"),(F,"01/12","Mercado Livre · cápsulas de café",204.99,"D"),
 (F,"29/11","Claude · sistema de IA",120.41,"D"),(F,"29/11","IOF da compra no exterior",4.21,"D"),
 (MA,"16/11","InfinitePay Rogério Gomes",82.61,"A"),(MA,"16/11","Vila Bela · combustível ou gás",180.00,"D"),(MA,"16/11","Vila Bela · combustível ou gás",90.00,"D"),
 (MA,"16/11","Starlink · internet",249.00,"D"),(MA,"17/11","Starlink · internet",235.52,"D"),
 (MA,"18/11","GOL · passagem aérea",1331.50,"D"),(MA,"26/11","Azul · passagem aérea",771.20,"D"),(MA,"26/11","GOL · passagem aérea",686.20,"D"),(MA,"27/11","GOL · passagem aérea",451.62,"D"),
 (MA,"18/11","TIM · recarga",55.99,"D"),(MA,"23/11","J Gomes de Sena · táxi",18.00,"D"),(MA,"30/11","Spotify",31.90,"D"),
 (MA,"20/11","Swell Atacadista · limpeza e consumo",181.24,"D"),(MA,"25/11","Swell Atacadista · limpeza e consumo",168.00,"D"),
 (MA,"20/11","Ruan Victor",40.00,"A"),(MA,"23/11","Ruan Victor",84.00,"A"),(MA,"20/11","InfinitePay Geraldo Jaire",95.74,"A"),
 (MA,"21/11","ZP Noronha",84.00,"A"),(MA,"30/11","LM Service",50.53,"A"),(MA,"30/11","InfinitePay Maia Devi",111.52,"A"),(MA,"30/11","InfinitePay Pedroerol 1/3",1333.19,"A")]
def feira(nome,*x): return [(MA,d,nome+" · alimentos",v,"D") for d,v in x]
L+=feira("Mercadinho Boldró",("09/11",18.),("12/11",15.),("15/11",45.),("17/11",34.),("19/11",16.),("03/12",15.),("05/12",37.),("06/12",30.))
L+=feira("Supermercado Alem Mar",("11/11",90.96),("23/11",47.64),("30/11",18.38),("02/12",185.17),("04/12",157.26))
L+=feira("Mar de Frutas",("17/11",43.36),("18/11",86.80),("19/11",145.87),("21/11",200.),("22/11",119.86),("23/11",120.),("28/11",57.41),("01/12",147.28))
L+=feira("Quitanda do Naldo",("20/11",169.49),("21/11",260.67),("25/11",46.))+feira("Mais Fácil Horti",("23/11",145.33),("02/12",55.27))+feira("Barracão de Alimentos",("25/11",26.70))
t_=lambda k: R2(sum(x[3] for x in L if x[4]==k))
assert R2(sum(x[3] for x in L))==VAL and R2(sum(x[3] for x in L if x[0]==MA))==8665.21,(R2(sum(x[3] for x in L)))
def lin(k): return [{"d":d,"p":c+" · "+n+(" · a identificar" if k=="A" else ""),"nf":"","v":-R2(v),"b":""} for c,d,n,v,x in L if x==k]
GD={DESP:("2. Despesas","11. Fixas","03. Despesas Administrativas"),INV:("3. Investimentos","01. Investimentos","01. Ativos"),
    "Investimento Bangalô":("3. Investimentos","01. Investimentos","01. Ativos"),"Investimento Diversos":("3. Investimentos","01. Investimentos","01. Ativos")}
MOVE=[("Mão de obra extra","Investimento Bangalô",15700.00,lambda t:t["p"].split()[0] in("IAGO","CAILANY","NATANAEL","ELIVELTON")),
      ("Advocacia","Investimento Diversos",8720.93,lambda t:t["p"]=="CASTILHO ADVOGADOS")]
def tot(A): return R2(sum(x["v"] for gs in A.values() for cos in gs.values() for l in cos.values() for x in l))
def soma(A,cat,dv):
    for gs in A.values():
        for cos in gs.values():
            for k,it in list(cos.items()):
                for x in it:
                    if x["cat"]==cat:
                        x["v"]=R2(x["v"]+dv)
                        if abs(x["v"])<.005: it.remove(x)
                        if not it: del cos[k]
                        return
    a,b,c=GD[cat]; A.setdefault(a,{}).setdefault(b,{}).setdefault(c,[]).append({"cat":cat,"v":R2(dv)})
def leva(X,de,para,val,f):
    sai=[t for t in X[de] if f(t)]; assert R2(sum(t["v"] for t in sai))==-val,(de,sai)
    X[de]=[t for t in X[de] if not f(t)]
    if not X[de]: del X[de]
    X.setdefault(para,[]).extend(sai); X[para].sort(key=lambda t:t["d"][3:]+t["d"][:2])
def soma_dfc(N,cat,dv,gr=None):
    for sec in("receitas","despesas"):
        for G in list(N[sec]):
            no=N[sec][G]
            if (gr is None and cat in no["cats"]) or G==gr:
                c=no["cats"].setdefault(cat,{"total":0.0}); c["total"]=R2(c["total"]+dv); no["total"]=R2(no["total"]+dv)
                if abs(c["total"])<.005: del no["cats"][cat]
                if not no["cats"]: del N[sec][G]
                return
    raise SystemExit("sem grupo "+cat)
AV0="falta abrir por gasto a fatura do cartão Santander (R$ 17.072,58, em linha única) e identificar R$ 2.359,85 de compras do cartão Bradesco;"
AV1="falta identificar R$ 2.359,85 de compras do cartão Bradesco e R$ 2.378,12 do Santander;"
if __name__=="__main__":
    print("fatura:",{k:t_(k) for k in "DIA"})
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if not any(abs(t["v"]+VAL)<.005 for t in D["entities"]["amana"]["tx"][M][ORIG]): print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("amana","consol"):
            E=D["entities"][e]; A=E["dre"][M]; X=E["tx"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            l=X[ORIG]; l.pop(next(i for i,t in enumerate(l) if abs(t["v"]+VAL)<.005)); l.extend(lin("A"))
            X[DESP].extend(lin("D")); X[INV].extend(lin("I"))
            soma(A,ORIG,VAL-t_("A")); soma(A,DESP,-t_("D")); soma(A,INV,-t_("I"))
            for de,para,v,f in MOVE: leva(X,de,para,v,f); soma(A,de,v); soma(A,para,-v)
            ordena(A); E["dre_result"][M]=tot(A); assert E["dre_result"][M]==r0,(e,r0,E["dre_result"][M])
            r,c=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c
            print(arq,e,"EBITDA",antes["ebitda"],"->",r["ebitda"],"| resultado",antes["res"],"->",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}
                E["dre"][T]=arv; E["tx"][T]=txa; assert abs(tot(arv)-E["dre_result"][T])<.02,(e,T); E["dre_result"][T]=tot(arv)
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; print("     ",T,"EBITDA",old.get("ebitda"),"->",rt["ebitda"])
            N=E["dfc"][M]; ac=N["acumulado"]
            for de,para,v,f in MOVE: leva(E["txp"][M],de,para,v,f); soma_dfc(N,de,v); soma_dfc(N,para,-v,"2.7 Investimentos")
            sd=lambda n: R2(sum(x["total"] for q in("receitas","despesas") for x in n[q].values()))
            assert abs(sd(N)-N["resultado"])<.011 and N["acumulado"]==ac
            for T,ms in(("T",[str(x) for x in D["months"]]),("TT",[str(x) for x in D["months_25"]+D["months"]])):
                old=E["dfc"][T]; o,tx=soma_meses(E,ms); o["contas"]=old["contas"]
                assert abs(o["resultado"]-old["resultado"])<.02 and abs(o["acumulado"]-old["acumulado"])<.02,(e,T); E["dfc"][T]=o; E["txp"][T]=tx
        s=s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]; assert s.count(AV0)==1; s=s.replace(AV0,AV1)
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
