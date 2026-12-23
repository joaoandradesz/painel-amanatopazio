// Clicar na DRE abre competencia; clicar no fluxo abre caixa -- com o botao em
// Caixa ou em Competencia. Ate 23/12/2026 o botao mandava, e "Consultorias"
// mostrava um valor na DRE e somava outro no clique. Roda o openCell e o
// listener DA PROPRIA PAGINA com o DOM simulado.
const fs=require("fs"), arq=process.argv[2]||"index.html", s=fs.readFileSync(arq,"utf8");
const fn=s.match(/function openCell\(cat,mk,dre\)\{[\s\S]*?\n\}/)[0];
const ls=s.match(/document\.addEventListener\('click',function\(ev\)\{const td=ev\.target\.closest\('td\.xcell'\)[^\n]*/)[0];
let bad=0;
for(const REGIME of ["caixa","competencia"]) for(const tab of ["dreMatrix","fcMatrix","mudou"]){
  let got=null, h=null;
  const el={classList:{add(){}}}, document={getElementById:()=>el,addEventListener:(_,f)=>{h=f;}};
  const td={getAttribute:a=>a==="data-cat"?"X":"11",hasAttribute:a=>a==="data-dre"&&tab==="mudou",closest:q=>q==="#"+tab?td:null};
  new Function("REGIME","document","txBoxInner","rangeTxt","MS","mesLongo","clabel",fn+";"+ls)
    (REGIME,document,(c,n,m,cx)=>{got={nota:!!n,caixa:cx===undefined?REGIME==="caixa":cx};return"";},()=>"",()=>"",()=>"",()=>"");
  h({target:{closest:()=>td}});
  const quer=tab==="fcMatrix"; if(got.caixa!==quer||got.nota===quer){bad++;console.log("  ",REGIME,tab,JSON.stringify(got));}
}
console.log(`${arq}: clique x tabela nos dois regimes, ${bad} divergencias`); process.exit(bad?1:0);
