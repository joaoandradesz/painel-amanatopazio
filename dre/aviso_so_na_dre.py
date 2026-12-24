# -*- coding: utf-8 -*-
"""24/12/2026 (Joao): o caixa de nov/26 bate com os extratos e esta entregue; o aviso de mes em
   andamento fica so na DRE. No caixa, o aviso vale apenas para mes que ainda nao tem DRE (dez/26).
   Cartao na ressalva: fatura Santander em linha unica (17.072,58) e compras do Bradesco a identificar
   (2.359,85); o resto da fatura Bradesco ja esta aberto. Idempotente."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from consolida import carrega
P=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
br=lambda v:format(v,",.2f").replace(",","@").replace(".",",").replace("@",".")
TROCAS=[
 ("const AVISO_AND=m=>MLL[+m].replace(/^./,c=>c.toUpperCase())+'/'+String(anoDe(m)).slice(2)+' incompleto e não auditado — classificações podem mudar';",
  "const AVISO_AND=m=>temDre(m)?'DRE de '+MLL[+m]+'/'+String(anoDe(m)).slice(2)+' incompleta e não auditada — classificações podem mudar':MLL[+m].replace(/^./,c=>c.toUpperCase())+'/'+String(anoDe(m)).slice(2)+' incompleto e não auditado — classificações podem mudar';"),
 ("const andam=()=>MS().filter(emAnd);",
  "const andam=()=>MS().filter(emAnd);\n/* no caixa so esta em andamento o mes sem DRE: nov/26 bate com os extratos (24/12/2026) */\nconst emAndCx=m=>!temDre(m), emAndR=m=>REGIME==='caixa'?emAndCx(m):emAnd(m);"),
 ('''title="${!emAnd(m)?'':AVISO_AND(m)}">${ANO==='tudo'?mesAno(m):ML[m]}${!emAnd(m)?'':' <i>em andamento</i>'}</button>''',
  '''title="${!emAndR(m)?'':AVISO_AND(m)}">${ANO==='tudo'?mesAno(m):ML[m]}${!emAndR(m)?'':' <i>'+(temDre(m)?'DRE ':'')+'em andamento</i>'}</button>'''),
 ("function matrixHead(ms){return","function matrixHead(ms,em=emAnd){return"),
 ("<th>${ML[m]}${!emAnd(m)?'':`<br><small","<th>${ML[m]}${!em(m)?'':`<br><small"),
 ("  let H=matrixHead()+'<tbody>';","  let H=matrixHead(null,emAndCx)+'<tbody>';"),
 ("  renderKpis();renderWaterfall();}\nfunction xtog","  renderPills();renderKpis();renderWaterfall();}\nfunction xtog"),
 ("${!isT()&&emAnd(MES)?' · em andamento · '+AVISO_AND(MES):''}`;","${!isT()&&emAndCx(MES)?' · em andamento · '+AVISO_AND(MES):''}`;"),
 ("${andam().length?avisoAndHtml(andam())+'<br>':''}<b>Regime de caixa.</b>","${MS().some(emAndCx)?avisoAndHtml(MS().filter(emAndCx))+'<br>':''}<b>Regime de caixa.</b>"),
 ("${emAnd(MES)?avisoAndHtml([MES])+'<br>':''}<b>Regime de caixa · ","${emAndCx(MES)?avisoAndHtml([MES])+'<br>':''}<b>Regime de caixa · "),
]
for arq in ("index.html","socios.html"):
    s,a,b,D=carrega(P+arq); pre,pos=s[:a],s[b:]
    L=D["entities"]["amana"]["tx"]["11"]["Fatura de cartão de crédito"]
    ident=-round(sum(t["v"] for t in L if "a identificar" in t["p"]),2); sant=-min(t["v"] for t in L)
    assert (ident,sant)==(2359.85,17072.58),(ident,sant)
    i=pos.index("const RESSALVA_AND={'11':'")+len("const RESSALVA_AND={'11':'"); j=pos.index("',\n '12':",i)
    pos=pos[:i]+("Omie lido em 23/12/2026. Na Amana, falta abrir por gasto a fatura do cartão Santander (R$ %s, em linha única) e identificar "
      "R$ %s de compras do cartão Bradesco; não há guia dos tributos federais da Amana fora do Simples, então eles não estão no mês. "
      "Na Topázio, não há conta de energia lançada em novembro"%(br(sant),br(ident)))+pos[j:]
    for de,para in TROCAS:
        if para in pos: continue
        assert pos.count(de)==1,(arq,pos.count(de),de[:70]); pos=pos.replace(de,para)
    open(P+arq,"w",encoding="utf-8").write(pre+s[a:b]+pos); print(arq,"ok")
