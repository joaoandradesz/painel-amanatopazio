# -*- coding: utf-8 -*-
"""Agosto/2026: linhas de receita bruta da Amana iguais a planilha de taxa de servico,
SEM mexer no total da receita bruta, no EBITDA nem no resultado (decisao do Joao, 09/12/2026:
"retificar na linha de receita bruta mas nao some, pra nao mexer no EBITDA").

Dentro do no "01. Receita Bruta de Vendas" de agosto (Amana e consolidado):
  - NFS-e 129 (Matheus Rocca, 17.155,91) entra na base de notas da hospedagem;
  - 1.525,67 (Aline Affonso, reserva 2082, sem NFS-e) vai para "Hospedagem sem NFS-e"
    (categoria 1.01.94 que ja existe no Omie);
  - base de notas = 734.874,60 + 17.155,91 - 1.525,67 = 750.504,84 (planilha: 750.504,80);
    taxa refeita com o mesmo % da planilha: 64.329,24; hospedagem 686.175,60;
  - linha de ajuste "(−) NFS-e 129 de agosto, a reconhecer no fechamento de dez/26" de
    -17.155,91, para o total do no ficar igual.
Trava: total de todo no de todos os meses/acumulados igual; fora de dre/tx nada muda;
acumulados T e TT das linhas mexidas = soma dos meses.
   python3 dre/retifica_ago_linhas.py            -> mostra
   GRAVA=1 python3 dre/retifica_ago_linhas.py    -> grava index.html e socios.html"""
import json,os,sys,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from consolida import carrega
from separa_taxa import trava, nos
R2=lambda v: round((v or 0)+0.0,2)
f=lambda v: format(R2(v),",.2f").replace(",","@").replace(".",",").replace("@",".")
P=os.path.expanduser("~/painel-amanatopazio/")
PL=json.load(open(P+"dre/taxa_servico_planilha.json"))["8"]
NF129=17155.91; SEMNF=1525.67
HOSP="Receita de Hospedagem"; TAXA="Receita de Taxa de Serviço"; NOVA="Hospedagem sem NFS-e"
AJ="(−) NFS-e 129 de agosto, a reconhecer no fechamento de dez/26"
CAM=("1. Lucro Bruto","01. Receita Líquida Operacional","01. Receita Bruta de Vendas")

def aplica(D):
    r=PL[1]/PL[0]
    for e,suf in (("amana",""),("consol"," (Amana)")):
        E=D["entities"][e]; l=E["dre"]["8"][CAM[0]][CAM[1]][CAM[2]]; tx=E["tx"]["8"]
        g=lambda n: next(x for x in l if x["cat"]==n+suf)
        h,t=g(HOSP),g(TAXA)
        assert abs(h["v"]-671885.10)<0.01 and abs(t["v"]-62989.50)<0.01, e+": agosto nao e o esperado (ja aplicado?)"
        assert not any(x["cat"] in (NOVA+suf,AJ+suf) for x in l), e+": linha nova ja existe"
        base=R2(h["v"]+t["v"]+NF129-SEMNF); vt=R2(base*r); vh=R2(base-vt)
        th,tt=tx[HOSP+suf],tx[TAXA+suf]
        alvo=[y for y in th if abs(y["v"]-SEMNF)<0.005 and not (y.get("nf") or "").strip()]
        assert len(alvo)==1, e+": esperava 1 titulo de 1.525,67 sem NFS-e"
        assert not any((y.get("nf") or "")=="129" for y in th), e+": NFS-e 129 ja esta em agosto"
        neg=[y for y in th if y["p"].startswith("(−) Taxa de serviço")]; assert len(neg)==1 and len(tt)==1
        th.remove(alvo[0]); th.append({"d":"31/08","p":"Matheus Rocca","b":"","nf":"129","v":NF129})
        neg[0]["v"]=-vt; tt[0]["v"]=vt
        assert abs(R2(sum(y["v"] for y in th))-vh)<0.02 and abs(R2(sum(y["v"] for y in tt))-vt)<0.02
        tx[NOVA+suf]=[alvo[0]]
        tx[AJ+suf]=[{"d":"31/08","p":"NFS-e 129 (Matheus Rocca, título 5290043958), data da nota corrigida no Omie para 31/08 em 27/10. Fica fora do total de agosto para não mexer no EBITDA já entregue; reconhecida no fechamento de dez/26","b":"","nf":"129","v":-NF129}]
        h["v"]=vh; t["v"]=vt; l.append({"cat":NOVA+suf,"v":SEMNF}); l.append({"cat":AJ+suf,"v":-NF129})
        l.sort(key=lambda x:-abs(x["v"]))
        # acumulados: as quatro linhas = soma dos meses
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for T,ms in (("T",m26),("TT",m26+m25)):
            if T not in E["dre"]: continue
            lt=E["dre"][T][CAM[0]][CAM[1]][CAM[2]]
            for n in (HOSP+suf,TAXA+suf,NOVA+suf,AJ+suf):
                s=R2(sum(x["v"] for k in ms for ll in nos(E["dre"].get(k) or {}) for x in ll if x["cat"]==n))
                x=next((x for x in lt if x["cat"]==n),None)
                if x is None: lt.append({"cat":n,"v":s})
                else: x["v"]=s
                E["tx"][T][n]=[y for k in ms for y in (E["tx"].get(k) or {}).get(n,[])]
            lt.sort(key=lambda x:-abs(x["v"]))
        print("  %-7s hosp %s | taxa %s | sem NFS-e %s | ajuste %s | base de notas %s"%(e,f(vh),f(vt),f(SEMNF),f(-NF129),f(base)))

if __name__=="__main__":
    s,a,b,D=carrega(P+"index.html"); D0=copy.deepcopy(D)
    aplica(D); trava(D0,D)
    for e in ("amana","consol"):
        for k in ("rb","ebitda","res"): assert D["resumo"][e]["8"][k]==D0["resumo"][e]["8"][k]
    print("  planilha ago: hosp %s | taxa %s | total %s"%(f(PL[0]-PL[1]),f(PL[1]),f(PL[0])))
    print("  trava: total de todo no igual (receita bruta, EBITDA e resultado iguais); fora de dre/tx nada mudou")
    if os.environ.get("GRAVA"):
        blob=json.dumps(D,ensure_ascii=False)
        for arq in ("index.html","socios.html"):
            t,x,y,_=carrega(P+arq); open(P+arq,"w",encoding="utf-8").write(t[:x]+blob+t[y:]); print("  gravado",arq)
