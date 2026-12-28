# -*- coding: utf-8 -*-
"""28/12/2026 (Joao: "Pode corrigir as duas datas no Omie e publicar"). Compra de 30,00 de 22/10 (fatura Santander de out/26)
   estava com emissao 30/11 no Omie e contava duas vezes na DRE da Amana: em outubro (pela fatura) e em novembro (pelo titulo).
   Sai de "Insumos Cafe da Manha" de nov/26; a linha de outubro ganha a conta e a observacao do titulo.
   EBITDA e resultado de nov +30,00 na Amana e no consolidado; outubro e caixa nao mudam. Idempotente.
   GRAVA=1 python3 -B dre/tira_30_repetido_nov26.py"""
import os,sys,json,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"publica_set.py")
g={"__file__":_p}; exec(open(_p,encoding="utf-8").read().rsplit("\nmain()",1)[0],g)
kpis,soma_em,ordena,cats_do_mes,carrega,R2=g["kpis"],g["soma_em"],g["ordena"],g["cats_do_mes"],g["carrega"],g["R2"]
P=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"; CAF="Insumos Café da Manhã"; DESP="Fatura do cartão – Despesas"
tot=lambda A: R2(sum(x["v"] for gs in A.values() for cos in gs.values() for l in cos.values() for x in l))
um=lambda l,d,quem:[t for t in l if t["d"]==d and t["v"]==-30.0 and quem in t["p"]]
for arq in("index.html","socios.html"):
    s,a,b,D=carrega(P+arq); D0=copy.deepcopy(D); mexeu=[]
    m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
    for e in("amana","consol"):
        E=D["entities"][e]; X=E["tx"]; l=[t for t in um(X["11"][CAF],"30/11","ALEJANDRA") if t.get("o") and "COMPRA FEITA POR WILLIAN" in D["obs"][t["o"]]]
        if not l: continue
        o=um(X["10"][DESP],"22/10","Mercadinho Boldró"); assert len(l)==len(o)==1; X["11"][CAF].remove(l[0]); o[0].update(c=l[0]["c"],o=l[0]["o"])
        n=[x for gs in E["dre"]["11"].values() for cos in gs.values() for k in cos.values() for x in k if x["cat"]==CAF]; assert len(n)==1
        n[0]["v"]=R2(n[0]["v"]+30); ordena(E["dre"]["11"]); r=D["resumo"][e]["11"]
        D["resumo"][e]["11"],E["comp"]["11"]=kpis(E["dre"]["11"],r.get("oc"),r.get("adr")); E["dre_result"]["11"]=tot(E["dre"]["11"]); mexeu.append(e)
        for T,meses in(("T",m26),("TT",m26+m25)):
            arv={}; txa={}
            for m in meses:
                Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=X.get(m) or {}
                for cat in cats_do_mes(Am):
                    if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
            ordena(arv); old=D["resumo"][e].get(T) or {}
            E["dre"][T]=arv; X[T]=txa; E["dre_result"][T]=tot(arv); D["resumo"][e][T],E["comp"][T]=kpis(arv,old.get("oc"),old.get("adr"))
    for e in D["entities"]:
        assert D["entities"][e]["dfc"]==D0["entities"][e]["dfc"] and D["entities"][e]["txp"]==D0["entities"][e]["txp"]
        for m,x in D0["resumo"][e].items():
            y=D["resumo"][e][m]; d=30.0 if e in mexeu and m in("11","T","TT") else 0
            if x and x.get("ebitda") is not None: assert abs(y["ebitda"]-x["ebitda"]-d)<.011 and abs(y["res"]-x["res"]-d)<.011,(e,m)
            if d and m=="11": print(arq,e,"nov ebitda",x["ebitda"],"->",y["ebitda"],"| resultado",x["res"],"->",y["res"])
    print(arq,mexeu or "nada a fazer")
    if os.environ.get("GRAVA") and mexeu: open(P+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:])
