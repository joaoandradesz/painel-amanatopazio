# -*- coding: utf-8 -*-
"""Separa a taxa de servico da receita de hospedagem na DRE de 2026 (Amana, Topazio, consolidado).

Fonte: dre/taxa_servico_planilha.json (planilha do Joao, 07/12/2026). Em cada mes,
taxa = receita de hospedagem da linha x (TAXA / TOTAL da planilha). Jan-abr/26 o TOTAL e
Amana + Topazio, entao o mesmo % vale para as duas. A Topazio so tem hospedagem de hospede
em jan-abr ("RECEITAS DE HOSPEDAGENS"); a venda de diarias a Amana ("Hospedagem") nao se mexe.
2025 (base caixa) e o DFC nao mudam.

So muda o par de linhas dentro do mesmo no; total de todo no, resultado e tudo fora de
dre/tx ficam iguais (trava abaixo). Clique: um item (-) na hospedagem e um na taxa.
   python3 dre/separa_taxa.py            -> mostra
   GRAVA=1 python3 dre/separa_taxa.py    -> grava index.html e socios.html"""
import json,os,sys,copy,calendar
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from consolida import carrega
R2=lambda v: round((v or 0)+0.0,2)
f=lambda v: format(R2(v),",.2f").replace(",","@").replace(".",",").replace("@",".")
P=os.path.expanduser("~/painel-amanatopazio/")
PL=json.load(open(P+"dre/taxa_servico_planilha.json"))
TAXA="Receita de Taxa de Serviço"
ALVO={"amana":["Receita de Hospedagem"],"topazio":["RECEITAS DE HOSPEDAGENS"],
      "consol":["Receita de Hospedagem (Amana)","Receita de Hospedagem","RECEITAS DE HOSPEDAGENS (Topázio)"]}
def nome_taxa(e,h):
    return TAXA+(" (Amana)" if h.endswith("(Amana)") else " (Topázio)" if h.endswith("(Topázio)") else "")
def nos(A):
    for t,gs in A.items():
        for g,cos in gs.items():
            for co,l in cos.items(): yield l

def aplica(D):
    rel=[]
    for e,alvos in ALVO.items():
        ent=D["entities"][e]
        meses=[str(m) for m in range(1,13) if str(m) in ent["dre"]]
        for m in meses:
            if m not in PL: continue
            tot,tx=PL[m]; r=tx/tot; ult="%02d/%02d"%(calendar.monthrange(2026,int(m))[1],int(m))
            for l in nos(ent["dre"][m]):
                for lh in [x for x in l if x["cat"] in alvos]:
                    nh=lh["cat"]; nt=nome_taxa(e,nh)
                    assert not any(x["cat"]==nt for x in l), "%s %s ja separado"%(e,m)
                    itens=ent["tx"][m].get(nh) or []
                    assert abs(R2(sum(x["v"] for x in itens))-lh["v"])<0.02, "%s %s %s: clique != linha"%(e,m,nh)
                    vt=R2(lh["v"]*r)
                    txt="Taxa de serviço do mês: %s%% da receita de hospedagem, pela planilha de taxa de serviço (relatório comercial)"%format(100*r,".2f").replace(".",",")
                    if int(m)<=4: txt+="; jan–abr/26 com o mesmo %% na Amana e na Topázio"
                    ent["tx"][m][nh]=itens+[{"d":ult,"p":"(−) "+txt,"b":"","nf":"","v":-vt}]
                    ent["tx"][m][nt]=[{"d":ult,"p":txt,"b":"","nf":"","v":vt}]
                    antes=lh["v"]; lh["v"]=R2(antes-vt); l.append({"cat":nt,"v":vt}); l.sort(key=lambda x:-abs(x["v"]))
                    rel.append((e,m,nh,antes,lh["v"],vt))
        # acumulados = soma dos meses (so as linhas mexidas)
        for tot,ms in (("T",meses),("TT",[k for k in ent["dre"] if k.startswith("25") and len(k)==4]+meses)):
            if tot not in ent["dre"]: continue
            soma=lambda c: R2(sum(x["v"] for k in ms for l in nos(ent["dre"].get(k) or {}) for x in l if x["cat"]==c))
            for l in nos(ent["dre"][tot]):
                for lh in [x for x in l if x["cat"] in alvos]:
                    nh=lh["cat"]; nt=nome_taxa(e,nh); sh,st=soma(nh),soma(nt)
                    if not st: continue
                    assert abs(sh+st-lh["v"])<0.05, "%s %s %s: acumulado nao fecha"%(e,tot,nh)
                    lh["v"]=sh; l.append({"cat":nt,"v":st}); l.sort(key=lambda x:-abs(x["v"]))
                    ent["tx"][tot][nh]=[x for k in ms for x in (ent["tx"].get(k) or {}).get(nh,[])]
                    ent["tx"][tot][nt]=[x for k in ms for x in (ent["tx"].get(k) or {}).get(nt,[])]
    return rel

def trava(D0,D):
    for e in D["entities"]:
        for m,A in D["entities"][e]["dre"].items():
            for t,gs in A.items():
                for g,cos in gs.items():
                    for co,l in cos.items():
                        a0=R2(sum(x["v"] for x in D0["entities"][e]["dre"][m][t][g][co])); a1=R2(sum(x["v"] for x in l))
                        assert abs(a0-a1)<0.02, "%s %s %s: total do no mudou"%(e,m,co)
    X0=copy.deepcopy(D0); X1=copy.deepcopy(D)
    for X in (X0,X1):
        for e in X["entities"]: X["entities"][e]["dre"]=None; X["entities"][e]["tx"]=None
    assert json.dumps(X0,sort_keys=True)==json.dumps(X1,sort_keys=True), "algo fora de dre/tx mudou"

if __name__=="__main__":
    s,a,b,D=carrega(P+"index.html"); D0=copy.deepcopy(D)
    rel=aplica(D); trava(D0,D)
    for e,m,nh,antes,vh,vt in rel: print("  %-7s %-3s %-36s %14s -> hosp %14s + taxa %12s"%(e,m,nh,f(antes),f(vh),f(vt)))
    for m in sorted(PL,key=lambda k:int(k) if k.isdigit() else 0):
        if not m.isdigit(): continue
        c=sum(vt for e,mm,nh,_,_,vt in rel if mm==m and e!="consol")
        print("  mes %-3s taxa planilha %12s | aplicada Amana+Topazio %12s | dif %10s"%(m,f(PL[m][1]),f(c),f(c-PL[m][1])))
    print("  trava: total de todo no igual; fora de dre/tx nada mudou")
    if os.environ.get("GRAVA"):
        blob=json.dumps(D,ensure_ascii=False)
        for arq in ("index.html","socios.html"):
            t,x,y,_=carrega(P+arq); open(P+arq,"w",encoding="utf-8").write(t[:x]+blob+t[y:]); print("  gravado",arq)
