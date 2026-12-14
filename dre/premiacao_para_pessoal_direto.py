# -*- coding: utf-8 -*-
"""Tiago (CSC), 14/12/2026: a premiacao da equipe operacional da Topazio, que desde
   set/26 esta em Custos > Pessoal direto, linha "Premiacao - equipe" (regra dele de
   15/10: pessoal da operacao e custo direto), passa a ficar nessa linha tambem de jan
   a ago/26. Sai de "Pontuacao e Premiacao" (Despesas > Vendas e Marketing).
   So DRE (competencia): DFC e orcamento nao mudam. Set/26 em diante fica como esta.
   Efeito: sobe custo / desce despesa comercial e o lucro bruto cai no mesmo valor;
   EBITDA e resultado nao mudam. No resumo, sai de custo variavel (comercial) e entra
   em custo fixo (pessoal direto), como ja e em set e out.
   Topazio e consolidado, meses 1..8 e acumulados T e TT. Idempotente.
   python3 premiacao_para_pessoal_direto.py        -> so mostra
   GRAVA=1 python3 premiacao_para_pessoal_direto.py -> grava index.html e socios.html"""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from consolida import carrega
# mesmos buckets do dbucket da pagina (copia de ajusta_agosto.py, sem importar: aquele script grava ao ser importado)
import re,collections
RE_NAOOP=re.compile(r"pagamento indevido|devolu[çc][aã]o de pagamento indevido|^reembolsos?$|^reembolso$|empr[ée]stimos? e financiamentos?|tarifas? banc[áa]ria",re.I)
def bucket(t,g,c,cat):
    t,g,c=t.strip(),g.strip(),c.strip()
    if re.search(r"empr[ée]stimos? e financiamentos?",cat,re.I): return "emprestimo"
    if re.search(r"^aporte|rendimentos aplica",cat,re.I): return "recnaoop"
    if RE_NAOOP.search(cat) or re.search(r"Não operacional",c,re.I): return "naoop"
    if re.search(r"Taxa de cart",cat,re.I): return "deducoes"
    if t.startswith("3."): return "investimentos"
    if re.search(r"Receita Bruta",c,re.I): return "receita"
    if re.search(r"Dedu[çc]",c,re.I) or re.search(r"Outros Tributos",c,re.I): return "deducoes"
    if re.search(r"Receitas Financeiras|Outras Receitas|Recupera[çc]",c,re.I): return "recfin"
    if g.startswith("21"): return "pessoaldir" if re.search(r"Pessoal",c,re.I) else "custos"
    if re.search(r"Financeiras",c,re.I): return "despfin"
    if re.search(r"Vendas e Marketing",c,re.I): return "comercial"
    if re.search(r"Pessoal",c,re.I): return "pessoal"
    return "admin"
def kpis(arv,oc,adr):
    b=collections.defaultdict(float)
    for t,gs in (arv or {}).items():
        for g,cos in gs.items():
            for co,l in cos.items():
                for x in l: b[bucket(t,g,co,x["cat"])]+=x["v"]
    G=lambda k: R2(b.get(k,0))
    rb=G("receita"); cvar=R2(G("deducoes")+G("comercial"))
    cfix=R2(G("custos")+G("pessoaldir")+G("admin")+G("pessoal"))
    res=R2(sum(x["v"] for t,gs in (arv or {}).items() for g,cos in gs.items() for co,l in cos.items() for x in l))
    rl=R2(rb+G("deducoes"))
    comp={"rb":rb,"rl":rl,"custos":R2(G("custos")+G("pessoaldir")),"despesas":R2(G("comercial")+G("admin")+G("pessoal")),
          "inv":R2(G("investimentos")+G("naoop")+G("recnaoop")+G("emprestimo")),"res_op":R2(rb+cvar+cfix),
          "ebitda":R2(rb+cvar+cfix),"res":res,"fininc":G("recfin"),"finexp":G("despfin"),
          "margem":round(R2(rb+cvar+cfix)/rl,2) if abs(rl)>0.005 else 0.0}
    return {"rb":rb,"cvar":cvar,"cfix":cfix,"ebitda":R2(rb+cvar+cfix),"res":res,"oc":oc,"adr":adr},comp
PAINEL=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
R2=lambda v: round((v or 0)+0.0,2)
DE_CAT,DE=("Pontuação e Premiação",("2. Despesas","11. Fixas","04. Despesas de Vendas e Marketing"))
PARA_CAT,PARA=("Premiação - equipe",("1. Lucro Bruto","21. Custos","04. Pessoal direto"))
MESES=[str(m) for m in range(1,9)]

def move(D):
    mov={}
    for e in ("topazio","consol"):
        ent=D["entities"][e]
        for m in MESES+["T","TT"]:
            T=ent["dre"].get(m)
            if not T: continue
            no=T.get(DE[0],{}).get(DE[1],{}).get(DE[2])
            if not no: continue
            sai=[x for x in no if x["cat"]==DE_CAT]
            if not sai: continue
            v=R2(sum(x["v"] for x in sai))
            no[:]=[x for x in no if x["cat"]!=DE_CAT]
            if not no: del T[DE[0]][DE[1]][DE[2]]
            dst=T.setdefault(PARA[0],{}).setdefault(PARA[1],{}).setdefault(PARA[2],[])
            ex=next((y for y in dst if y["cat"]==PARA_CAT),None)
            if ex: ex["v"]=R2(ex["v"]+v)
            else: dst.append({"cat":PARA_CAT,"v":v})
            dst.sort(key=lambda x:-abs(x["v"]))
            # detalhe dos lancamentos (popup da linha)
            tx=ent.get("tx",{}).get(m,{})
            if DE_CAT in tx:
                tx.setdefault(PARA_CAT,[]).extend(tx.pop(DE_CAT))
            # agregados guardados: so muda a posicao (EBITDA e resultado iguais)
            c=ent["comp"].get(m)
            if c:
                c["custos"]=R2(c["custos"]+v); c["despesas"]=R2(c["despesas"]-v)
            r=D["resumo"][e].get(m)
            if r:
                r["cvar"]=R2(r["cvar"]-v); r["cfix"]=R2(r["cfix"]+v)
            mov.setdefault(e,{})[m]=v
    return mov

s,a,b,D=carrega(PAINEL+"index.html")
antes={e:{m:dict(D["resumo"][e][m]) for m in MESES} for e in ("topazio","consol")}
mov=move(D)
if not mov: print("nada a mover (ja reclassificado)"); sys.exit()
# conferencia: o resumo ajustado tem de bater com o recalculo pelos buckets da pagina
for e in ("topazio","consol"):
    for m in MESES:
        r,_=kpis(D["entities"][e]["dre"][m],None,None); g=D["resumo"][e][m]
        assert abs(r["cvar"]-g["cvar"])<0.02 and abs(r["cfix"]-g["cfix"])<0.02, (e,m,r,g)
        assert abs(g["ebitda"]-antes[e][m]["ebitda"])<0.005 and abs(g["res"]-antes[e][m]["res"])<0.005
for e,ms in mov.items():
    print(e); [print("  %-3s %14s"%(m,format(v,",.2f"))) for m,v in ms.items()]
if os.environ.get("GRAVA"):
    blob=json.dumps(D,ensure_ascii=False)
    for arq in ("index.html","socios.html"):
        t,i,j,_=carrega(PAINEL+arq)
        open(PAINEL+arq,"w",encoding="utf-8").write(t[:i]+blob+t[j:]); print("gravado",arq)
else: print("(nada gravado -- rode com GRAVA=1)")
