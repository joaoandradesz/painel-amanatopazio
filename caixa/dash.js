let ENT='consol', SEMINTER=false, PRE='15';
const f=v=>(v==null?'—':Number(v).toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2}));
const br=d=>d.split('/').reverse().join('-');                 // 15/10/2026 -> 2026-10-15
const pt=i=>i.split('-').reverse().join('/');                 // 2026-10-15 -> 15/10/2026
const dia=i=>new Date(i+'T12:00');
const addD=(i,n)=>{const d=dia(i);d.setDate(d.getDate()+n);return d.toISOString().slice(0,10);};
const HOJE=br(D.meta.hoje), LIM=br(D.meta.fim);
let INI=HOJE, FIM=addD(HOJE,15);
function setPre(p){PRE=p;
  if(p==='15'){INI=HOJE;FIM=addD(HOJE,15);}
  else if(p==='30'){INI=HOJE;FIM=addD(HOJE,30);}
  else if(p==='60'){INI=HOJE;FIM=addD(HOJE,60);}
  else if(p==='tudo'){INI=HOJE;FIM=LIM;}
  else if(p==='mes'){const d=dia(HOJE);INI=HOJE;FIM=new Date(d.getFullYear(),d.getMonth()+1,0).toISOString().slice(0,10);}
  else if(p==='prox'){const d=dia(HOJE);INI=new Date(d.getFullYear(),d.getMonth()+1,1).toISOString().slice(0,10);
                      FIM=new Date(d.getFullYear(),d.getMonth()+2,0).toISOString().slice(0,10);}
  if(FIM>LIM)FIM=LIM; if(INI<HOJE)INI=HOJE; if(INI>FIM)INI=FIM;
  render();}
function setData(qual,v){
  if(!v)return;
  if(qual==='ini'){INI=v<HOJE?HOJE:(v>LIM?LIM:v);if(INI>FIM)FIM=INI;}
  else{FIM=v>LIM?LIM:(v<HOJE?HOJE:v);if(FIM<INI)INI=FIM;}
  PRE='';render();}
const nDias=()=>Math.round((dia(FIM)-dia(INI))/86400000)+1;
function periodoBar(){
  const bt=(p,r)=>`<button class="${PRE===p?'on':''}" onclick="setPre('${p}')">${r}</button>`;
  return `<div class="per">
    <div class="pres">${bt('15','15 dias')}${bt('30','30 dias')}${bt('60','60 dias')}${bt('mes','até o fim do mês')}${bt('prox','mês que vem')}${bt('tudo','365 dias · até '+pt(LIM))}</div>
    <div class="pdt"><label>de</label><input type="date" value="${INI}" min="${HOJE}" max="${LIM}" onchange="setData('ini',this.value)">
    <label>até</label><input type="date" value="${FIM}" min="${HOJE}" max="${LIM}" onchange="setData('fim',this.value)">
    <span class="pn">${nDias()} dias</span></div></div>`;}
const k=v=>Math.abs(v)>=1000?(v/1000).toFixed(0)+' mil':v.toFixed(0);
const sg=v=>(v>0?'+':(v<0?'−':''))+f(Math.abs(v));
const E=()=>D.ents[ENT];
const dentro=d=>{const x=br(d);return x>=INI&&x<=FIM;};
// compromisso = titulo em aberto + agenda do Omie (movimento 'Previsto'). Na
// Boldro a agenda e a maior parte: 36 compromissos de outubro que nao existem
// como titulo a vencer. Juntar aqui faz grafico, calendario, tabela, listas e
// modal pegarem os dois de uma vez.
const RXI=new RegExp((D.meta.inter_rx||'POUSADA TOPAZIO|AMANA EMPREENDIMENTOS'),'i');
const base=()=>E().itens.concat(E().agenda||[]).filter(i=>!(SEMINTER&&RXI.test(i.nome)));
const itens=()=>base().filter(i=>dentro(i.d));
const todos=()=>base();
// estimativa (estimativa.py): o que ainda nao esta no Omie. Fica FORA de base():
// grafico, tabela e KPI mostram as duas camadas lado a lado, nunca somadas escondido.
const EST=()=>(E().estimado||[]).filter(i=>!(SEMINTER&&RXI.test(i.nome)));
const estD=()=>EST().filter(i=>dentro(i.d));
const TEM=()=>(E().estimado||[]).length>0;
const esc=t=>String(t||'').replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
let _EL=[];
function serie(){
  const por={},pe={};
  todos().forEach(i=>{const a=por[i.d]||(por[i.d]=[0,0]); a[i.lado==='receber'?0:1]+=i.v;});
  EST().forEach(i=>{const a=pe[i.d]||(pe[i.d]=[0,0]); a[i.lado==='receber'?0:1]+=i.v;});
  let s=E().saldo_hoje, s2=s; const out=[]; let d=HOJE;
  while(d<=FIM){
    const p=pt(d), [e,pg]=por[p]||[0,0], [ee,pp]=pe[p]||[0,0];
    s=Math.round((s+e-pg)*100)/100; s2=Math.round((s2+e-pg+ee-pp)*100)/100;
    if(d>=INI)out.push({d:p,iso:d,lbl:p.slice(0,2),dow:['dom','seg','ter','qua','qui','sex','sáb'][dia(d).getDay()],ent:e,sai:pg,saldo:s,entE:ee,saiE:pp,saldoE:s2});
    d=addD(d,1);}
  return out;}
function kpis(S){
  const mn=S.reduce((a,b)=>b.saldo<a.saldo?b:a,S[0]), mnE=S.reduce((a,b)=>b.saldoE<a.saldoE?b:a,S[0]);
  const sm=(L,l)=>L.filter(i=>i.lado===l).reduce((a,b)=>a+b.v,0);
  return{mn,mnE,rec:sm(itens(),'receber'),pag:sm(itens(),'pagar'),recE:sm(estD(),'receber'),pagE:sm(estD(),'pagar'),
         fim:S[S.length-1].saldo,fimE:S[S.length-1].saldoE};}
function grafico(S){
  const W=1040,H=230,L=64,R=18,T=22,B=40,n=S.length;
  const vs=S.map(x=>x.saldo).concat(TEM()?S.map(x=>x.saldoE):[]), lo=Math.min(...vs), hi=Math.max(...vs);
  const pad=(hi-lo)||Math.abs(hi)||1, y0=lo-pad*0.42, y1=hi+pad*0.22;
  const X=i=>L+i*((W-L-R)/(n-1)), Y=v=>T+(y1-v)/(y1-y0)*(H-T-B);
  let g='',rot='';
  for(let i=1;i<=4;i++){const v=y0+(y1-y0)*i/5,y=Y(v);
    g+=`<line x1="${L}" y1="${y}" x2="${W-R}" y2="${y}" stroke="#E5E7EB"/><text x="${L-8}" y="${y+3}" font-size="9" fill="#9CA3AF" text-anchor="end">${k(v)}</text>`;}
  if(y0<0&&y1>0){const yz=Y(0);g+=`<line x1="${L}" y1="${yz}" x2="${W-R}" y2="${yz}" stroke="#DC2626" stroke-width="1.2" stroke-dasharray="4 3"/>`;}
  const pts=S.map((x,i)=>`${X(i).toFixed(1)},${Y(x.saldo).toFixed(1)}`).join(' ');
  const ptsE=S.map((x,i)=>`${X(i).toFixed(1)},${Y(x.saldoE).toFixed(1)}`).join(' ');
  let bars='',hot='';
  const mx=Math.max(...S.map(x=>Math.max(x.ent,x.sai)))||1, bw=Math.min(13,(W-L-R)/n*0.34);
  S.forEach((x,i)=>{const cx=X(i);
    if(x.ent){const h=(x.ent/mx)*38;bars+=`<rect x="${cx-bw-1}" y="${H-B-h}" width="${bw}" height="${h}" rx="2" fill="#059669" opacity=".8"/>`;}
    if(x.sai){const h=(x.sai/mx)*38;bars+=`<rect x="${cx+1}" y="${H-B-h}" width="${bw}" height="${h}" rx="2" fill="#DC2626" opacity=".8"/>`;}
    if(i%Math.max(2,Math.ceil(n/35))===0||i===n-1)rot+=`<text x="${cx}" y="${H-B+16}" font-size="9" fill="#6B7280" text-anchor="middle" font-weight="600">${x.lbl}</text><text x="${cx}" y="${H-B+26}" font-size="7.5" fill="#9CA3AF" text-anchor="middle">${x.dow}</text>`;
    hot+=`<rect class="hot" data-d="${x.d}" x="${cx-((W-L-R)/n)/2}" y="${T}" width="${(W-L-R)/n}" height="${H-T-B}" fill="transparent" style="cursor:pointer"><title>${x.d} · lançado ${f(x.saldo)}${TEM()?' · com estimativa '+f(x.saldoE):''}</title></rect>`;});
  const mi=S.indexOf(S.reduce((a,b)=>b.saldo<a.saldo?b:a,S[0]));
  const cx=X(mi),cy=Y(S[mi].saldo),bx=Math.min(Math.max(cx-62,L-40),W-R-124);
  return `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto">
  <defs><linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#F97316" stop-opacity=".28"/><stop offset="100%" stop-color="#F97316" stop-opacity="0"/></linearGradient></defs>
  ${g}<polygon points="${pts} ${X(n-1)},${H-B} ${L},${H-B}" fill="url(#gr)"/>
  <polyline points="${pts}" fill="none" stroke="#F97316" stroke-width="2.4" stroke-linejoin="round"/>
  ${TEM()?`<polyline points="${ptsE}" fill="none" stroke="#F97316" stroke-opacity=".55" stroke-width="2" stroke-dasharray="6 4" stroke-linejoin="round"/>`:''}
  ${bars}<circle cx="${cx}" cy="${cy}" r="4" fill="#FAFAF7" stroke="#F97316" stroke-width="2.2"/>
  <rect x="${bx}" y="${cy+16}" width="124" height="30" rx="5" fill="#0D0F1A"/>
  <text x="${bx+10}" y="${cy+28}" font-size="7.5" fill="#F97316" font-weight="700" letter-spacing="1">MENOR SALDO</text>
  <text x="${bx+10}" y="${cy+40}" font-size="12" fill="#fff" font-weight="800">${f(S[mi].saldo)}</text>
  ${rot}${hot}</svg>`;}
function semanal(S){
  // periodos longos (atalho "365 dias") o resumo vira mensal
  const sem={}, MM=S.length>366;
  S.forEach(x=>{const d=dia(x.iso); const seg=new Date(d); seg.setDate(d.getDate()-((d.getDay()+6)%7));
    const kk=MM?x.iso.slice(0,7):seg.toISOString().slice(0,10); (sem[kk]=sem[kk]||{ini:x.d,fim:x.d,ent:0,sai:0,saldo:0,est:0,saldoE:0});
    sem[kk].fim=x.d; sem[kk].ent+=x.ent; sem[kk].sai+=x.sai; sem[kk].saldo=x.saldo; sem[kk].est+=x.entE-x.saiE; sem[kk].saldoE=x.saldoE;});
  const L=Object.values(sem);
  return `<table><thead><tr><th>${MM?'Mês':'Semana'}</th><th class="n">Entradas</th><th class="n">Saídas</th><th class="n">Líquido</th><th class="n">Saldo ao fim</th>${TEM()?'<th class="n e">Estimado</th><th class="n e">Saldo c/ estimativa</th>':''}</tr></thead><tbody>
  ${L.map(w=>`<tr><td class="l">${MM?w.ini.slice(3):w.ini.slice(0,5)+' a '+w.fim.slice(0,5)}</td><td class="n ${w.ent?'vd':'dim'}">${w.ent?f(w.ent):'—'}</td>
   <td class="n ${w.sai?'vm':'dim'}">${w.sai?f(w.sai):'—'}</td><td class="n ${w.ent-w.sai>=0?'vd':'vm'}">${sg(w.ent-w.sai)}</td><td class="n">${f(w.saldo)}</td>${TEM()?`<td class="n e">${w.est?sg(w.est):'—'}</td><td class="n e">${f(w.saldoE)}</td>`:''}</tr>`).join('')}
  </tbody></table>`;}
function calendario(S){
  const dow=dia(S[0].iso).getDay();
  const mn=S.reduce((a,b)=>b.saldo<a.saldo?b:a,S[0]);
  const mx=Math.max(...S.map(x=>Math.abs(x.ent-x.sai)))||1;
  let h=['DOM','SEG','TER','QUA','QUI','SEX','SÁB'].map(d=>`<div class="hd">${d}</div>`).join('');
  for(let i=0;i<dow;i++)h+='<div></div>';
  S.forEach(x=>{const net=x.ent-x.sai, vz=!x.ent&&!x.sai&&!x.entE&&!x.saiE;
    const bg=net>0?`rgba(5,150,105,${.07+Math.abs(net)/mx*.24})`:(net<0?`rgba(220,38,38,${.07+Math.abs(net)/mx*.24})`:'transparent');
    h+=`<div class="cel${vz?' vz':''}${x.d===mn.d?' mn':''}" style="background:${bg}" ${vz?'':`onclick="abrirDia('${x.d}')"`}>
      <span class="nt ${net>0?'vd':(net<0?'vm':'dim')}">${net?sg(Math.round(net)):'—'}</span>
      <div class="dd">${x.lbl}</div><div class="se">SALDO</div><div class="sl">${f(x.saldo)}</div>${TEM()?`<div class="sle">c/ est. ${f(x.saldoE)}</div>`:''}</div>`;});
  return `<div class="calwrap"><div class="cal">${h}</div></div>`;}
function lista(lado,S){
  const L=itens().filter(i=>i.lado===lado).sort((a,b)=>a.d.split('/').reverse().join('').localeCompare(b.d.split('/').reverse().join(''))||b.v-a.v);
  const tot=L.reduce((a,b)=>a+b.v,0);
  const LE=estD().filter(i=>i.lado===lado).sort((a,b)=>a.d.split('/').reverse().join('').localeCompare(b.d.split('/').reverse().join(''))||b.v-a.v);
  const totE=LE.reduce((a,b)=>a+b.v,0);
  const rowsE=LE.map(i=>{const k=_EL.push(i)-1;return `<tr class="bl est" data-t="${(i.nome+' '+i.cat+' '+i.d+' estimado').toLowerCase()}" onclick="abrirEst(${k})" title="${esc(i.calc)}"><td>${i.d.slice(0,5)}</td><td class="l">${i.nome}</td>
    <td style="font-size:10.5px">${i.cat||'—'}</td>${ENT==='consol'?`<td style="font-size:10.5px">${i.emp||''}</td>`:''}<td style="font-size:10px">estimado</td><td class="n">${f(i.v)}</td></tr>`;}).join('');
  const rows=L.map(i=>`<tr class="bl" data-t="${(i.nome+' '+i.cat+' '+i.d).toLowerCase()}"><td>${i.d.slice(0,5)}</td><td class="l">${i.nome}</td>
    <td style="color:#6B7280;font-size:10.5px">${i.cat||'—'}</td>${ENT==='consol'?`<td style="font-size:10.5px">${i.emp||''}</td>`:''}
    <td style="font-size:10px;color:${i.fonte==='agenda'?'#92400E':'#6B7280'}">${i.fonte==='agenda'?'agenda':'título'}</td>
    <td class="n ${lado==='receber'?'vd':'vm'}">${f(i.v)}</td></tr>`).join('');
  return `<div class="sec"><h2>${lado==='receber'?'A receber':'A pagar'} · ${INI===HOJE?'próximos '+nDias()+' dias':pt(INI)+' a '+pt(FIM)}</h2>
    <div class="sub">${L.length} compromissos somando ${f(tot)} — ${L.filter(i=>i.fonte!=='agenda').length} compromissos lançados e ${L.filter(i=>i.fonte==='agenda').length} na agenda prevista do Omie${LE.length?` · mais <b>${LE.length} estimativas</b> somando ${f(totE)}, tracejadas e fora desse total — toque para ver o cálculo`:''}</div>
    <input class="busca" placeholder="filtrar por nome, categoria ou data…" oninput="filtrar(this)">
    <table><thead><tr><th>Venc.</th><th>${lado==='receber'?'Cliente':'Fornecedor'}</th><th>Categoria</th>${ENT==='consol'?'<th>Empresa</th>':''}<th>Origem</th><th class="n">Valor</th></tr></thead>
    <tbody>${rows||'<tr><td colspan="6" style="color:#9CA3AF">nenhum compromisso lançado na janela</td></tr>'}${rowsE}</tbody></table></div>`;}
function filtrar(el){const q=el.value.toLowerCase();
  el.closest('.sec').querySelectorAll('tbody tr.bl').forEach(tr=>{tr.style.display=tr.dataset.t.includes(q)?'':'none';});}
function abrirDia(d){
  const L=itens().filter(i=>i.d===d).sort((a,b)=>b.v-a.v);
  const r=L.filter(i=>i.lado==='receber'),p=L.filter(i=>i.lado==='pagar');
  const S=serie().find(x=>x.d===d);
  const tb=(A,lado)=>A.length?`<table style="margin-bottom:14px"><thead><tr><th>${lado==='receber'?'Cliente':'Fornecedor'}</th><th>Categoria</th>${ENT==='consol'?'<th>Empresa</th>':''}<th>Origem</th><th class="n">Valor</th></tr></thead><tbody>
    ${A.map(i=>`<tr><td class="l">${i.nome}</td><td style="color:#6B7280;font-size:10.5px">${i.cat||'—'}</td>${ENT==='consol'?`<td style="font-size:10.5px">${i.emp||''}</td>`:''}<td style="font-size:10px;color:${i.fonte==='agenda'?'#92400E':'#6B7280'}">${i.fonte==='agenda'?'agenda':'título'}</td><td class="n ${lado==='receber'?'vd':'vm'}">${f(i.v)}</td></tr>`).join('')}
    <tr class="tot"><td>Total</td><td></td>${ENT==='consol'?'<td></td>':''}<td></td><td class="n">${f(A.reduce((a,b)=>a+b.v,0))}</td></tr></tbody></table>`:'';
  const LE=estD().filter(i=>i.d===d).sort((a,b)=>b.v-a.v);
  const est=LE.length?'<h2 style="font-size:10px;letter-spacing:.14em;color:#64748B;font-weight:700;margin:4px 0 6px">ESTIMATIVA · NÃO LANÇADA NO OMIE</h2>'
    +LE.map(i=>`<p style="font-size:12px;font-weight:700;color:#334155">${i.lado==='receber'?'entra':'sai'} ${f(i.v)} · ${i.nome}${ENT==='consol'?' · '+(i.emp||''):''}</p><div class="calc">${i.calc}</div>`).join(''):'';
  document.getElementById('mtit').textContent=`${d} · ${E().nome}`;
  document.getElementById('mbody').innerHTML=
    `<p style="font-size:12.5px;color:#374151;margin-bottom:12px">Saldo ao fim do dia: <b>${f(S.saldo)}</b> · entra ${f(S.ent)} · sai ${f(S.sai)}${TEM()?` · com estimativa: <b>${f(S.saldoE)}</b>`:''}</p>`
    +(r.length?'<h2 style="font-size:10px;letter-spacing:.14em;color:#059669;font-weight:700;margin-bottom:6px">RECEBIMENTOS</h2>':'')+tb(r,'receber')
    +(p.length?'<h2 style="font-size:10px;letter-spacing:.14em;color:#DC2626;font-weight:700;margin-bottom:6px">PAGAMENTOS</h2>':'')+tb(p,'pagar')+est;
  document.getElementById('mbg').classList.add('on');}
function abrirEst(k){const i=_EL[k];
  document.getElementById('mtit').textContent=`Estimativa · ${i.d} · ${i.emp||E().nome}`;
  document.getElementById('mbody').innerHTML=`<p style="font-size:13px;font-weight:700;margin-bottom:4px">${i.lado==='receber'?'Entrada':'Saída'} estimada de ${f(i.v)} · ${i.cat}</p>
    <div class="calc">${i.calc}</div><p style="font-size:11.5px;color:#6B7280">Não está lançado no Omie. Quando o CSC lançar, o valor lançado na categoria sai da estimativa na próxima atualização.</p>`;
  document.getElementById('mbg').classList.add('on');}
const MESES_H=(()=>{const o=[],a=dia(HOJE);a.setDate(1);while(a<=dia(LIM)){o.push(['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'][a.getMonth()]);a.setMonth(a.getMonth()+1);}return o;})();
function avisoEst(){return TEM()?`<div class="alert est"><span class="tg">Estimativa</span><p>${D.meta.est_nota||''}</p></div>`:'';}
function premissas(){
  const L=ENT==='consol'?Object.keys(D.ents).filter(e=>e!=='consol').map(e=>D.ents[e]):[E()];
  if(!L.some(x=>(x.estimado||[]).length))return '';
  // so os meses com estimativa: o horizonte de titulos vai ate o ultimo vencimento, a estimativa nao
  const MS=MESES_H.filter(m=>L.some(x=>(x.est_desp||[]).some(l=>(l.mes||{})[m])));
  const bl=x=>{const R=x.est_desp||[];
    const rows=R.map(l=>`<tr><td class="l">${l.cat}${l.categorias?`<div style="font-size:10px;color:#6B7280;font-weight:400;white-space:normal;min-width:220px">${Object.entries(l.categorias).slice(0,8).map(([c,v])=>c+' '+f(v)).join(' · ')}${Object.keys(l.categorias).length>8?' · …':''}</div>`:''}</td>
      <td class="n" style="font-size:10.5px;font-weight:500">${Object.entries(l.base).map(([m,v])=>m+' '+f(v)).join('<br>')}</td><td class="n">${f(l.media)}</td><td class="n">${l.dia||'todo dia'}</td>
      ${MS.map(m=>{const c=(l.mes||{})[m];return `<td class="n e">${c?f(c.est)+(c.lancado?`<div style="font-size:9.5px;font-weight:500">lançado ${f(c.lancado)}</div>`:''):'—'}</td>`;}).join('')}</tr>`).join('');
    const tt=MS.map(m=>R.reduce((a,l)=>a+(((l.mes||{})[m]||{}).est||0),0));
    const r=x.est_rec;
    const rec=r?`<div class="calc"><b>Receita.</b> ${r.texto}</div>`
      +(r.meses?`<table style="margin-bottom:8px"><thead><tr><th>Mês</th><th class="n">Competência</th><th class="n">Dias na janela</th><th class="n">Proporcional</th><th class="n">Já lançado</th><th class="n">Estimado líquido</th></tr></thead><tbody>${r.meses.map(m=>`<tr><td class="l">${m.mes}</td><td class="n">${f(m.comp)}</td><td class="n">${m.dias}/${m.de}</td><td class="n">${f(m.proporcional)}</td><td class="n">${f(m.lancado)}</td><td class="n e">${f(m.estimado)}</td></tr>`).join('')}</tbody></table>`:'')
      +(r.dia_semana?`<table style="margin-bottom:8px"><thead><tr><th>Dia da semana</th><th class="n">Venda média (3LM)</th></tr></thead><tbody>${Object.entries(r.dia_semana).map(([d,v])=>`<tr><td class="l">${d}</td><td class="n">${f(v)}</td></tr>`).join('')}</tbody></table>`:'')
      :`<div class="calc"><b>Receita.</b> Sem estimativa nesta empresa: entra só o que está lançado no Omie.</div>`;
    return `<h3 style="font-family:'Plus Jakarta Sans',sans-serif;font-size:13px;font-weight:800;margin:14px 0 6px">${x.nome}</h3>
      ${R.length?`<table style="margin-bottom:10px"><thead><tr><th>Despesa recorrente</th><th class="n">Base ${x.est_base||''}</th><th class="n">Média/mês</th><th class="n">Dia típico</th>${MS.map(m=>`<th class="n e">${m}</th>`).join('')}</tr></thead>
      <tbody>${rows}<tr class="tot"><td>Total estimado</td><td></td><td class="n">${f(R.reduce((a,l)=>a+l.media,0))}</td><td></td>${tt.map(v=>`<td class="n e">${f(v)}</td>`).join('')}</tr></tbody></table>`:'<p style="font-size:12px;color:#6B7280">Nenhuma despesa recorrente estimada.</p>'}${rec}`;};
  return `<div class="sec"><h2>Como a estimativa foi feita</h2><div class="sub">Estimado do mês = média da base menos o que já está lançado no Omie na mesma categoria, nunca abaixo de zero. Mês fora da janela ou dia típico já passado não entra. Calculado em ${D.meta.est_gerado||'—'}.</div>${L.map(bl).join('')}</div>`;}
// A receber de OTAs (Tiago, 02/12/2026), linha propria com duas fontes:
//  - titulo do Omie em nome de OTA/operadora (ja esta no saldo lancado: so destaca)
//  - ota_receber.json: repasse que ainda NAO esta no Omie (fora do saldo, nao soma)
// Sem nenhuma das duas, "pendente" e de onde o dado tem que vir.
const OTA_RX=/BOOKING|EXPEDIA|AIRBNB|DECOLAR|ORINTER|MAXMILHAS|MM TURISMO|HOTELS\.COM|AGODA|HURB|TRIVAGO/i;
function ota(){
  const T=itens().filter(i=>i.lado==='receber'&&OTA_RX.test(i.nome)), X=(E().ota||[]).filter(i=>dentro(i.d));
  const V=(E().atrasados.lista||[]).filter(i=>i.lado==='receber'&&OTA_RX.test(i.nome)), tV=V.reduce((a,b)=>a+b.v,0);
  const tT=T.reduce((a,b)=>a+b.v,0), tX=X.reduce((a,b)=>a+b.v,0), emp=ENT==='consol';
  const row=(i,orig)=>`<tr><td>${i.d.slice(0,5)}</td><td class="l">${esc(i.nome||i.ota)}</td>${emp?`<td>${i.emp||''}</td>`:''}<td style="font-size:10px">${orig}</td><td class="n vd">${f(i.v)}</td></tr>`;
  return `<div class="sec"><h2>A receber de OTAs</h2>
    <div class="sub">${T.length} títulos no Omie a vencer no período somando ${f(tT)} (já dentro do “a receber”)${V.length?` · ${V.length} vencidos e não recebidos somando ${f(tV)}, fora do período`:''} · ${(E().ota||[]).length?X.length+' repasses fora do Omie somando '+f(tX)+(D.meta.ota_atualizado?', extraídos em '+D.meta.ota_atualizado:''):'repasses de Booking, Expedia, Airbnb e Decolar: <b style="color:#B45309">pendente</b>'}</div>
    <table><thead><tr><th>Venc.</th><th>OTA / operadora</th>${emp?'<th>Empresa</th>':''}<th>Origem</th><th class="n">Valor</th></tr></thead><tbody>
    ${T.map(i=>row(i,'título no Omie')).join('')}${V.map(i=>row(i,'vencido no Omie')).join('')}${X.map(i=>row(i,'extrato da OTA')).join('')}
    ${(E().ota||[]).length?'':`<tr><td>—</td><td class="l">Booking · Expedia · Airbnb · Decolar</td>${emp?'<td></td>':''}<td style="font-size:10px">—</td><td class="n" style="color:#B45309;font-weight:700">pendente</td></tr>`}
    </tbody></table><div class="nota">${esc(D.meta.ota_fonte||'')}</div></div>`;}
function fechar(){document.getElementById('mbg').classList.remove('on');}
function setEnt(e){ENT=e;render();}
function toggleInter(){SEMINTER=!SEMINTER;render();}

function deparar(){
  const P=D.deparar; if(!P||!P.ents[ENT])return '';
  const x=P.ents[ENT], n=x.n, v=x.v;
  const tile=(e,val,sub,cls)=>`<div class="kpi"><div class="e">${e}</div><div class="v ${cls||''}" style="font-size:22px">${val}</div><div class="s">${sub}</div></div>`;
  const li=(A,cor)=>A.length?`<table><thead><tr><th>Venc.</th><th>Nome</th><th class="n">Valor</th></tr></thead><tbody>
    ${A.map(i=>`<tr><td>${i.d.slice(0,5)}</td><td class="l">${i.nome||'—'}</td><td class="n ${cor}">${f(i.real||i.v)}</td></tr>`).join('')}
    </tbody></table>`:'<p style="font-size:12px;color:#9CA3AF">nada aqui</p>';
  const dif=x.saldo_hoje-x.saldo_ant;
  return `<div class="sec"><h2>Previsto × realizado · desde ${P.de}</h2>
   <div class="sub">O que o painel dizia em ${P.de} contra o que aconteceu até ${P.ate} — ${P.dias} dias</div>
   <p class="body" style="font-size:12.5px;line-height:1.6;color:#374151;margin-bottom:12px">
     O caixa saiu de <b>${f(x.saldo_ant)}</b> para <b>${f(x.saldo_hoje)}</b>, ${dif>=0?'uma entrada líquida':'uma saída líquida'} de <b>${f(Math.abs(dif))}</b>.
     Dos títulos que o painel já conhecia e que venceram no período, <b>${f(v.aconteceu+v.mudou)}</b> se confirmaram e <b>${f(v.escorregou)}</b> escorregaram.
     Apareceram <b>${f(v.surpresa)}</b> em ${n.surpresa} títulos que não existiam no sistema em ${P.de}.</p>
   <div class="kpis" style="margin-bottom:14px;border:0;padding:14px 0;border-top:1px solid var(--g2);border-bottom:1px solid var(--g2)">
     ${tile('Confirmou',f(v.aconteceu+v.mudou),n.aconteceu+n.mudou+' títulos','vd')}
     ${tile('Escorregou',f(v.escorregou),n.escorregou+' venceram e não foram liquidados','vm')}
     ${tile('Surpresa',f(v.surpresa),n.surpresa+' não estavam lançados','vm')}
     ${tile('Acerto da previsão',(x.acerto==null?'—':x.acerto+'%'),'do previsto que se confirmou','o')}
   </div>
   <div class="grid2">
     <div><h2 style="font-size:10px;letter-spacing:.14em;color:#DC2626;margin-bottom:6px">O QUE ESCORREGOU</h2>${li(x.listas.escorregou,'vm')}</div>
     <div><h2 style="font-size:10px;letter-spacing:.14em;color:#DC2626;margin-bottom:6px">AS MAIORES SURPRESAS</h2>${li(x.listas.surpresa,'vm')}</div>
   </div>
   <div class="nota"><b>Como ler os dois indicadores.</b>
     <b>Acerto da previsão (${x.acerto==null?'—':x.acerto+'%'})</b>: do que o painel previa e já venceu, quanto de fato aconteceu. Mede se o que está lançado é confiável.
     <b>Cobertura (${x.cobertura==null?'—':x.cobertura+'%'})</b>: de tudo que aconteceu no período, quanto já estava lançado em ${P.de}. Mede se o sistema enxerga o mês antes dele acontecer.
     <br><br>Os dois precisam subir, mas não é a mesma coisa: dá para acertar tudo que se prevê e ainda assim prever pouco. Lançar os recorrentes antes do dia 25 move a cobertura; pagar na data lançada move o acerto.</div>
  </div>`;}

function render(){
  _EL=[];
  const x=E(),S=serie(),K=kpis(S);
  document.getElementById('ents').innerHTML=['amana','topazio','consol']
    .map(e=>`<button class="${e===ENT?'on':''}" onclick="setEnt('${e}')">${D.ents[e].nome}</button>`).join('');
  document.getElementById('sub').textContent=
    `período de ${pt(INI)} a ${pt(FIM)} · gerado em ${D.meta.gerado} · âncora de conciliação ${D.meta.ancora}`;
  const neg=x.saldo_hoje<0;
  const alerta=neg?`<div class="alert"><span class="tg">Conciliação pendente</span><p>O saldo apurado para <b>${x.nome}</b> está negativo em <b>${f(x.saldo_hoje)}</b>, o que não corresponde à realidade do banco. Há <b>${x.naoconc} lançamentos não conciliados</b> no período e o recebimento intercompany da compra de diárias ainda não foi lançado deste lado. Trate os números desta aba como incompletos até a conciliação de outubro fechar.</p></div>`:'';
  const inter=x.inter?`<label style="font-size:11.5px;color:#374151;display:flex;gap:7px;align-items:center;margin-bottom:12px"><input type="checkbox" ${SEMINTER?'checked':''} onchange="toggleInter()"> ocultar os ${x.inter} títulos intercompany (Amana ↔ Topázio)</label>`:'';
  const contas=x.contas.map(c=>`<tr><td class="l">${c.n}</td><td class="n">${f(c.ini)}</td><td class="n ${c.mov>=0?'vd':'vm'}">${sg(c.mov)}</td><td class="n">${f(c.hoje)}</td><td class="n" style="color:${c.naoconc?'#DC2626':'#9CA3AF'}">${c.naoconc||'—'}</td></tr>`).join('');
  const linhas=S.filter(d=>S.length<=92||d.ent||d.sai||d.entE||d.saiE).map(d=>{const net=d.ent-d.sai, vz=!d.ent&&!d.sai&&!d.entE&&!d.saiE, ne=d.entE-d.saiE;
    return `<tr class="${vz?'':'cl'}${d.d===K.mn.d?' hi':''}" ${vz?'':`onclick="abrirDia('${d.d}')"`}>
      <td class="l">${d.d.slice(0,5)}</td><td style="color:#6B7280;font-size:10.5px">${d.dow}</td>
      <td class="n ${d.ent?'vd':'dim'}">${d.ent?f(d.ent):'—'}</td><td class="n ${d.sai?'vm':'dim'}">${d.sai?f(d.sai):'—'}</td>
      <td class="n ${net>0?'vd':(net<0?'vm':'dim')}">${net?sg(net):'—'}</td><td class="n">${f(d.saldo)}</td>${TEM()?`<td class="n e">${ne?sg(ne):'—'}</td><td class="n e">${f(d.saldoE)}</td>`:''}</tr>`;}).join('');
  const avisoCorte=!D.meta.corte?'':`<div class="alert"><span class="tg">Saldo em ${D.meta.corte}</span><p>O saldo bancário é a posição de <b>${D.meta.corte}</b>, último dia com a varredura entre conta corrente e aplicação lançada no Omie. De 01/11 até hoje os movimentos ainda não entram: os resgates da ContaMax de novembro foram pedidos ao CSC. A projeção parte desse saldo e soma os títulos em aberto a partir de ${D.meta.hoje}.</p></div>`;
  document.getElementById('app').innerHTML=periodoBar()+avisoEst()+avisoCorte+alerta+`
  <div class="kpis">
    <div class="kpi"><div class="e">${D.meta.corte?'Caixa em '+D.meta.corte.slice(0,5):'Caixa hoje'}</div><div class="v ${x.saldo_hoje<0?'vm':'o'}">${f(x.saldo_hoje)}</div><div class="s">era ${f(x.contas.reduce((a,b)=>a+b.ini,0))} na âncora de ${D.meta.ancora}</div></div>
    <div class="kpi"><div class="e">A receber · ${nDias()} dias</div><div class="v vd">${f(K.rec)}</div><div class="s">${itens().filter(i=>i.lado==='receber').length} compromissos lançados${TEM()?` · <span class="es">+ ${f(K.recE)} estimado</span>`:''}</div></div>
    <div class="kpi"><div class="e">A pagar · ${nDias()} dias</div><div class="v vm">${f(K.pag)}</div><div class="s">${itens().filter(i=>i.lado==='pagar').length} compromissos lançados${TEM()?` · <span class="es">+ ${f(K.pagE)} estimado</span>`:''}</div></div>
    <div class="kpi"><div class="e">Menor saldo</div><div class="v ${K.mn.saldo<0?'vm':''}">${f(K.mn.saldo)}</div><div class="s">em ${K.mn.d} · termina o período em ${f(K.fim)}${TEM()?`<br><span class="es">com estimativa: menor ${f(K.mnE.saldoE)} em ${K.mnE.d.slice(0,5)}, termina em ${f(K.fimE)}</span>`:''}</div></div>
  </div>
  ${deparar()}
  <div class="sec"><h2>Fluxo de caixa diário</h2><div class="sub">Clique em qualquer dia para ver os títulos. A linha é o saldo; as barras, o que entra e o que sai.</div>
    ${inter}${TEM()?'<div class="leg"><span><i></i>lançado no Omie</span><span><i class="t"></i>com a estimativa</span></div>':''}${grafico(S)}</div>
  <div class="sec"><h2>${S.length<=45?'Calendário de caixa':(S.length>366?'Resumo por mês':'Resumo por semana')}</h2>
    <div class="sub">${S.length<=45?'O líquido do dia e o saldo com que a empresa dorme':'O período tem '+S.length+' dias — acima de 45 o calendário vira resumo semanal, acima de um ano, mensal'}</div>
    ${S.length<=45?calendario(S):semanal(S)}</div>
  <div class="sec"><h2>Dia a dia</h2><div class="sub">Clique na linha para abrir os títulos daquele dia${S.length>92?' · período longo: só os dias com movimento':''}</div>
    <table><thead><tr><th>Dia</th><th></th><th class="n">Entradas</th><th class="n">Saídas</th><th class="n">Líquido</th><th class="n">Saldo acumulado</th>${TEM()?'<th class="n e">Estimado</th><th class="n e">Saldo c/ estimativa</th>':''}</tr></thead>
    <tbody>${linhas}<tr class="tot"><td>Total</td><td></td><td class="n vd">${f(K.rec)}</td><td class="n vm">${f(K.pag)}</td><td class="n ${K.rec-K.pag>=0?'vd':'vm'}">${sg(K.rec-K.pag)}</td><td class="n">${f(K.fim)}</td>${TEM()?`<td class="n e">${sg(K.recE-K.pagE)}</td><td class="n e">${f(K.fimE)}</td>`:''}</tr></tbody></table></div>
  <div class="grid2">${lista('receber',S)}${lista('pagar',S)}</div>
  ${ota()}
  ${premissas()}<div class="sec"><h2>Posição por conta</h2><div class="sub">Âncora de ${D.meta.ancora} mais o movimento já conciliado desde então</div>
    <table><thead><tr><th>Conta</th><th class="n">Âncora</th><th class="n">Movimento</th><th class="n">Hoje</th><th class="n">Não conciliados</th></tr></thead>
    <tbody>${contas}<tr class="tot"><td>Total</td><td class="n">${f(x.contas.reduce((a,b)=>a+b.ini,0))}</td><td class="n">${sg(x.contas.reduce((a,b)=>a+b.mov,0))}</td><td class="n">${f(x.saldo_hoje)}</td><td class="n">${x.naoconc||'—'}</td></tr></tbody></table>
    <div class="nota"><b>Vencido e não pago:</b> ${f(x.atrasados.pagar)} a pagar e ${f(x.atrasados.receber)} a receber, em ${x.atrasados.n} títulos vencidos antes de hoje, fora do período selecionado.
    ${(x.fora||[]).length?`<b>Vencimento fora do horizonte (erro de data no Omie, fora do saldo):</b> ${x.fora.map(i=>`${i.nome} · ${i.cat} · ${f(i.v)} em ${i.d} (lançamento ${i.id})`).join('; ')}. `:''}
    <b>Horizonte carregado:</b> 365 dias — títulos em aberto a vencer de ${D.meta.hoje} até o último vencimento lançado dentro do ano, ${D.meta.fim} (${D.horizonte} dias). O atalho “365 dias” mostra o período inteiro.
    <br><br><b>Como ler a coluna “Não conciliados”:</b> são movimentos que já existem no extrato e ainda não foram casados — só esses. Os ${x.previsto||0} lançamentos marcados como <i>previstos</i> na conta (parcela de cartão a liquidar, pedido de compra) não entram nem na coluna nem no saldo. Conta corrente do Santander pode aparecer negativa porque o banco varre o saldo para a ContaMax automaticamente: leia Santander sempre pela soma de conta corrente + ContaMax. A GetNet guarda as parcelas de cartão a liquidar, então fica negativa enquanto a taxa já conciliou e o crédito ainda é previsto.
    <br><br>Este painel mostra <b>posição e compromissos</b>, não previsão: enxerga só o que já está lançado no Omie. Em outubro, dos R$ 200.386,32 pagos pela Amana na primeira quinzena, apenas R$ 81.943,07 estavam lançados no dia 30 de setembro — cobertura de <b>41%</b>. Lançar os recorrentes antes do dia 25 fecha 98% dessa lacuna.</div></div>`;
  document.querySelectorAll('.hot').forEach(h=>h.addEventListener('click',()=>abrirDia(h.dataset.d)));}
document.addEventListener('keydown',e=>{if(e.key==='Escape')fechar();});
render();
