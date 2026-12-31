# -*- coding: utf-8 -*-
"""30/12/2026 (Joao: "tem que seguir a competencia; a forma de pagamento vai ser mensal no DFC"). Amana e consolidado, DRE de ago a nov/26.
   Compra parcelada no cartao entra inteira no mes da nota; a parcela 2/n em diante sai da DRE. O caixa nao muda.
   Valor cheio: soma das parcelas da NF no Omie, ou parcela x quantidade da fatura (chocolate, curso, decoracao).
   Notebook (set) e maquina de lavar (jun) ja estavam inteiros: a parcela de outubro era dobra.
   Ficam pela parcela, sem nota identificada: InfinitePay 1/3 (1.333,19) e Mercado Livre 1/6 (54,26). Dentista (adiantamento, desconta em folha) nao muda.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/cartao_parcelado_cheio.py"""
import os,json,copy
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"tiago_24_12_2026.py"),encoding="utf-8").read().split('if __name__=="__main__":')[0])
BG="Investimento Bangalô"; DV="Investimento Diversos"; MO="Móveis e Utensílios"; FR="Frete Custos Diretos"; UN="Uniforme / Fardamento"; RV="Insumos para revenda"
# (mes, categoria, trecho do nome, valor atual, novo valor, novo nome, (mes, categoria, data) de destino); novo valor 0 = sai
OPS=[("8",RV,"PRANA",249.90,749.70,None,None),("8",FR,"MERCADO LIVRE",35.27,105.78,None,None),
 ("9",MO,"REFRISOL",502.41,6028.26,None,("8",MO,"05/08")),
 ("10",DV,"Mercado Livre 2/2",293.40,293.40,None,("9",UN,"15/09")),
 ("10",DV,"Diviplus 1/6",1376.30,8257.60,"Bradesco Marcela · Diviplus drywall · compra em 6x",("10",BG,"22/10")),
 ("10",BG,"REFRISOL",502.35,0,None,None),("10",INV,"REFRISOL 3/12",502.35,0,None,None),
 ("10",INV,"5/10 máquina de lavar",230.79,0,None,None),("10",INV,"2/3 notebook",1538.89,0,None,None),
 ("10",FR,"MERCADO LIVRE",35.27,0,None,None),("10",DESP,"3/3 frete",35.24,0,None,None),("10",DESP,"HAOMA 2/3",249.90,0,None,None),
 ("11",DESP,"HAOMA 3/3",249.90,0,None,None),("11",INV,"REFRISOL 4/12",502.35,0,None,None),("11",BG,"Diviplus 2/6",1376.26,0,None,None),
 ("11",BG,"1/10 geladeira",249.69,2496.27,"Bradesco Marcela · Mercado Livre geladeira · compra em 10x",None),
 ("11",BG,"1/10 sofá",401.92,4018.39,"Bradesco Marcela · Ferreira Costa sofá · compra em 10x",None),
 ("11",BG,"Frigelar 1/8",403.47,3227.76,"Bradesco Marcela · Frigelar ar-condicionado · compra em 8x",None),
 ("11",BG,"xícaras de chá",621.78,1243.55,"Santander Francisco · Mercado Livre xícaras de chá · compra em 2x",None),
 ("11",BG,"TV 43 e cafeteira",244.80,2448.00,"Santander Francisco · Mercado Livre TV 43 e cafeteira · compra em 10x",None),
 ("11",DESP,"Curso de IA 1/12",41.46,497.52,"Bradesco Renato · Curso de IA · compra em 12x",None),
 ("11",DESP,"São Fel 1/2",32.00,64.00,"Bradesco Marcela · Comercial São Fel · decoração de Natal · compra em 2x",None),
 ("11",DESP,"GuidanWu 1/2",66.68,133.36,"Bradesco Marcela · GuidanWu · decoração de Natal · compra em 2x",None),
 ("11",DESP,"Fortune Comércio 1/2",103.40,206.80,"Bradesco Marcela · Fortune Comércio · decoração de Natal · compra em 2x",None)]
# efeito esperado (EBITDA, resultado) por mes
ESP={"8":(-570.31,-6598.57),"9":(0.,209.01),"10":(320.41,-3493.11),"11":(-408.24,-10041.94)}
NT0="e o fluxo de caixa não separam.';"; NT1="e o fluxo de caixa não separam. <b>Compra parcelada no cartão:</b> entra inteira no mês da nota; as parcelas aparecem mês a mês só no fluxo de caixa.';"
cat_v=lambda A,cat: R2(sum(x["v"] for gs in A.values() for cs in gs.values() for l in cs.values() for x in l if x["cat"]==cat))
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if not any("Diviplus 1/6" in t["p"] for t in D["entities"]["amana"]["tx"]["10"][DV]): print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        cx=json.dumps([[D["entities"][e]["dfc"],D["entities"][e]["txp"]] for e in D["entities"]],sort_keys=True); tz=json.dumps(D["entities"]["topazio"],sort_keys=True)
        for e in("amana","consol"):
            E=D["entities"][e]; T0={m:dict(D["resumo"][e][m]) for m in list(ESP)+["T","TT"]}; toc=set()
            for m in ESP:
                r,_=kpis(copy.deepcopy(E["dre"][m]),T0[m].get("oc"),T0[m].get("adr")); assert abs(r["ebitda"]-T0[m]["ebitda"])<.006 and abs(r["res"]-T0[m]["res"])<.006,(e,m,r,T0[m])
            for m,cat,tr,v0,v1,nome,dest in OPS:
                X=E["tx"][m]; q=[t for t in X[cat] if tr in t["p"] and abs(t["v"]+v0)<.005]; assert len(q)==1,(e,m,cat,tr,len(q)); t=q[0]
                m2,c2=(dest[0],dest[1]) if dest else (m,cat); soma(E["dre"][m],cat,v0); toc|={(m,cat),(m2,c2)}
                if not v1 or dest:
                    X[cat]=[x for x in X[cat] if x is not t]
                    if not X[cat]: del X[cat]
                if v1:
                    t["v"]=-v1
                    if nome: t["p"]=nome
                    if dest: t["d"]=dest[2]; Y=E["tx"][m2].setdefault(c2,[]); Y.append(t); Y.sort(key=lambda k:k["d"][3:]+k["d"][:2])
                    soma(E["dre"][m2],c2,-v1)
            for m,c in toc: assert abs(cat_v(E["dre"][m],c)-sum(t["v"] for t in E["tx"][m].get(c,[])))<.006,(e,m,c)
            for m,(de,dr) in ESP.items():
                A=E["dre"][m]; ordena(A); E["dre_result"][m]=tot(A); r,c=kpis(A,T0[m].get("oc"),T0[m].get("adr"))
                assert abs(r["ebitda"]-T0[m]["ebitda"]-de)<.011 and abs(r["res"]-T0[m]["res"]-dr)<.011,(e,m,r,T0[m]); assert r["rb"]==T0[m]["rb"]
                D["resumo"][e][m]=r; E["comp"][m]=c; print(arq,e,m,"EBITDA",T0[m]["ebitda"],"->",r["ebitda"],"| resultado",T0[m]["res"],"->",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv)
                r,c=kpis(arv,T0[T].get("oc"),T0[T].get("adr")); assert abs(r["ebitda"]-T0[T]["ebitda"]-sum(x[0] for x in ESP.values()))<.03 and abs(r["res"]-T0[T]["res"]-sum(x[1] for x in ESP.values()))<.03,(e,T,r,T0[T])
                D["resumo"][e][T]=r; E["comp"][T]=c; print(arq,e,T,"EBITDA",T0[T]["ebitda"],"->",r["ebitda"],"| resultado",T0[T]["res"],"->",r["res"])
        assert cx==json.dumps([[D["entities"][e]["dfc"],D["entities"][e]["txp"]] for e in D["entities"]],sort_keys=True) and tz==json.dumps(D["entities"]["topazio"],sort_keys=True)
        s=s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]; assert s.count(NT0)==1,arq; s=s.replace(NT0,NT1)
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
