# -*- coding: utf-8 -*-
"""Taxa de servico so na Amana (decisao do Joao, 09/12/2026).

A taxa de servico e cobrada do hospede, e quem vende ao hospede e a Amana; a Topazio fatura
diarias a Amana. Ate aqui jan-abr/26 tinham a taxa dividida entre as duas com o mesmo %
(o TOTAL da planilha somava Amana + Topazio). Agora, em cada mes de 2026:
  - taxa da Amana = TAXA da planilha (relatorio comercial), inteira;
  - hospedagem da Amana = notas da Amana - taxa;
  - Topazio sem linha de taxa: o que tinha volta para a hospedagem dela.
So muda o par de linhas dentro do mesmo no em cada empresa: receita bruta, EBITDA e resultado
de cada empresa e do consolidado ficam iguais (trava). Mai-out ja estao assim (so confere).
   python3 dre/taxa_so_amana.py            -> mostra
   GRAVA=1 python3 dre/taxa_so_amana.py    -> grava index.html e socios.html"""
import json,os,sys,copy,calendar
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from consolida import carrega
from separa_taxa import trava, nos
R2=lambda v: round((v or 0)+0.0,2)
f=lambda v: format(R2(v),",.2f").replace(",","@").replace(".",",").replace("@",".")
P=os.path.expanduser("~/painel-amanatopazio/")
PL=json.load(open(P+"dre/taxa_servico_planilha.json"))
TX="Receita de Taxa de Serviço"
TXT="Taxa de serviço do mês, pela planilha de taxa de serviço (relatório comercial); taxa cobrada do hóspede, toda na Amana"
# (entidade, linha de hospedagem, linha de taxa, fica com a taxa?)
LIN=[("amana","Receita de Hospedagem",TX,True),("topazio","RECEITAS DE HOSPEDAGENS",TX,False),
     ("consol","Receita de Hospedagem (Amana)",TX+" (Amana)",True),
     ("consol","RECEITAS DE HOSPEDAGENS (Topázio)",TX+" (Topázio)",False)]

def aplica(D,meses=("1","2","3","4")):
    rel=[]
    for m in meses:
        tax=R2(PL[m][1]); ult="%02d/%02d"%(calendar.monthrange(2026,int(m))[1],int(m))
        for e,nh,nt,fica in LIN:
            E=D["entities"][e]; A=E["dre"][m]; tx=E["tx"][m]
            l=next(ll for ll in nos(A) if any(x["cat"]==nh for x in ll))
            h=next(x for x in l if x["cat"]==nh); t=next(x for x in l if x["cat"]==nt)
            notas=R2(h["v"]+t["v"])
            itens=[y for y in tx[nh] if not y["p"].startswith("(−) Taxa de serviço")]
            assert len(itens)==len(tx[nh])-1, "%s %s: esperava 1 item (−) taxa"%(e,m)
            assert abs(R2(sum(y["v"] for y in itens))-notas)<0.02, "%s %s: notas != clique"%(e,m)
            if fica:
                h["v"]=R2(notas-tax); t["v"]=tax
                tx[nh]=itens+[{"d":ult,"p":"(−) "+TXT,"b":"","nf":"","v":-tax}]
                tx[nt]=[{"d":ult,"p":TXT,"b":"","nf":"","v":tax}]
            else:
                h["v"]=notas; l.remove(t); tx[nh]=itens; tx.pop(nt,None)
            l.sort(key=lambda x:-abs(x["v"]))
            rel.append((e,m,nh,R2(h["v"]),R2(t["v"]) if fica else 0.0))
    # acumulados T/TT das linhas mexidas = soma dos meses
    m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
    for e,nh,nt,_ in LIN:
        E=D["entities"][e]
        for T,ms in (("T",m26),("TT",m26+m25)):
            if T not in E["dre"]: continue
            for n in (nh,nt):
                s=R2(sum(x["v"] for k in ms for ll in nos(E["dre"].get(k) or {}) for x in ll if x["cat"]==n))
                l=next((ll for ll in nos(E["dre"][T]) if any(x["cat"]==n for x in ll)),None)
                if l is None: continue
                x=next(x for x in l if x["cat"]==n)
                if abs(s)<0.005: l.remove(x); E["tx"][T].pop(n,None); continue
                x["v"]=s; l.sort(key=lambda y:-abs(y["v"]))
                E["tx"][T][n]=[y for k in ms for y in (E["tx"].get(k) or {}).get(n,[])]
    return rel

if __name__=="__main__":
    s,a,b,D=carrega(P+"index.html"); D0=copy.deepcopy(D)
    rel=aplica(D); trava(D0,D)
    for e in D["resumo"]:
        for k,v in D["resumo"][e].items():
            assert json.dumps(v,sort_keys=True)==json.dumps(D0["resumo"][e][k],sort_keys=True)
    for r in rel: print("  %-7s %-2s %-36s hosp %14s  taxa %12s"%(r[0],r[1],r[2],f(r[3]),f(r[4])))
    # todos os meses de 2026: taxa da Amana = TAXA da planilha; Topazio sem taxa
    for m in [str(i) for i in range(1,13)]:
        if m not in D["entities"]["amana"]["dre"] or m not in PL: continue
        ta=sum(x["v"] for ll in nos(D["entities"]["amana"]["dre"][m]) for x in ll if x["cat"]==TX)
        tt=sum(x["v"] for ll in nos(D["entities"]["topazio"]["dre"][m]) for x in ll if x["cat"]==TX)
        print("  mes %-2s taxa Amana %12s | planilha %12s | Topazio %s"%(m,f(ta),f(PL[m][1]),f(tt)))
        assert abs(ta-PL[m][1])<0.01 and abs(tt)<0.005
    print("  trava: total de todo no igual; resumo/EBITDA de todas as empresas igual; fora de dre/tx nada mudou")
    if os.environ.get("GRAVA"):
        blob=json.dumps(D,ensure_ascii=False)
        for arq in ("index.html","socios.html"):
            t,x,y,_=carrega(P+arq); open(P+arq,"w",encoding="utf-8").write(t[:x]+blob+t[y:]); print("  gravado",arq)
