# -*- coding: utf-8 -*-
"""28/12/2026 (Joao: "Pode fazer as duas trocas no painel e publicar"). Segue o Omie, que ja esta assim:
   1) nov/26, Topazio e consolidado: alojamento do gerente (3.100,00) de "Aluguel" para "Custo de Alojamento", na DRE e no caixa. Resultado igual.
   2) out/26, Amana e consolidado: MP*DEPOSITO1804 (375,00, fatura Santander) de "Investimento Diversos" para "Insumos Cafe da Manha" na DRE.
      EBITDA de out -375,00; resultado igual. O caixa nao muda.
   Idempotente.  GRAVA=1 python3 dre/alojamento_e_375.py"""
import os,sys,json,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"publica_set.py")
g={"__file__":_p}; exec(open(_p,encoding="utf-8").read().rsplit("\nmain()",1)[0],g)
kpis,soma_em,ordena,cats_do_mes,carrega,R2=g["kpis"],g["soma_em"],g["ordena"],g["cats_do_mes"],g["carrega"],g["R2"]
P=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
ALU,ALO,INV,CAF="Aluguel","Custo de Alojamento","Investimento Diversos","Insumos Café da Manhã"
TROCA=[(("topazio","consol"),"11",ALU,ALO,3100.0,"JOADAN"),(("amana","consol"),"10",INV,CAF,375.0,"DEPOSITO1804")]
def dia(x): return x["d"][3:]+x["d"][:2]
def move(X,de,para,v,quem):
    """tira a linha de uma categoria e poe na outra, em ordem de data; devolve a linha"""
    l=[t for t in X.get(de,[]) if abs(t["v"]+v)<.005 and quem in t["p"]]
    if not l: return None
    assert len(l)==1; t=l[0]; X[de].remove(t); X[para].append(t); X[para].sort(key=dia)
    if not X[de]: del X[de]
    return t
def arvore(A,de,para,v):
    n={}
    for gs in A.values():
        for cos in gs.values():
            for l in cos.values():
                for x in list(l):
                    if x["cat"] in(de,para):
                        assert x["cat"] not in n; n[x["cat"]]=1; x["v"]=R2(x["v"]+(v if x["cat"]==de else -v))
                        if not x["v"]: l.remove(x)
    assert set(n)=={de,para}; ordena(A)
tot=lambda A: R2(sum(x["v"] for gs in A.values() for cos in gs.values() for l in cos.values() for x in l))
for arq in("index.html","socios.html"):
    s,a,b,D=carrega(P+arq); D0=copy.deepcopy(D); mexeu=set()
    ob=next(i for i,o in enumerate(D["obs"]) if o.startswith("MP SERVICOS - MP *DEPOSITO1804 - COMPRA FEITA POR WILLIAN"))
    for ents,m,de,para,v,quem in TROCA:
        for e in ents:
            E=D["entities"][e]; t=move(E["tx"][m],de,para,v,quem)
            if not t: continue
            if para==CAF: t["p"]=t["p"].replace(" · a identificar",""); t["o"]=ob
            arvore(E["dre"][m],de,para,v); mexeu.add(e); r=D["resumo"][e][m]
            D["resumo"][e][m],E["comp"][m]=kpis(E["dre"][m],r.get("oc"),r.get("adr")); E["dre_result"][m]=tot(E["dre"][m])
            if para==ALO:      # caixa: mesma linha, mesmo grupo
                for k in("11","T","TT"):
                    assert move(E["txp"][k],de,para,v,quem) if k=="11" else True
                    if k!="11":
                        ms=[str(x) for x in (D["anos"]["2025"]["meses"] if k=="TT" else [])+list(range(1,13))]   # o caixa ja tem dezembro
                        for c in(de,para):
                            novo=[t for m_ in ms for t in E["txp"].get(m_,{}).get(c,[])]
                            assert abs(len(novo)-len(E["txp"][k][c]))==1,(e,k,c); E["txp"][k][c]=novo
                    c=next(x["cats"] for x in E["dfc"][k]["despesas"].values() if de in x["cats"] and para in x["cats"])
                    c[de]["total"]=R2(c[de]["total"]+v); c[para]["total"]=R2(c[para]["total"]-v)
                    if not c[de]["total"]: del c[de]
    m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
    for e in mexeu:
        E=D["entities"][e]
        for T,meses in(("T",m26),("TT",m26+m25)):
            arv={}; txa={}
            for m in meses:
                Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                for cat in cats_do_mes(Am):
                    if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
            ordena(arv); old=D["resumo"][e].get(T) or {}
            E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); D["resumo"][e][T],E["comp"][T]=kpis(arv,old.get("oc"),old.get("adr"))
    # trava: so muda o que foi pedido
    for e in D["entities"]:
        for m in D0["resumo"][e]:
            x,y=D0["resumo"][e][m],D["resumo"][e][m]; de_=-375.0 if e in("amana","consol") and m in("10","T","TT") and e in mexeu else 0
            if x!=y: print(arq,e,m,{k:(x[k],y[k]) for k in x if x[k]!=y.get(k)})
            if x and x.get("ebitda") is not None: assert abs(y["ebitda"]-x["ebitda"]-de_)<.011 and abs(y["res"]-x["res"])<.011,(e,m,x["ebitda"],y["ebitda"])
        for m in D0["entities"][e]["dfc"]: assert {k:v for k,v in D0["entities"][e]["dfc"][m].items() if k!="despesas"}=={k:v for k,v in D["entities"][e]["dfc"][m].items() if k!="despesas"}
    print(arq,"entidades",sorted(mexeu))
    if os.environ.get("GRAVA") and mexeu: open(P+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:])
