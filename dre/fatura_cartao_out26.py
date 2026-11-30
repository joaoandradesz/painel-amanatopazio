# -*- coding: utf-8 -*-
"""Fatura Bradesco de out/26 da Amana dividida em Despesas e Investimento (Tiago e Joao, 30/11/2026).
   O titulo 5308283257 (R$ 17.386,33 = Renato 5.821,73 + Marcela 11.564,60, comp 10) estava inteiro
   em "Investimento Diversos". Linha a linha (planilha Ajustes_Tiago_30-11-2026_Cartao_George_3LM.xlsx):
     Fatura do cartao - Despesas      7.800,71  (Despesas Administrativas, acima do EBITDA)
     Fatura do cartao - Investimento  4.757,24  (Investimentos)
     a classificar                    3.052,65  (fica em Investimento Diversos ate a Karine responder)
     ja no DRE de ago/set             1.775,73  (7 parcelas lancadas uma a uma e publicadas; ficam la, Joao 30/11)
   Sai tambem do DRE de outubro o que a fatura ja contem: 12 itens lancados um a um (6.087,42;
   3.602,21 de despesa e 2.485,21 de investimento), inclusive os presos a NF-e no Omie.
   Joao, 30/11: nao excluir e nao dobrar -- o que ja esta em ago/set fica la e sai da fatura.
   EBITDA out/26 da Amana: -7.800,71 + 3.602,21 = -4.198,50.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 fatura_cartao_out26.py"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"publica_set.py")
g={"__file__":_p}; exec(open(_p,encoding="utf-8").read().rsplit("\nmain()",1)[0],g)
kpis,soma_em,ordena,cats_do_mes,carrega,R2=g["kpis"],g["soma_em"],g["ordena"],g["cats_do_mes"],g["carrega"],g["R2"]
PAINEL=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
M="10"; DESP="Fatura do cartão – Despesas"; INV="Fatura do cartão – Investimento"; DIV="Investimento Diversos"
NO_DESP=("2. Despesas","11. Fixas","03. Despesas Administrativas"); NO_INV=("3. Investimentos","01. Investimentos","01. Ativos")
# (categoria no painel, data, valor, trecho do favorecido): itens que a fatura ja contem
DUP=[("Material de consumo","05/10",25.50,"J F GOMES"),("Material de consumo","20/10",446.16,"MAGAL"),
     ("Material de consumo","21/10",68.99,"FORTCLUB"),("Material de consumo","22/10",61.56,"ATACADAO"),
     ("Tráfego pago","14/10",1500.00,"FACEBOOK"),("Tráfego pago","27/10",1500.00,"FACEBOOK"),
     ("Investimento Bangalô","21/10",206.97,"FORTCLUB"),("Investimento Bangalô","21/10",68.99,"FORTCLUB"),
     ("Máquinas e Equipamentos","22/10",1058.21,"FREI GALVAO"),("Máquinas e Equipamentos","22/10",295.64,"HELOIZA"),
     ("Máquinas e Equipamentos","23/10",706.99,"AMORIM"),
     ("Investimento Bangalô","28/10",148.41,"COPA")]  # NF 32115, presa a NF-e no Omie (Joao, 30/11)
D_,I_,A_,X_="D","I","A","X"  # X: parcela ja no DRE de ago/set publicado, fica fora para nao dobrar
L=[("R","05/08","REFRISOL 3/12 forno elétrico",502.35,I_),("R","17/08","Mercado Livre 3/3 Sakaue manutenção",166.67,X_),
 ("R","17/08","Mercado Livre 3/3 Sergio móveis",82.43,X_),("R","17/08","Mercado Livre 3/3 frete",35.24,D_),
 ("R","17/08","Mercado Livre 3/3 gerador de ozônio",963.33,X_),("R","31/08","MP*HAOMA 2/3 chocolate revenda",249.90,D_),
 ("R","04/09","Mercado Livre 2/2 Loja de Resistências",118.15,X_),("R","04/09","Mercado Livre 2/2 CEL SHOP",206.64,X_),
 ("R","04/09","JIM.COM ALFERR 2/5 dentista (adiantamento)",360.00,D_),("R","11/09","Mercado Livre 2/2 VM Peças",123.99,X_),
 ("R","15/09","Mercado Livre 2/2 Delta EPI",114.52,X_),("R","15/09","Mercado Livre 2/2",293.40,A_),("R","29/09","MP*JTS",84.00,A_),
 ("R","29/09","Vila Bela (gás)",270.00,D_),("R","30/09","Alpha e Omega",75.00,D_),("R","30/09","Supermercado Alem Mar",158.16,D_),
 ("R","30/09","Vila Bela",114.07,D_),("R","02/10","Quitanda do Naldo",67.92,D_),("R","02/10","Mercado Livre",229.66,A_),
 ("R","05/10","Mercadinho Boldró",30.00,D_),("R","06/10","Quitanda do Naldo",42.00,D_),("R","06/10","J Gomes de Sena",24.00,A_),
 ("R","09/10","Josinaldo de A. Danta",91.00,A_),("R","13/10","Naldo da Horta",148.00,D_),("R","13/10","Mercado das Frutas",169.87,D_),
 ("R","14/10","Mercado Livre (estorno)",-29.90,A_),("R","14/10","Vila Bela (gás)",270.00,D_),("R","14/10","Naldo da Horta",199.08,D_),
 ("R","14/10","MP*JTS",84.00,A_),("R","18/10","Naldo da Horta",80.25,D_),("R","24/10","Starlink",498.00,D_),
 ("M","20/06","Mercado Livre 5/10 máquina de lavar",230.79,I_),("M","08/09","Mercado Livre 2/3 notebook",1538.89,I_),
 ("M","30/09","Facebook",1500.00,D_),("M","05/10","J F Gomes Panificação",25.50,D_),("M","14/10","Facebook",1500.00,D_),
 ("M","20/10","Mercado Livre Magal fechaduras",446.16,D_),("M","21/10","Mercado Livre FortClub kit espuma",275.96,I_),
 ("M","22/10","Eletroamorim compressor",706.99,I_),("M","22/10","Atacadão",61.56,D_),("M","22/10","Mercado Livre (NF Frei Galvão + Heloiza)",1353.85,I_),
 ("M","22/10","Diviplus 1/6",1376.30,A_),("M","27/10","Mercado Livre",69.95,A_),("M","27/10","Mercado Livre",386.56,A_),
 ("M","27/10","Mercado Livre Copa e Cia",148.41,I_),("M","27/10","Facebook",1500.00,D_),("M","27/10","Mercado Livre CHAPIRES",443.68,A_)]
NOME={"R":"Bradesco Renato","M":"Bradesco Marcela"}
def linhas(k): return [{"d":d,"p":NOME[c]+" · "+h,"nf":"","v":-R2(v),"b":""} for c,d,h,v,x in L if x==k]
tot_=lambda k: R2(sum(v for c,d,h,v,x in L if x==k))
assert R2(tot_(D_)+tot_(I_)+tot_(A_)+tot_(X_))==17386.33 and tot_(D_)==7800.71 and tot_(I_)==4757.24 and tot_(A_)==3052.65 and tot_(X_)==1775.73
def tot(A): return R2(sum(x["v"] for t,gs in A.items() for gg,cos in gs.items() for co,l in cos.items() for x in l))
def no(A,path): return A.setdefault(path[0],{}).setdefault(path[1],{}).setdefault(path[2],[])
def soma_cat(A,cat,dv):
    for t_,gs in A.items():
        for g_,cos in gs.items():
            for co,it in cos.items():
                for x in it:
                    if x["cat"]==cat: x["v"]=R2(x["v"]+dv); return True
    return False
for arq in ("index.html","socios.html"):
    s,a,b,D=carrega(PAINEL+arq); mexeu=[]
    for e in ("amana","consol"):
        E=D["entities"][e]; A=E["dre"][M]; X=E["tx"][M]
        if DESP in X: continue
        for cat,d,v,p in DUP:
            l=X.get(cat,[]); i=next((k for k,t in enumerate(l) if t["d"]==d and abs(t["v"]+v)<0.005 and p in (t.get("p") or "").upper()),None)
            assert i is not None,(e,cat,d,v,p)
            l.pop(i); assert soma_cat(A,cat,v),(e,cat)
        l=X[DIV]; i=next(k for k,t in enumerate(l) if abs(t["v"]+17386.33)<0.005); l.pop(i)
        l.extend(linhas(A_)); assert soma_cat(A,DIV,17386.33-tot_(A_))
        no(A,NO_DESP).append({"cat":DESP,"v":-tot_(D_)}); X[DESP]=linhas(D_)
        no(A,NO_INV).append({"cat":INV,"v":-tot_(I_)}); X[INV]=linhas(I_)
        for t_,gs in A.items():
            for g_,cos in gs.items():
                for co in list(cos): cos[co]=[x for x in cos[co] if abs(x["v"])>0.004 or x["cat"] in X and X[x["cat"]]]
        antes=dict(D["resumo"][e][M]); E["dre_result"][M]=tot(A)
        r,c=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c; mexeu.append((e,antes,r))
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for T,meses in (("T",m26),("TT",m26+m25)):
            arv={}; txa={}
            for m in meses:
                Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                for cat in cats_do_mes(Am):
                    if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
            ordena(arv); E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv)
            old=D["resumo"][e].get(T) or {}; rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct
        ordena(A)
    for e,antes,r in mexeu: print(arq,e,"ebitda",antes["ebitda"],"->",r["ebitda"],"| res",antes["res"],"->",r["res"])
    if os.environ.get("GRAVA") and mexeu: open(PAINEL+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:])
