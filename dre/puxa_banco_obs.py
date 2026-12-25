# -*- coding: utf-8 -*-
"""Leitura (so leitura) do Omie para o detalhe_banco_obs.py: observacao e conta que pagou.
   Uso: python3 dre/puxa_banco_obs.py amana|topazio cadastro|pagar|receber|baixas|extrato PASTA
   Grava por pagina e retoma de onde parou. Um processo por consulta: a MESMA consulta duas vezes
   seguidas o Omie barra (REDUNDANT). A saida tem nome de pessoa: nao versionar."""
import sys,os,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from api import call as _call
E,Q,OUT=sys.argv[1:4]
def c(ep,op,p):
    for i in range(8):
        try: return _call(E,ep,op,p)
        except Exception as x:
            t=str(x)
            if "registros para a p" in t or "o existem registros" in t: return {}
            print("repete",op,t[:120],flush=True); time.sleep(62 if "REDUNDANT" in t else 5+4*i)
    raise SystemExit("falhou "+op)
f=os.path.join(OUT,"%s_%s.json"%(E,Q)); D=json.load(open(f)) if os.path.exists(f) else {}
def salva(): json.dump(D,open(f,"w"),ensure_ascii=False)
def pagina(ep,op,arg,npag,lista,tot):
    p=1; n=None
    while n is None or p<=n:
        if "p%d"%p not in D or n is None:
            r=c(ep,op,dict(arg,**{npag:p})); n=int(r.get(tot) or 1); D["p%d"%p]=lista(r); salva(); print(E,Q,p,n,flush=True)
        p+=1
if Q=="cadastro":
    D["cc"]={str(x["nCodCC"]):x["descricao"] for x in c("geral/contacorrente","ListarContasCorrentes",{"pagina":1,"registros_por_pagina":100})["ListarContasCorrentes"]}
    pagina("geral/clientes","ListarClientes",{"registros_por_pagina":500,"apenas_importado_api":"N"},"pagina",
           lambda r:[[x["codigo_cliente_omie"],x.get("razao_social") or "",x.get("nome_fantasia") or ""] for x in r.get("clientes_cadastro") or []],"total_de_paginas")
elif Q in("pagar","receber"):
    op,k={"pagar":("ListarContasPagar","conta_pagar_cadastro"),"receber":("ListarContasReceber","conta_receber_cadastro")}[Q]
    pagina("financas/conta"+Q,op,{"registros_por_pagina":100,"exibir_obs":"S"},"pagina",lambda r:r.get(k) or [],"total_de_paginas")
elif Q=="baixas":
    pagina("financas/mf","ListarMovimentos",{"nRegPorPagina":100,"dDtPagtoDe":"01/01/2025","dDtPagtoAte":"31/12/2026"},"nPagina",
           lambda r:[{k:x["detalhes"].get(k) for k in("nCodTitulo","nCodCC","cGrupo","cStatus","dDtPagamento")} for x in r.get("movimentos") or []],"nTotPaginas")
else:
    W=[("01/08/2025","30/09/2025"),("01/10/2025","31/12/2025")]+[("01/%02d/2026"%a,"%02d/%02d/2026"%(z,b)) for a,b,z in((1,2,28),(3,4,30),(5,6,30),(7,8,31),(9,10,31),(11,12,31))]
    for i in c("geral/contacorrente","ListarContasCorrentes",{"pagina":1,"registros_por_pagina":99})["ListarContasCorrentes"]:
        for a,b in W:
            k="%s %s"%(i["nCodCC"],a)
            if k not in D: D[k]=c("financas/extrato","ListarExtrato",{"nCodCC":i["nCodCC"],"dPeriodoInicial":a,"dPeriodoFinal":b}).get("listaMovimentos") or []; salva(); print(E,Q,k,len(D[k]),flush=True)
salva(); print("FIM",E,Q,flush=True)
