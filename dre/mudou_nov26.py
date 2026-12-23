# -*- coding: utf-8 -*-
"""23/12/2026 (Joao): "ter uma nocao melhor do que aconteceu no mes pra ocasionar o resultado".
   Bloco "O que mudou no mes": categoria contra categoria com o mes anterior, calculado na tela da propria
   DRE e dos lancamentos. E vendas por canal de nov/26 da Topazio, pela planilha de faturamento por reserva
   (87 reservas com check-out no mes, 573.415,59). Ocupacao, RevPar e cancelamento de nov dependem do
   Relatorio Comercial do mes, que nao chegou: ficam sem dado e a tela diz. Idempotente."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from consolida import carrega
P=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
CANAL={"DIRETA":188719.00,"BOOKING":176165.32,"SITE":100611.58,"EXPEDIA":76657.90,"OUTROS":12015.54,"ORINTER":7756.88,"BESTBUY":7284.51,"AZUL":4204.86}
assert round(sum(CANAL.values()),2)==573415.59
NOV={"vendas":{k:round(100*v/573415.59,1) for k,v in CANAL.items()},"nota":"Novembro: planilha de faturamento por reserva, 87 reservas com check-out no mês (R$ 573.415,59)."}
CSS=""".mudg{display:grid;grid-template-columns:1fr 1fr;gap:26px;margin-bottom:26px}.mudg>div{min-width:0}
.mudg h3,.mudh{font-family:'Plus Jakarta Sans';font-size:15px;font-weight:700;margin:0 0 10px}
.mudt td{vertical-align:top}.mudt td.v b{font-weight:800}.mudt .mq{display:block;font-size:11.5px;color:#6B7280;line-height:1.45;margin-top:2px}
.mudt th:not(.l){text-align:right}.xtbl.mudt td.neg{color:#C0392B}.xtbl.mudt td.pos{color:#0B7A57}.nav-links a{white-space:nowrap}
@media(max-width:1480px){.nav-links{gap:0}.nav-links a{padding-left:8px;padding-right:8px;font-size:12.5px}}
@media(max-width:1320px){.nav-links a{padding-left:5px;padding-right:5px;font-size:11.5px}.entsw button{padding-left:10px;padding-right:10px;font-size:12px}}
@media(max-width:1120px){.nav-links a{padding-left:4px;padding-right:4px;font-size:10.5px}.entsw button{padding-left:8px;padding-right:8px;font-size:11px}}
@media(max-width:720px){#orcado .wrap{overflow-x:auto}}
.mudt tr.tot td{background:#F6F7F9;font-weight:800;border-top:1px solid #FDBA74}
@media(max-width:1080px){.mudg{grid-template-columns:1fr}}
@media(max-width:720px){.mudt th:nth-child(2),.mudt td:nth-child(2){display:none}.mudt td{padding:8px 9px}}
"""
SEC="""<section id="mudou"><div class="wrap">
  <div class="sec-head"><div class="k">O mês contra o anterior</div><h2 id="mudT">O que mudou <span class="light">no mês</span></h2></div>
  <div id="mudB"></div>
</div></section>

"""
JS=r"""/* ===== o que mudou no mes: DRE categoria a categoria contra o mes anterior.
   Nome de fornecedor so em conta que nao e de pessoa nem de hospede. ===== */
const MUD_G=[['receita','Receita bruta'],['deducoes','Deduções e taxa de cartão'],['custos','Custos dos serviços'],['pessoaldir','Pessoal direto'],
  ['comercial','Despesas comerciais'],['admin','Despesas administrativas'],['pessoal','Pessoal indireto'],['recfin','Receitas financeiras'],['despfin','Despesas financeiras']];
const MUD_P=/vari[aá]vel|sal[aá]rio|labore|f[ée]rias|13|oia|extra|freelanc|comiss|moradia|alojamento|rescis|premia|pessoal|aux[ií]lio|ajuda|consult|bolsa|est[aá]gi|gestor|prestador|adiantamento|inss|fgts/i;
const mudN=n=>String(n||'sem nome').split(' · ')[0].trim().toLowerCase().replace(/(^|[\s.\/&-])([a-zà-ú])/g,(_,a,b)=>a+b.toUpperCase()).replace(/( (Ltda|Lt|Me|Epp|S\.?a|Eireli)\.?)+$/i,'');
const mudV=v=>{const r=Math.round(v);return (r<0?'-':'')+Math.abs(r).toLocaleString('pt-BR')}, mudS=v=>(Math.round(v)>0?'+':'')+mudV(v);
function renderMudou(){
  const el=document.getElementById('mudB'), T=document.getElementById('mudT'); if(!el)return;
  const ms=MD(), mk=isT()?ms[ms.length-1]:+MES, i=ms.indexOf(mk), an=ms[i-1];
  if(i<1){T.innerHTML='O que mudou <span class="light">no mês</span>';
    el.innerHTML='<p class="repnote">'+(temDre(MES)?'Sem mês anterior para comparar neste ano.':'A DRE de '+mesLongo(MES)+' ainda não foi fechada: o custo do mês está entrando no Omie.')+'</p>';return;}
  T.innerHTML='De '+MLL[an]+' para '+MLL[mk]+': <span class="light">o que fez o resultado mudar</span>';
  const A=dreCascade(String(an)), B=dreCascade(String(mk)), L=[];
  MUD_G.forEach(([b,rot])=>{const a=(A.B[b]||{}).cats||{}, c=(B.B[b]||{}).cats||{};
    [...new Set([...Object.keys(a),...Object.keys(c)])].forEach(k=>{const x=a[k]||0,y=c[k]||0,d=y-x; if(Math.abs(d)<.5)return;
      const nm=cleanCat(k), ta=txOf(nm,String(an),false).filter(t=>Math.abs(t.v)>.004), tb=txOf(nm,String(mk),false).filter(t=>Math.abs(t.v)>.004); let q='';
      if(!y)q='sem lançamento em '+MLL[mk];
      else if(!SOCIOS&&!['receita','pessoaldir','pessoal'].includes(b)&&!MUD_P.test(nm)){const o={};
        tb.forEach(t=>o[t.p]=(o[t.p]||0)+t.v);ta.forEach(t=>o[t.p]=(o[t.p]||0)-t.v);
        q=Object.entries(o).filter(([n,v])=>n&&v*d>0&&Math.abs(v)>=Math.abs(d)*.15).sort((m,n)=>Math.abs(n[1])-Math.abs(m[1])).slice(0,3).map(([n,v])=>mudN(n)+' '+mudS(v)).join(' · ');}
      if(!q&&(ta.length||tb.length))q=ta.length+' lançamento'+(ta.length===1?'':'s')+' → '+tb.length;
      L.push({nm,k,rot,x,y,d,q,n:tb.length});});});
  const lista=(t,f,c)=>{const X=L.filter(f).sort((m,n)=>Math.abs(n.d)-Math.abs(m.d)), R=X.slice(8);
    return `<div><h3>${t}</h3><table class="xtbl mudt"><thead><tr><th class="l">Categoria</th><th>${ML[an]}</th><th>${ML[mk]}</th><th>Efeito</th></tr></thead><tbody>`+
    X.slice(0,8).map(x=>`<tr><td><b>${x.nm}</b><span class="mq">${x.rot}${x.q?' · '+x.q:''}</span></td><td class="v">${mudV(x.x)}</td>`+
      `<td class="v${!SOCIOS&&x.n&&!SEM_DET.has(x.nm)?' xcell" data-dre="1" data-cat="'+x.nm.replace(/"/g,'&quot;')+'" data-mk="'+mk:''}">${mudV(x.y)}</td><td class="v ${c}"><b>${mudS(x.d)}</b></td></tr>`).join('')+
    (R.length?`<tr><td>Outras ${R.length} categorias</td><td></td><td></td><td class="v ${c}">${mudS(R.reduce((a,x)=>a+x.d,0))}</td></tr>`:'')+
    `<tr class="tot"><td>Soma</td><td></td><td></td><td class="v">${mudS(X.reduce((a,x)=>a+x.d,0))}</td></tr></tbody></table></div>`;};
  const lin=(t,x,y,c)=>`<tr${c?' class="tot"':''}><td>${t}</td><td class="v">${mudV(x)}</td><td class="v">${mudV(y)}</td><td class="v ${NC(Math.round(y-x))}">${mudS(y-x)}</td></tr>`;
  let H='';MUD_G.forEach(([b,rot])=>{const x=(A.B[b]||{total:0}).total,y=(B.B[b]||{total:0}).total;if(Math.abs(x)>=.5||Math.abs(y)>=.5)H+=lin(rot,x,y);if(b==='pessoal')H+=lin('EBITDA',A.ebitda,B.ebitda,1);});
  el.innerHTML='<div class="mudg">'+lista('O que mais pesou contra',x=>x.d<0,'neg')+lista('O que mais ajudou',x=>x.d>0,'pos')+'</div>'+
    `<h3 class="mudh">A conta, grupo a grupo</h3><table class="xtbl mudt"><thead><tr><th class="l">Linha da DRE</th><th>${ML[an]}</th><th>${ML[mk]}</th><th>Efeito</th></tr></thead><tbody>${H}${lin('Lucro líquido',A.ll,B.ll,1)}</tbody></table>`+
    '<p class="repnote">Valores em reais, por competência, contra o mês imediatamente anterior. Efeito negativo é custo que subiu ou receita que caiu. Investimento, empréstimo e item não operacional ficam fora desta conta.'+
    (SOCIOS?'':' Clique no valor do mês para abrir os lançamentos.')+(emAnd(mk)?' <b>'+MLL[mk].replace(/^./,c=>c.toUpperCase())+' ainda tem lançamento a entrar</b>: categoria menor ou zerada pode ser documento que falta, e não economia.':'')+'</p>';
}
"""
def troca(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:70]); return s.replace(a,b)
for arq in ("index.html","socios.html"):
    s,a,b,D=carrega(P+arq); pre,pos=s[:a],s[b:]
    D["canal_mes"]["11"]=NOV
    if 'id="mudou"' not in pre:
        i=pre.rindex("</style>",0,pre.index("<body")) if "<body" in pre else pre.index("</style>"); pre=pre[:i]+CSS+pre[i:]
        alvo='<div class="wrap"><div class="kpis" id="kpis"></div></div>\n\n'; pre=troca(pre,alvo,alvo+SEC)
        pre=troca(pre,'<a href="#geral" class="on">Visão geral</a>','<a href="#geral" class="on">Visão geral</a><a href="#mudou">O que mudou</a>')
        pos=troca(pos,"function renderMonth(){renderKpis();","function renderMonth(){renderKpis();renderMudou();")
        pos=troca(pos,"/* tendencia: compara o mes com o anterior.",JS+"\n/* tendencia: compara o mes com o anterior.")
        pos=troca(pos,"function openCell(cat,mk){","function openCell(cat,mk,dre){")
        pos=troca(pos,"txBoxInner(cat,REGIME!=='caixa',mk);","txBoxInner(cat,dre||REGIME!=='caixa',mk,dre?false:undefined);")
        pos=troca(pos,"openCell(td.getAttribute('data-cat'),td.getAttribute('data-mk'));","openCell(td.getAttribute('data-cat'),td.getAttribute('data-mk'),td.hasAttribute('data-dre'));")
        pos=troca(pos,"if(Object.keys(o).length) bar(o,el);","if(Object.keys(o).length){bar(o,el);if(CM.nota)document.getElementById(el).insertAdjacentHTML('beforeend','<p class=\"repnote\">'+CM.nota+'</p>');}")
        pos=troca(pos,"      `<div class=\"barrow\"><span class=\"barlab\">${n}</span><span class=\"bartrack\"><i style=\"width:${mx?100*v/mx:0}%\"></i></span><span class=\"barval\">${v}%</span></div>`","      `<div class=\"barrow\"><span class=\"barlab\">${n}</span><span class=\"bartrack\"><i style=\"width:${mx?100*v/mx:0}%\"></i></span><span class=\"barval\">${String(v).replace('.',',')}%</span></div>`")
        pos=troca(pos,"Em Canceladas a leitura é invertida: subir é ruim.`;","Em Canceladas a leitura é invertida: subir é ruim.`+(!isT()&&!temC(MES)&&temDre(MES)?` <b>Ocupação, ticket, RevPar, hóspedes, noites, reservas e cancelamento de ${mesLongo(MES)} dependem do Relatório Comercial do mês, que ainda não veio.</b>`:'');")
        pos=troca(pos,"  tabela(document.getElementById('rsm'),'Indicadores mês a mês'","  bloco('O que mudou no mês','Categoria a categoria, contra o mês anterior',[cl('#mudB .mudg'),cl('#mudB > table'),cl('#mudB > .repnote')]);\n  tabela(document.getElementById('rsm'),'Indicadores mês a mês'") if arq=="index.html" or "tabela(document.getElementById('rsm'),'Indicadores mês a mês'" in pos else pos
    open(P+arq,"w",encoding="utf-8").write(pre+json.dumps(D,ensure_ascii=False)+pos); print(arq,'ok')
