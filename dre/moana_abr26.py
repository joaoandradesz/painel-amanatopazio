# -*- coding: utf-8 -*-
"""29/12/2026 (Joao: "Pode gravar os dois acertos no Omie e publicar abril"). Os Pix da Pousada Moana de 23/04 e 30/04 (8.241,72 cada) sao hospedagem de
   junho (reservas 1121 a 1124), nao reembolso. No Omie passaram para Adiantamento de Hospedagem (5240956370 e 5240945891).
   DRE de abril: sai o de 23/04, o unico que estava la (receita financeira, abaixo do EBITDA). Caixa: os dois vao de reembolso para Receita de Hospedagem; o total nao muda.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/moana_abr26.py"""
import os,sys,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"tiago_24_12_2026.py"),encoding="utf-8").read().split('if __name__=="__main__":')[0])
M,V,GR,RE,HO="4",8241.72,"Reembolso de Despesas do Grupo","Reembolsos","Receita de Hospedagem"
OBS={GR:"RESERVA: 1121, 1122 | POUSADA MOANA NORONHA LTDA - HOSPEDAGEM | NFS-E 290 E 291",RE:"RESERVA: 1123, 1124 | POUSADA MOANA NORONHA LTDA - HOSPEDAGEM | NFS-E 292 E 293"}; DIA={GR:"23/04",RE:"30/04"}; dia=lambda x:x["d"][3:]+x["d"][:2]
def idx(L,x):
    if x not in L: L.append(x)
    return L.index(x)
def tira(X,cat,d):
    l=[t for t in X.get(cat,[]) if t["d"]==d and abs(t["v"]-V)<.005]; assert len(l)==1,(cat,len(l)); X[cat].remove(l[0])
    if not X[cat]: del X[cat]
    return l[0]
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if not any(t["d"]=="23/04" and abs(t["v"]-V)<.005 for t in D["entities"]["amana"]["tx"][M].get(GR,[])): print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("amana","consol"):
            E=D["entities"][e]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            tira(E["tx"][M],GR,"23/04"); l=[x for gs in E["dre"][M].values() for cs in gs.values() for c in cs.values() for x in c if x["cat"]==GR]; assert len(l)==1; l[0]["v"]=R2(l[0]["v"]-V)
            ordena(E["dre"][M]); E["dre_result"][M]=tot(E["dre"][M]); assert abs(E["dre_result"][M]-(r0-V))<.006
            r,c=kpis(E["dre"][M],antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c; assert r["ebitda"]==antes["ebitda"]
            print(arq,e,"EBITDA",antes["ebitda"],"->",r["ebitda"],"| resultado",antes["res"],"->",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; r1=E["dre_result"][T]
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); assert abs(r1-V-tot(arv))<.02
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; assert abs(rt["ebitda"]-old["ebitda"])<.02
                if T=="T": print("   ano: resultado",old["res"],"->",rt["res"])
            for k in(M,"T","TT"):       # caixa: so muda de linha
                F=E["dfc"][k]; de=next(g for g in F["despesas"].values() if GR in g["cats"]); pa=next(g for g in F["receitas"].values() if HO in g["cats"]); t0=de["total"]+pa["total"]
                for cat in(GR,RE):
                    de["cats"][cat]["total"]=R2(de["cats"][cat]["total"]-V)
                    if abs(de["cats"][cat]["total"])<.005: del de["cats"][cat]
                    t=dict(tira(E["txp"][k],cat,DIA[cat]),o=idx(D["obs"],OBS[cat])); E["txp"][k][HO].append(t)
                de["total"]=R2(de["total"]-2*V); pa["cats"][HO]["total"]=R2(pa["cats"][HO]["total"]+2*V); pa["total"]=R2(pa["total"]+2*V); assert abs(de["total"]+pa["total"]-t0)<.006
                if k==M: E["txp"][k][HO].sort(key=dia)
        s=s[:a]+json.dumps(D,ensure_ascii=False)+s[b:]
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
