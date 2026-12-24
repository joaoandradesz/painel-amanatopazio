# -*- coding: utf-8 -*-
"""Indicadores comerciais da Pousada Topazio (ocupacao, ADR, RevPAR) pelo
   "Relatorio Diario Comercial Topazio.xlsx" (Joao, 26/11/2026).

   Por que a planilha e nao o relatorio comercial mensal: no mensal a ocupacao
   conta as cortesias e o ticket nao (noites pagas), entao RevPAR != ADR x ocupacao
   em TODOS os meses (dif. de 60 a 337 reais). A planilha fecha a identidade com
   15 UHs: RevPAR = receita / (15 x dias), ADR = receita / noites,
   ocupacao = noites / (15 x dias). Ela cobre ago, set e out/26; jan-jul seguem
   o mensal (nao ha outra fonte). Outubro: os demais campos (hospedes, reservas,
   cancelamentos, cortesias, previsao, venda direta) vem do mensal de outubro.
   Novembro (24/12/2026): ADR, RevPAR e receita pela mesma planilha, aba Nov.26; ocupacao, noites e os
   demais campos pelo Relatorio Diario Comercial em PDF (posicao de 23/12), que tem 370 noites contra as
   368 implicitas na planilha. O ADR do PDF nao serve: mudou de 1.647,55 para 1.558,02 com a mesma receita.
   txcanc e sempre canceladas / (reservas + canceladas), a conta que a tela mostra. T = jan ate o ultimo
   mes carregado: soma nas quantidades e na receita, media simples nos indicadores (como ja era).
   Idempotente.  PAINEL=<dir> python3 com_planilha.py"""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from consolida import carrega
PAINEL=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
# mes: (ADR, RevPAR, receita de hospedagem) — aba mais recente que traz o mes
PLAN={"8":(1636.00,1386.00,644480.00),"9":(1602.78,1228.79,552958.00),"10":(1647.85,1431.68,665731.00),"11":(1362.67,1114.36,501463.00)}
# relatorio comercial mensal de outubro/2026 (pag. 2, 5 e 7): o que a planilha nao tem
UHS,DIAS=15,{"8":31,"9":30,"10":31,"11":30}
OUT_MENSAL={"hosp":834,"est":4.12,"res":89,"pagas":78,"canc":67,"cort":37,
            "prev":672812.00,"vd":49.52,"txcanc":35.21}
NOV={"hosp":741,"est":4.09,"res":82,"pagas":78,"canc":49,"cort":35,"prev":573415.58}
NOV_OC,NOV_NOITES=82.22,370
OCUP_NOV={"BOOKING":33,"SITE":31,"DIRETA":18,"ORINTER":14,"EXPEDIA":2,"AZUL":1,"OUTROS":1}
NOTA=("Novembro: vendas pela planilha de faturamento por reserva, 87 reservas com check-out no mês (R$ 573.415,59); "
      "ocupação por canal pelo Relatório Comercial de 30/11.")
LEDE=("demais indicadores pelo Relatório Comercial mensal de out/26.",
      "novembro pelos relatórios comerciais diários de 30/11 e 23/12; demais indicadores pelo Relatório Comercial mensal.")
SETA=("  if(isT()) mm=meses[meses.length-1];","  if(isT()) mm=[...meses].reverse().find(x=>Object.keys(C[x]||{}).length);")
for arq in ("index.html","socios.html"):
    s,a,b,D=carrega(PAINEL+arq)
    for m,(adr,rp,rec) in PLAN.items():
        c=D["com"].setdefault(m,{})
        if m=="10": c.update(OUT_MENSAL)
        if m=="11": c.update(NOV)
        n=NOV_NOITES if m=="11" else round(rec/adr)
        c.update({"oc":NOV_OC if m=="11" else round(n/(UHS*DIAS[m])*100,2),"tkt":adr,"revpar":rp,"rec":rec,"noites":n})
        for e in ("topazio","consol"):
            r=D["resumo"][e].get(m)
            if r is not None: r["oc"]=c["oc"]; r["adr"]=adr
    C=D["com"]; ms=sorted((k for k in C if k!="T"),key=int)
    for m in ms: C[m]["txcanc"]=round(100*C[m]["canc"]/(C[m]["res"]+C[m]["canc"]),2)
    T=C["T"]; soma=lambda k:round(sum(C[m][k] for m in ms),2)
    media=lambda k:(lambda v:round(sum(v)/len(v),2))([C[m][k] for m in ms if k in C[m]])
    T.update({k:soma(k) for k in ("hosp","noites","res","pagas","canc","cort","rec","prev")})
    T.update({k:media(k) for k in ("oc","est","tkt","revpar","vd")})
    T["txcanc"]=round(100*T["canc"]/(T["res"]+T["canc"]),2)
    D["canal_mes"]["11"]["ocupacao"]=OCUP_NOV
    D["canal_mes"]["11"]["nota"]=NOTA
    for de,para in (LEDE,SETA):
        assert s.count(de)+s.count(para)==1,de; 
        i=s.find(de)
        if i>=0:
            s=s[:i]+para+s[i+len(de):]
            if i<a: a+=len(para)-len(de); b+=len(para)-len(de)
    D["com_fonte"]=("Relatório Comercial mensal · Pousada Topázio (jan–jul/26 e demais campos) · "
                    "ocupação, ADR e RevPAR de ago–nov/26 pelo Relatório Diário Comercial")
    open(PAINEL+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+s[b:])
    print(arq,{m:{k:D["com"][m][k] for k in ("oc","tkt","revpar","noites","rec")} for m in PLAN})
