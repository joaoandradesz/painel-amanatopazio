# -*- coding: utf-8 -*-
"""Aba Controles do painel (Joao, 27/12/2026): credito Amana x Topazio e adiantamentos da Amana.
Le as DUAS PLANILHAS de Claude VS, que ja saem do Omie com as proprias travas: o numero da tela e o da planilha.
A pagina e publica: nome de hospede, observacao do lancamento e CV do cartao nao vem para ca. Procura pelo numero da reserva.
Uso: rodar os dois controle_*.py de ferramentas-amana-topazio e depois python3 dre/controles_painel.py"""
import json, os, re, sys, collections
import openpyxl
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ)
from mascara import mascara
VS = os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/Claude VS/')
cr = openpyxl.load_workbook(VS + 'Controle de credito Amana x Topazio.xlsx', data_only=True)
ad = openpyxl.load_workbook(VS + 'Controle de adiantamentos Amana.xlsx', data_only=True)
L = lambda wb, aba: [r for r in wb[aba].iter_rows(min_row=5, values_only=True) if r[0] is not None]
M = lambda d: d.strftime('%Y-%m'); D = lambda d: d.strftime('%Y-%m-%d') if d else ''; n = lambda v: round(float(v or 0), 2)
lido = lambda wb: re.search(r'Omie lido em (.+?)(?:;|\.?$)', wb['Resumo']['A2'].value)[1]
nota = lambda x: ', '.join((p[-4:].lstrip('0') if len(p) > 8 else p) for p in str(x or '').split(', '))
C = {'cr': {'lido': lido(cr), 'mes': [[M(r[0])] + [n(v) for v in r[1:8]] for r in L(cr, 'Resumo') if r[0] != 'Total'],
            'rep': [[D(r[0]), n(r[1]), str(r[2] or ''), n(r[3]), r[6] or ''] for r in L(cr, 'Repasses')],
            'nf': [[str(r[0]), D(r[1]), n(r[2]), r[3], n(r[4]), n(r[5])] for r in L(cr, 'Notas da Topázio')],
            'ini': [[M(r[0])] + [n(v) for v in r[1:4]] for r in L(cr, 'Janeiro a abril') if r[0] != 'Total']},
     'ad': {'lido': lido(ad), 'dia': [ad['Resumo'][x].value[-10:] for x in ('C4', 'E4')],
            'sit': [[r[0], r[1], n(r[2]), r[3], n(r[4])] for r in L(ad, 'Resumo')],
            'mes': [[M(r[0])] + [n(v) for v in r[1:5]] for r in L(ad, 'Mês a mês')],
            'res': [[str(r[0]), D(r[2]), D(r[3])] + [n(v) for v in r[4:8]] + [r[8] or ''] + [n(v) for v in r[9:13]] + [r[13] or '', r[14] or ''] for r in L(ad, 'Por reserva')],
            'sem': [[D(r[0]), r[3], n(r[1]), n(r[2])] for r in L(ad, 'Sem reserva')],
            'nrc': [[D(r[0]), str(r[2]), n(r[1]), r[4], r[5]] for r in L(ad, 'Recibo sem dinheiro')],
            'apu': [[str(r[0]), D(r[2]), D(r[3]), n(r[6]), n(r[7]), r[8] or '', r[9] or 'a apurar'] for r in L(ad, 'Canceladas a apurar') if r[0] != 'Total']}}
# ---- trava: cada numero clicavel e a soma da lista que ele abre
def bate(o, a, b): assert abs(a - b) < .02, (o, round(a, 2), round(b, 2))
c, a = C['cr'], C['ad']; s = lambda L, i, k=None, j=0: sum(x[i] for x in L if k is None or x[j][:7] == k)
for m in c['mes']: bate('repasse ' + m[0], s(c['rep'], 1, m[0]), m[1]); bate('sem nota ' + m[0], s(c['rep'], 3, m[0]), m[3]); bate('notas ' + m[0], s(c['nf'], 2, m[0], 1), m[6])
bate('falta faturar', sum(m[5] for m in c['mes']), c['mes'][-1][7]); bate('abatido', sum(m[4] for m in c['mes']), s(c['nf'], 5))
iso = lambda d: '-'.join(d.split('/')[::-1])
for k, (cq, cv, cs, ct) in enumerate(((1, 2, 6, 7), (3, 4, 11, 12))):
    lin = {x[0]: x for x in a['sit']}
    for x in a['sit']:
        if x[0] in ('Adiantamento de hóspedes', 'Total', 'Dinheiro sem reserva identificada'): continue
        g = [r for r in a['res'] if r[ct] == x[0]]; assert len(g) == x[cq], x; bate(x[0], s(g, cs), x[cv])
    bate('adiantamento', a['sit'][0][cv] + a['sit'][1][cv], a['sit'][2][cv]); assert a['sit'][2][0] == 'Adiantamento de hóspedes'
    bate('sem reserva', sum(x[2] - x[3] for x in a['sem'] if x[0] <= iso(a['dia'][k])), lin['Dinheiro sem reserva identificada'][cv])
    bate('total', sum(x[cv] for x in a['sit'][2:-1]), a['sit'][-1][cv])
for r in a['res']: bate('reserva ' + r[0], r[3] - r[4] - r[5], r[6]); bate('reserva ' + r[0], r[8] - r[9] - r[10], r[11])
res = {r[0]: r for r in a['res']}; [bate('cancelada ' + x[0], x[4], res[x[0]][11]) for x in a['apu']]
assert {r[0] for r in a['res'] if r[12] == a['sit'][1][0]} <= {x[0] for x in a['apu']}, 'cancelada fora da lista a apurar'
bate('novembro', a['mes'][-1][3], a['sit'][2][2])
txt = json.dumps(C, ensure_ascii=False, separators=(',', ':')); assert mascara(C) == C and '<' not in txt
nomes = {str(r[i]).upper() for w, i in (('Por reserva', 1), ('Sem reserva', 7), ('Recibo sem dinheiro', 3), ('Notas', 4)) for r in L(ad, w) if r[i] and len(str(r[i])) > 6}
assert not [x for x in nomes if x in txt.upper()], 'nome de hospede na pagina'

CSS = '''<style>
.ctab{display:inline-flex;gap:4px;background:#EEF0F4;padding:4px;border-radius:10px;margin-bottom:20px}
.ctab button{font-family:'Plus Jakarta Sans';font-size:13px;font-weight:700;border:0;background:none;color:#4B5563;padding:9px 16px;border-radius:7px;cursor:pointer}
.ctab button.on{background:var(--navy);color:#fff}
.ctl h3{font-family:'Plus Jakarta Sans';font-size:15px;font-weight:700;margin:28px 0 10px}
.ctl .xtbl td.k,#cellModalBody .xtbl td.k{color:#1F2937;font-weight:600;white-space:nowrap}
.ctl .lk{font:inherit;color:inherit;background:none;border:0;border-bottom:1px dashed #9AA1AE;cursor:pointer;padding:0}
.ctl .lk:hover{color:var(--orange);border-color:var(--orange)}
.ctl tr.tot td,#cellModalBody tr.tot td{background:#F6F7F9;font-weight:800;border-top:1px solid #FDBA74}
.ctl .xtbl td.tx{color:#1F2937;min-width:280px;white-space:normal}
.ctl .tbl-wrap{margin:0}.ctl .kpi-row{margin:0 0 6px}
.cbus{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.cbus input{font:inherit;font-size:14px;padding:10px 14px;border:1px solid #C9CED8;border-radius:9px;width:230px}
body.socios #controles,body.socios .nav-links a[href="#controles"]{display:none}
@media(max-width:720px){.ctab{display:flex}.ctab button{flex:1;padding:9px 8px;font-size:12px}.ctl .xtbl td,.ctl .xtbl th{padding:8px 9px}.cbus input{width:100%}}
</style>'''
SECAO = '''<section id="controles" class="sec-alt"><div class="wrap ctl">
  <div class="sec-head"><div class="k">Posição acumulada</div><h2>Controles <span class="light">de crédito e adiantamento</span></h2>
  <p class="lede">O que já foi pago e ainda não tem nota. Estes saldos não entram na DRE nem mudam com o mês escolhido acima.</p></div>
  <div class="ctab" role="tablist"><button role="tab" data-c="cr" onclick="ctlAba('cr')">Crédito Amana × Topázio</button><button role="tab" data-c="ad" onclick="ctlAba('ad')">Adiantamentos da Amana</button></div>
  <div id="ctlB"></div>
</div></section>'''
JS = r'''<script>
(function(){
const C=__DADOS__;
const f=v=>Math.abs(v)<.005?'–':v.toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2});
const ms=k=>['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'][+k.slice(5,7)-1]+'/'+k.slice(2,4);
const dt=d=>d?d.slice(8,10)+'/'+d.slice(5,7)+'/'+d.slice(0,4):'–';
const S=(L,i)=>L.reduce((a,x)=>a+x[i],0);
const N=v=>`<td class="v${v<-.005?' neg':''}">${f(v)}</td>`, T=v=>`<td class="k">${v||'–'}</td>`;
const lk=(v,t,a,b)=>Math.abs(v)<.005?'<td class="v">–</td>':`<td class="v${v<0?' neg':''}"><button class="lk" onclick="ctlVer('${t}','${a}','${b||''}')">${f(v)}</button></td>`;
const tab=(cab,lin)=>'<div class="tbl-wrap"><table class="xtbl"><thead><tr>'+cab.map(c=>c[0]==='<'?`<th class="l">${c.slice(1)}</th>`:`<th>${c}</th>`).join('')+'</tr></thead><tbody>'+lin.join('')+'</tbody></table></div>';
const tr=(c,t)=>`<tr${t?' class="tot"':''}>${c.join('')}</tr>`;
const kpi=(l,v,d,a)=>`<div class="kpi${a?' accent':''}"><div class="lab">${l}</div><div class="v">${f(v)}</div><div class="d">${d}</div></div>`;
const c=C.cr,a=C.ad;
function credito(){
  const u=c.mes[c.mes.length-1],R=c.rep.filter(x=>x[3]>.005),ex=c.nf.filter(x=>x[5]>.005),P=c.nf.filter(x=>/papel/i.test(x[3]));
  return '<div class="kpi-row">'+kpi('Falta faturar',u[7],'posição de '+c.lido,1)+kpi('Repassado sem nota própria',S(R,3),'desde maio de 2026')+kpi('Abatido por nota extra',S(ex,5),ex.length+' notas: '+ex.map(x=>x[0]).join(', '))+'</div>'+
  '<p class="repnote">'+(P.length?'Maio inclui '+P.length+' notas em papel do talão da Topázio, que somam '+f(S(P,2))+' e ainda não estão no Omie. ':'')+'Cada repasse da Amana soma e cada nota da Topázio abate. A nota sem repasse do mesmo valor é a “nota extra”: ela abate o crédito mais antigo. Parte do saldo pode ser hospedagem que ainda vai acontecer.</p>'+
  '<h3>Mês a mês</h3>'+tab(['<Mês do repasse','Repassado','Com nota própria','Sem nota própria','Já abatido','Falta faturar','Notas emitidas no mês','Saldo no fim do mês'],
   c.mes.map(m=>tr([T(ms(m[0])),lk(m[1],'rep',m[0]),N(m[2]),lk(m[3],'rep',m[0],'1'),N(m[4]),N(m[5]),lk(m[6],'nfT',m[0]),N(m[7])])).concat(tr([T('Total')].concat([1,2,3,4,5,6].map(i=>N(S(c.mes,i))),N(u[7])),1)))+
  '<h3>Notas que abateram crédito antigo</h3>'+tab(['<Nota','<Emissão','<Período escrito na nota','Valor da nota','Abateu'],
   ex.map(x=>tr([T(x[0]),T(dt(x[1])),T(x[3]),N(x[2]),N(x[5])])).concat(tr([T('Total'),'<td></td>','<td></td>',N(S(ex,2)),N(S(ex,5))],1)))+
  '<h3>Janeiro a abril, fora do saldo</h3>'+tab(['<Mês','Repassado','Faturado','Diferença'],
   c.ini.map(m=>tr([T(ms(m[0])),N(m[1]),N(m[2]),N(m[3])])).concat(tr([T('Total'),N(S(c.ini,1)),N(S(c.ini,2)),N(S(c.ini,3))],1)))+
  '<p class="repnote">Falta saber quanto havia de crédito ou de nota adiantada em 2025. O Omie começa em janeiro de 2026.</p>';}
function adiant(){
  const s=a.sit,h=s[2],q=(v,i)=>`<td class="v">${v==null?'':v}</td>`;
  return '<div class="kpi-row">'+kpi('Adiantamento em '+a.dia[0],h[2],h[1]+' reservas',1)+kpi('Hospedagem futura',s[0][2],s[0][1]+' reservas')+kpi('Cancelada, não devolvida',s[1][2],s[1][1]+' reservas')+kpi('Adiantamento em '+a.dia[1],h[4],h[3]+' reservas')+'</div>'+
  '<p class="repnote">É o que o hóspede já pagou e ainda não virou hospedagem. Só entra dinheiro com prova no portal da GetNet ou no banco. Quem emite a nota ao hóspede é a Amana.</p>'+
  '<h3>Procurar uma reserva</h3><div class="cbus"><input id="ctlQ" inputmode="numeric" placeholder="Número da reserva" aria-label="Número da reserva" oninput="ctlBusca(this.value)"></div><div id="ctlR"></div>'+
  '<h3>Posição por situação</h3>'+tab(['<Situação','Reservas','Em '+a.dia[0],'Reservas','Em '+a.dia[1]],
   s.map((x,i)=>tr([T(x[0]),q(x[1]),i===2||i===s.length-1?N(x[2]):lk(x[2],'sit',i,'0'),q(x[3]),i===2||i===s.length-1?N(x[4]):lk(x[4],'sit',i,'1')],i===2||i===s.length-1)))+
  '<p class="repnote">As linhas abaixo do adiantamento são pontos a conferir e não somam nele. Há também <button class="lk" onclick="ctlVer(\'nrc\',\'\')">'+a.nrc.length+' recibos sem dinheiro localizado</button>, que ficam fora da conta.</p>'+
  '<h3>Fim de cada mês</h3>'+tab(['<Mês','Hospedagem futura','Cancelada, não devolvida','Adiantamento','Pago em 2025, visto só pela nota'],a.mes.map(m=>tr([T(ms(m[0])),N(m[1]),N(m[2]),N(m[3]),N(m[4])])))+
  '<p class="repnote">Até outubro falta o que foi pago em 2025: o relatório do Erbon começa em janeiro de 2026. Omie lido em '+a.lido+'.</p>'+
  '<h3>Reservas canceladas a apurar, uma a uma, em '+a.dia[1]+'</h3>'+tab(['<Reserva','<Check-in','<Cancelada em','Recebido','Falta devolver ou justificar','<O que já se sabe','<O que houve'],
   a.apu.map(x=>tr([T(x[0]),T(dt(x[1])),T(dt(x[2])),N(x[3]),N(x[4]),`<td class="l tx">${x[5]||'–'}</td>`,T(x[6])])).concat(tr([T(a.apu.length+' reservas'),'<td></td>','<td></td>',N(S(a.apu,3)),N(S(a.apu,4)),'<td></td>','<td></td>'],1)))+
  '<p class="repnote">Pode ser remarcação, crédito para usar depois ou multa por cancelamento fora do prazo. Enquanto não há resposta, o valor continua no adiantamento.</p>';}
const tRes=(L,k)=>{const o=k*5;return tab(['<Reserva','<Check-in','<Check-out','Recebido','Devolvido','Nota','Saldo','<Situação'],L.map(r=>tr([T(r[0]),T(dt(r[1])),T(dt(r[2])),N(r[3+o]),N(r[4+o]),N(r[5+o]),N(r[6+o]),T(r[7+o])])).concat(tr([T(L.length+(L.length===1?' linha':' linhas')),'<td></td>','<td></td>',N(S(L,3+o)),N(S(L,4+o)),N(S(L,5+o)),N(S(L,6+o)),'<td></td>'],1)));};
const simples=(cab,L,g,i)=>tab(cab,L.map(g).concat(tr([T(L.length+(L.length===1?' linha':' linhas'))].concat(cab.slice(1).map((_,j)=>j===i-1?N(S(L,L._v)):'<td></td>')),1)));
window.ctlVer=function(t,k,o){let h,H; const de=(L,i)=>L.filter(x=>x[i].slice(0,7)===k);
  if(t==='rep'){const L=de(c.rep,0).filter(x=>!o||x[3]>.005);h=(o?'Repasses sem nota própria · ':'Repasses da Amana para a Topázio · ')+ms(k);
    H=tab(['<Data','Valor','<Nota própria','Sem nota própria','<Observação'],L.map(x=>tr([T(dt(x[0])),N(x[1]),T(x[2]),N(x[3]),T(x[4])])).concat(tr([T('Total'),N(S(L,1)),'<td></td>',N(S(L,3)),'<td></td>'],1)));}
  else if(t==='nfT'){const L=de(c.nf,1);h='Notas da Topázio · '+ms(k);
    H=tab(['<Nota','<Emissão','<Período escrito na nota','Valor','Com repasse próprio','Abateu crédito antigo'],L.map(x=>tr([T(x[0]),T(dt(x[1])),T(x[3]),N(x[2]),N(x[4]),N(x[5])])).concat(tr([T('Total'),'<td></td>','<td></td>',N(S(L,2)),N(S(L,4)),N(S(L,5))],1)));}
  else if(t==='nrc'){const L=a.nrc.slice();L._v=2;h='Recibos sem dinheiro localizado';H=simples(['<Data','<Reserva','Valor','<Forma no Erbon','<Motivo'],L,x=>tr([T(dt(x[0])),T(x[1]),N(x[2]),T(x[3]),T(x[4])]),2);}
  else{const x=a.sit[k],z=+o;h=x[0]+' · '+a.dia[z];
    if(+k===a.sit.length-2){const fim=a.dia[z].split('/').reverse().join('-'),L=a.sem.filter(y=>y[0]<=fim).map(y=>[y[0],y[1],y[2],y[3],y[2]-y[3]]);
      H=tab(['<Data','<Conta','Entrou','Devolvido','Saldo'],L.map(y=>tr([T(dt(y[0])),T(y[1]),N(y[2]),N(y[3]),N(y[4])])).concat(tr([T(L.length+' linhas'),'<td></td>',N(S(L,2)),N(S(L,3)),N(S(L,4))],1)));}
    else H=tRes(a.res.filter(r=>r[7+z*5]===x[0]),z);}
  document.getElementById('cellModalTitle').textContent=h;document.getElementById('cellModalBody').innerHTML=H;document.getElementById('cellModal').classList.add('open');};
window.ctlBusca=function(q){q=q.trim();const el=document.getElementById('ctlR');if(q.length<2){el.innerHTML='';return;}
  const L=a.res.filter(r=>r[0].split(' / ').some(p=>p.indexOf(q)===0)).slice(0,20);
  el.innerHTML=L.length?tRes(L,1):'<p class="repnote">Nenhuma reserva com esse número.</p>';};
window.ctlAba=function(k){document.querySelectorAll('.ctab button').forEach(b=>{b.classList.toggle('on',b.dataset.c===k);b.setAttribute('aria-selected',b.dataset.c===k);});document.getElementById('ctlB').innerHTML=k==='cr'?credito():adiant();};
ctlAba('cr');
})();
</script>'''.replace('__DADOS__', txt)
arq = RAIZ + '/index.html'; h = open(arq, encoding='utf-8').read()
def bloco(h, nome, novo, ancora, antes=True):
    i, f = '<!-- %s:ini -->' % nome, '<!-- %s:fim -->' % nome; novo = i + novo + f
    if i in h: a, b = h.index(i), h.index(f) + len(f); return h[:a] + novo + h[b:]
    assert h.count(ancora) == 1, (nome, h.count(ancora)); return h.replace(ancora, novo + ancora)
h = bloco(h, 'controles-secao', CSS + SECAO, '<footer class="foot">'); h = bloco(h, 'controles-js', JS, '</body>')
if '<a href="#controles">' not in h: x = '<a href="#mudou">O que mudou</a>'; assert h.count(x) == 1; h = h.replace(x, x + '<a href="#controles">Controles</a>')
open(arq, 'w', encoding='utf-8').write(h)
print('aba Controles: falta faturar %.2f | adiantamentos %.2f | %d KB' % (c['mes'][-1][7], a['sit'][2][2], len(txt) // 1024))
