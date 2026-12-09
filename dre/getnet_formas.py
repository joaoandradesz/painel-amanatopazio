# -*- coding: utf-8 -*-
"""Formas de pagamento GetNet no DFC (Joao/Tiago, 09/12/2026) e ressalva de nov/26 atualizada.
Roda depois do refaz_caixa_mes.py:  python3 dre/getnet_formas.py
Out/26: arquivo de vendas GetNet do Drive (getnet_formas_out26.json, bruto). Nov/26: repasses GetNet no
extrato Santander c/c de nov/26 (liquido) -- o arquivo GetNet de nov ainda nao esta no Drive."""
import json,sys,collections
import os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
F=json.load(open(P+'dre/getnet_formas_out26.json'))
def itens_file(emp):
    out=[]
    for k,(q,v,t) in F[emp].items():
        mod,band=k.split('|'); out.append([mod if mod!='PIX' else 'PIX',band if band!='PIX' else '',q,v,t])
    return sorted(out,key=lambda x:-x[3])
# nov: repasses GetNet no extrato Santander (liquido), contados em getnet/santander_cc_nov_*.xlsx
NOV={'amana':[['Crédito','Mastercard',24,270131.63,None],['Crédito','Visa',20,103131.90,None],['Crédito','Amex',1,22538.31,None],['Crédito','Elo',4,6946.39,None]],
     'topazio':[['Crédito','Visa',12,5828.47,None],['Crédito','Mastercard',14,2358.34,None],['Crédito','Amex',3,2361.58,None],
                ['Débito','Maestro (Mastercard)',5,896.22,None],['Débito','Visa Electron',3,514.28,None],['Débito','Elo',1,31.33,None]]}
G={}
for e in ('amana','topazio'):
    G[e]={'10':{'fonte':'arquivo GetNet de vendas de out/26 (Drive), valor bruto por data da venda','base':'bruto','itens':itens_file(e)},
          '11':{'fonte':'arquivo GetNet de nov/26 ainda não está no Drive: repasses GetNet no extrato Santander de nov/26, valor líquido por data do crédito','base':'líquido','itens':sorted(NOV[e],key=lambda x:-x[3])}}
G['consol']={}
for m in ('10','11'):
    acc=collections.OrderedDict()
    for e in ('amana','topazio'):
        for mod,b,q,v,t in G[e][m]['itens']:
            k=(mod,b); a=acc.setdefault(k,[mod,b,0,0.0,None if t is None else 0.0]); a[2]+=q; a[3]=round(a[3]+v,2)
            if t is not None: a[4]=round((a[4] or 0)+t,2)
    G['consol'][m]={'fonte':G['amana'][m]['fonte'],'base':G['amana'][m]['base'],'itens':sorted(acc.values(),key=lambda x:-x[3])}
JS=r'''
/* Formas de pagamento GetNet (Tiago e Joao, 09/12/2026): abre a linha "Cartao · GetNet" pelo arquivo da GetNet
   (D.getnet_formas). Base propria (venda/bruto ou repasse/liquido): mostra a composicao, nao soma no DFC. */
function gnFormas(){const G=((D.getnet_formas||{})[CUR]||{})[String(MES)];if(!G||!G.itens||!G.itens.length)return '';
  const tot=G.itens.reduce((a,x)=>a+x[3],0);const pc=x=>(x/tot*100).toFixed(1).replace('.',',')+'%';
  let H=`<tr class="x-catrow lvl2 noclick"><td><span class="ic none"></span><i>Cartão · GetNet por forma de pagamento</i> <small class="dim">(${G.fonte})</small></td><td class="v">${fmt(tot)}</td><td class="av dim">100%</td><td class="c"></td></tr>`;
  const mods={};G.itens.forEach(x=>{mods[x[0]]=(mods[x[0]]||0)+x[3];});
  Object.entries(mods).sort((a,b)=>b[1]-a[1]).forEach(([m,v])=>{H+=`<tr class="x-catrow lvl2 noclick"><td style="padding-left:34px"><span class="ic none"></span>${m}</td><td class="v">${fmt(v)}</td><td class="av dim">${pc(v)}</td><td class="c"></td></tr>`;
    G.itens.filter(x=>x[0]===m&&x[1]).forEach(x=>{H+=`<tr class="x-catrow lvl2 noclick"><td style="padding-left:52px;color:#6b7280"><span class="ic none"></span>${x[1]} · ${x[2]} ${G.base==='líquido'?(x[2]===1?'repasse':'repasses'):(x[2]===1?'venda':'vendas')}${x[4]!=null?' · taxa '+fmt(Math.abs(x[4])):''}</td><td class="v" style="color:#6b7280">${fmt(x[3])}</td><td class="av dim">${pc(x[3])}</td><td class="c"></td></tr>`;});});
  return H;}
'''
A1="const RESSALVA_AND={'11':'Santander c/c da Amana: saldo do Omie R$ -291.655,04 em 30/11 — extrato do banco ainda não recebido, saldo não conferido'};"
B1="const RESSALVA_AND={'11':'Santander c/c da Amana: saldo do Omie R$ -3.095,78 em 30/11 (Omie lido em 09/12/2026); no extrato do banco faltam no Omie um PIX recebido de R$ 4.068,48 (30/11) e R$ 4,73 de rendimento da ContaMax, e o repasse GetNet de R$ 972,70 (26/11) está lançado duas vezes'};"
A2=" <b>Mês em andamento</b> — é o caixa como está no Omie em 01/12/2026, ainda sem conciliar com os extratos do mês. Na Amana, a conta corrente do Santander fecha em -R$ 291.655,04, quando no extrato ela zera todo dia pela varredura: faltam as entradas do mês. As aplicações ficam com o saldo do Omie até chegar o extrato de investimentos."
B2=(" <b>Mês em andamento</b> — é o caixa como está no Omie em 09/12/2026, já com a varredura de novembro do Santander (a versão anterior, de 01/12, não tinha os repasses GetNet e PIX que entraram na conta corrente; por isso o recebimento de hospedagem da Amana aparecia com R$ 215.231,00 e agora fecha em R$ 491.829,84). "
    "Na Amana, a conta corrente do Santander fecha em -R$ 3.095,78: contra o extrato do banco, faltam no Omie um PIX recebido de R$ 4.068,48 (30/11) e R$ 4,73 de rendimentos da ContaMax, e o repasse GetNet de R$ 972,70 de 26/11 está lançado duas vezes (o recebimento de R$ 1.000,00 de Renan Canuto Silva, parcela 4/6, aparece de novo como 1/1). "
    "A conta GetNet da Amana começa novembro em -R$ 2.312,20 no Omie (no painel, outubro fechou em zero): houve alteração em outubro depois da publicação. As aplicações ficam com o saldo do Omie até chegar o extrato de investimentos. "
    "Taxa de serviço de novembro pela planilha: R$ 45.159,79 sobre R$ 573.415,59 de notas (7,88%); entra separada na DRE quando novembro fechar.")
A3="  return H;}\nfunction meioLinhasM(){"
B3="  H+=gnFormas();\n  return H;}\nfunction meioLinhasM(){"
A4="/* Recebimento de vendas por meio (Tiago, 04/12/2026)"
def carrega(s):
    i=s.index("const D=");j=s.index("{",i);dep=0
    for k in range(j,len(s)):
        if s[k]=="{":dep+=1
        elif s[k]=="}":
            dep-=1
            if dep==0: return j,k+1,json.loads(s[j:k+1])
for arq in ('index.html','socios.html'):
    s=open(P+arq,encoding='utf-8').read()
    for a,b in ((A1,B1),(A2,B2),(A3,B3),(A4,JS.strip()+"\n"+A4)):
        assert s.count(a)==1,(arq,a[:50]); s=s.replace(a,b)
    j,k,D=carrega(s); D['getnet_formas']=G
    s=s[:j]+json.dumps(D,ensure_ascii=False)+s[k:]
    open(P+arq,'w',encoding='utf-8').write(s); print('ok',arq)
