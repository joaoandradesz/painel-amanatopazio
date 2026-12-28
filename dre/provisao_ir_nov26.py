# -*- coding: utf-8 -*-
"""Joao, 27/12/2026, nov/26 da Amana (fora do Simples desde nov/26, lucro presumido):
   1. PIS 537,98 e COFINS 2.482,99 em deducoes de nov: as DARF dizem PA 11/2026. No Omie a emissao foi
      para 30/11 no mesmo dia (estava em 23/12 e 31/12).
   2. IRPJ e CSLL como PROVISAO, calculo padrao, abaixo do EBITDA. Nao e guia nem titulo no Omie.
      Base = a da guia de PIS/COFINS (82.766,20); presuncao de servicos 32%; adicional de 10% sobre o lucro
      presumido acima de 20 mil/mes. A Topazio segue no Simples: IRPJ e CSLL dela estao no DAS.
   ponytail: sem o acrescimo da LC 224 (so acima de 1,25 mi no trimestre). Quando sair a guia, trocar pelo valor dela.
   Idempotente.  PAINEL=<dir> GRAVA=1 python3 dre/provisao_ir_nov26.py"""
import os,sys,json
AQ=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQ,"tiago_24_12_2026.py"),encoding="utf-8").read().split('if __name__=="__main__":')[0])
BASE=82766.20; LP=BASE*.32
IRPJ=R2(LP*.15+max(0,LP-20000)*.10); CSLL=R2(LP*.09)
assert (IRPJ,CSLL)==(4621.30,2383.67),(IRPJ,CSLL)
assert abs(537.98/.0065-BASE)<1 and abs(2482.99/.03-BASE)<1
CALC="Provisão pelo lucro presumido, não é guia: base de R$ 82.766,20 (a mesma do PIS e da COFINS) x 32%. "
DED=("1. Lucro Bruto","01. Receita Líquida Operacional","03. Deduções de Receita"); IRG=("4. Provisão de IRPJ e CSLL","01. IRPJ e CSLL","01. Provisão")
NOVO=[("PIS",DED,537.98,"MINISTERIO DA FAZENDA","RECEITA FEDERAL - PIS - COMP 11.26"),
      ("COFINS",DED,2482.99,"MINISTERIO DA FAZENDA","RECEITA FEDERAL - COFINS - COMP 11.2026"),
      ("IRPJ (provisão)",IRG,IRPJ,"Provisão · lucro presumido",CALC+"15% sobre R$ 26.485,18 mais adicional de 10% sobre o que passa de R$ 20 mil no mês."),
      ("CSLL (provisão)",IRG,CSLL,"Provisão · lucro presumido",CALC+"9% sobre R$ 26.485,18.")]
ORDEM=[("if(/empr[\\u00e9e]stimos? e financiamentos?/i.test(cat))return 'emprestimo';\n  if(/^aporte","if(t.startsWith('4.'))return 'ir';\n  if(/empr[\\u00e9e]stimos? e financiamentos?/i.test(cat))return 'emprestimo';\n  if(/^aporte"),
 ("recnaoop=g('recnaoop').total;","recnaoop=g('recnaoop').total,ir=g('ir').total;"),("lair=ebit+resfin,ll=lair,","lair=ebit+resfin,ll=lair+ir,"),("resfin,lair,ll,res,resfinCats};","resfin,lair,ir,ll,res,resfinCats};"),
 ("  H+=`<tr class=\"x-comp2\"><td>(–) IRPJ / CSLL <span","  H+=Math.abs(C.ir)>.4?compRow(pre,'ir','(–) IRPJ e CSLL <span class=\"sub2\">provisão calculada, ainda não é guia</span>',C.B.ir.cats,2):`<tr class=\"x-comp2\"><td>(–) IRPJ / CSLL <span"),
 ("  const BASE=['receita','deducoes','custos','pessoaldir','comercial','admin','pessoal','recfin','despfin'];","  H+=compM('ir','(–) IRPJ e CSLL (provisão)');\n  const BASE=['receita','deducoes','custos','pessoaldir','comercial','admin','pessoal','recfin','despfin','ir'];"),
 ("['despfin','Despesas financeiras']];","['despfin','Despesas financeiras'],['ir','IRPJ e CSLL (provisão)']];"),
 ("não há guia dos tributos federais da Amana fora do Simples, então eles não estão no mês.","o IRPJ e a CSLL da Amana são provisão calculada, a guia ainda não saiu."),
 ("  if(/^aporte|rendimentos aplica/i.test(cat)) return null;              // entrada","  if(t.trim().startsWith('4.')) return null;                             // provisao nao e saida\n  if(/^aporte|rendimentos aplica/i.test(cat)) return null;              // entrada")]
def idx(L,x):
    if x not in L: L.append(x)
    return L.index(x)
if __name__=="__main__":
    for arq in("index.html","socios.html"):
        s,a,b,D=carrega(P+arq)
        if IRG[0] in D["entities"]["amana"]["dre"][M]: print(arq,"ja aplicado"); continue
        m26=[str(x) for x in D["anos"]["2026"]["meses"]]; m25=[str(x) for x in D["anos"]["2025"]["meses"]]
        for e in("amana","consol"):
            E=D["entities"][e]; A=E["dre"][M]; X=E["tx"][M]; antes=dict(D["resumo"][e][M]); r0=E["dre_result"][M]
            for cat,(t,g,c),v,quem,obs in NOVO:
                assert cat not in X,cat
                A.setdefault(t,{}).setdefault(g,{}).setdefault(c,[]).append({"cat":cat,"v":-v})
                conta="Provisão, sem pagamento" if t==IRG[0] else ("Amana · " if e=="consol" else "")+"Santander c/c"
                X[cat]=[{"d":"30/11","p":quem,"nf":"","v":-v,"b":"","c":idx(D["ctas"],conta),"o":idx(D["obs"],obs)}]
            ordena(A); E["dre_result"][M]=tot(A); assert abs(E["dre_result"][M]-(r0-537.98-2482.99-IRPJ-CSLL))<.006
            r,c=kpis(A,antes.get("oc"),antes.get("adr")); D["resumo"][e][M]=r; E["comp"][M]=c
            assert abs(r["ebitda"]-(antes["ebitda"]-3020.97))<.006
            print(arq,e,"EBITDA",antes["ebitda"],"->",r["ebitda"],"| resultado",antes["res"],"->",r["res"])
            for T,ms in(("T",m26),("TT",m26+m25)):
                arv={}; txa={}
                for m in ms:
                    Am=E["dre"].get(m) or {}; soma_em(arv,Am); Xm=(E.get("tx") or {}).get(m) or {}
                    for cat in cats_do_mes(Am):
                        if cat in Xm: txa.setdefault(cat,[]).extend(Xm[cat])
                ordena(arv); old=D["resumo"][e].get(T) or {}; r1=E["dre_result"][T]
                E["dre"][T]=arv; E["tx"][T]=txa; E["dre_result"][T]=tot(arv); assert abs(r1-3020.97-IRPJ-CSLL-tot(arv))<.02,(e,T,r1,tot(arv))
                rt,ct=kpis(arv,old.get("oc"),old.get("adr")); D["resumo"][e][T]=rt; E["comp"][T]=ct; print("     ",T,"EBITDA",old.get("ebitda"),"->",rt["ebitda"])
        cab,rab=s[:a],s[b:]
        for x,y in ORDEM:
            assert (cab+rab).count(x)==1,(arq,(cab+rab).count(x),x[:70]); cab=cab.replace(x,y); rab=rab.replace(x,y)
        s=cab+json.dumps(D,ensure_ascii=False)+rab
        if os.environ.get("GRAVA"): open(P+arq,"w",encoding="utf-8").write(s); print("gravado",arq)
