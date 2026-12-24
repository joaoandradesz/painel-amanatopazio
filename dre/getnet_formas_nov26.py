# -*- coding: utf-8 -*-
"""GetNet de nov/26 por forma de pagamento, pelo arquivo de recebimentos da GetNet (Joao, 24/12/2026).
Troca a leitura feita pelo extrato do Santander. Base: valor liquido por data do credito, com a taxa de cada
linha; o total e o mesmo do extrato (Amana 402.748,23 e Topazio 11.990,22). Dados em getnet_formas_nov26.json,
so totais por bandeira, sem dado de cliente. Idempotente."""
import collections,json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from consolida import carrega
P=os.environ.get("PAINEL",os.path.expanduser("~/painel-amanatopazio/")).rstrip("/")+"/"
F=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"getnet_formas_nov26.json"),encoding="utf-8"))
TOTAL={"amana":402748.23,"topazio":11990.22}
FONTE="arquivo de recebimentos da GetNet de nov/26, valor líquido por data do crédito, igual ao extrato do Santander"
def forma(band,lanc):
    if lanc.startswith("Cancelamento") or lanc=="Chargeback": return "Cancelamentos e contestações"
    if lanc.startswith(("Venda","Compra")):
        if "Débito" in band: return "Débito"
        return "Crédito parcelado" if "Parcelado" in lanc else "Crédito à vista"
    return "Tarifas e ajustes"
def junta(linhas):
    a=collections.OrderedDict()
    for m,b,q,v,t in linhas:
        x=a.setdefault((m,b),[m,b,0,0.0,0.0]); x[2]+=q; x[3]=round(x[3]+v,2); x[4]=round(x[4]+t,2)
    return sorted(([m,b,q,v,t or None] for m,b,q,v,t in a.values()),key=lambda x:-x[3])
G={}
for e in ("amana","topazio"):
    # em cancelamento a taxa e devolvida, nao cobrada: fica fora do rotulo
    G[e]=junta([forma(b,l),b.split()[0],q,liq,0 if forma(b,l).startswith('Canc') else tx] for b,l,q,bruto,tx,liq in F[e])
    assert round(sum(x[3] for x in G[e]),2)==TOTAL[e],e
G["consol"]=junta([x[0],x[1],x[2],x[3],x[4] or 0] for e in("amana","topazio") for x in G[e])
DE="(x[2]===1?'repasse':'repasses')"; PARA="(x[2]===1?'lançamento':'lançamentos')"
for arq in ("index.html","socios.html"):
    s,a,b,D=carrega(P+arq); pos=s[b:]
    for e in G: D["getnet_formas"][e]["11"]={"fonte":FONTE,"base":"líquido","itens":G[e]}
    if PARA not in pos:
        assert pos.count(DE)==1; pos=pos.replace(DE,PARA)
    PC="const tot=G.itens.reduce((a,x)=>a+x[3],0);const pc=x=>(x/tot*100).toFixed(1).replace('.',',')+'%';"
    if PC in pos: pos=pos.replace(PC,PC.replace("replace('.',',')","replace('.',',').replace(/^-0,0$/,'0,0')"))
    open(P+arq,"w",encoding="utf-8").write(s[:a]+json.dumps(D,ensure_ascii=False)+pos); print(arq,"ok")
