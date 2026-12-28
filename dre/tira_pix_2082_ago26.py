# -*- coding: utf-8 -*-
"""28/12/2026 (Joao: "Pode corrigir a 473 e publicar"). O PIX de 1.525,67 (reserva 2082, 31/08) entrou como "Hospedagem sem NFS-e" em ago/26,
   mas a hospedagem foi em novembro e saiu na NFS-e 473 (1.673,97), que ja esta na DRE de novembro. Contava duas vezes.
   No Omie o PIX virou adiantamento (1.04.01) e o titulo da nota foi refeito. Aqui a linha sai da DRE de agosto, na Amana e no consolidado.
   Receita bruta, EBITDA e resultado de ago -1.525,67; caixa nao muda. Idempotente.
   GRAVA=1 python3 -B dre/tira_pix_2082_ago26.py"""
import os,sys,json,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"publica_set.py")
g={"__file__":_p}; exec(open(_p,encoding="utf-8").read().rsplit("\nmain()",1)[0],g)
kpis,soma_em,ordena,cats_do_mes,carrega,R2=g["kpis"],g["soma_em"],g["ordena"],g["cats_do_mes"],g["carrega"],g["R2"]
P=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"; V=1525.67
CAM=("1. Lucro Bruto","01. Receita Líquida Operacional","01. Receita Bruta de Vendas")
tot=lambda A: R2(sum(x["v"] for gs in A.values() for cos in gs.values() for l in cos.values() for x in l))
for arq in("index.html","socios.html"):
    s,a,b,D=carrega(P+arq); D0=copy.deepcopy(D); mexeu=[]
    m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
    for e,cat in(("amana","Hospedagem sem NFS-e"),("consol","Hospedagem sem NFS-e (Amana)")):
        E=D["entities"][e]; X=E["tx"]; A=E["dre"]["8"]; l=A[CAM[0]][CAM[1]][CAM[2]]; n=[x for x in l if x["cat"]==cat]
        if not n: continue
        assert len(n)==1 and n[0]["v"]==V and [t["v"] for t in X["8"][cat]]==[V]
        l.remove(n[0]); del X["8"][cat]; r=D["resumo"][e]["8"]
        D["resumo"][e]["8"],E["comp"]["8"]=kpis(A,r.get("oc"),r.get("adr")); E["dre_result"]["8"]=tot(A); mexeu.append(e)
        for T,meses in(("T",m26),("TT",m26+m25)):
            arv={}; txa={}
            for m in meses:
                Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=X.get(m) or {}
                for c in cats_do_mes(Am):
                    if c in Xm: txa.setdefault(c,[]).extend(Xm[c])
            ordena(arv); old=D["resumo"][e].get(T) or {}
            E["dre"][T]=arv; X[T]=txa; E["dre_result"][T]=tot(arv); D["resumo"][e][T],E["comp"][T]=kpis(arv,old.get("oc"),old.get("adr"))
    for e in D["entities"]:
        assert D["entities"][e]["dfc"]==D0["entities"][e]["dfc"] and D["entities"][e]["txp"]==D0["entities"][e]["txp"]
        for m,x in D0["resumo"][e].items():
            y=D["resumo"][e][m]; d=-V if e in mexeu and m in("8","T","TT") else 0
            if x and x.get("ebitda") is not None:
                for k in("rb","ebitda","res"): assert abs(y[k]-x[k]-d)<.011,(e,m,k,x[k],y[k])
            if d and m in("8","T"): print(arq,e,m,{k:(x[k],y[k]) for k in("rb","ebitda","res")})
        if e in mexeu:                     # nada mais muda na DRE
            for m in D0["entities"][e]["dre"]:
                pl=lambda A:{(i,j,k,x["cat"]):x["v"] for i,gs in A.items() for j,cos in gs.items() for k,l in cos.items() for x in l}
                p,q=pl(D0["entities"][e]["dre"][m]),pl(D["entities"][e]["dre"][m]); dif=[k for k in set(p)|set(q) if abs(p.get(k,0)-q.get(k,0))>.011]
                assert all("Hospedagem sem NFS-e" in k[3] for k in dif) and len(dif)==(m in("8","T","TT")),(e,m,dif)
    print(arq,mexeu or "nada a fazer")
    if os.environ.get("GRAVA") and mexeu: open(P+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:])
