# -*- coding: utf-8 -*-
"""30/12/2026 (Joao: "Pode trocar a nota, publicar e gerar o PDF"). A nota de nov/26 passa a avisar que a fatura Santander
   (17.072,58) ainda esta no Omie como um valor so. So texto, nenhum numero muda. Idempotente.  python3 dre/nota_santander_nov26.py"""
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
VELHA="R$ 2.378,12 de compras do cartão Santander e R$ 5,75 do Bradesco ainda em classificação;"
NOVA="a fatura do cartão Santander de novembro (R$ 17.072,58) ainda não está aberta compra a compra no Omie; a divisão entre despesa e investimento segue o PDF da fatura e pode mudar o EBITDA, sem mudar o resultado após investimentos; faltam identificar R$ 2.378,12 dela e R$ 5,75 do cartão Bradesco;"
for f in("index.html","socios.html"):
    p=os.path.join(R,f); s=open(p,encoding="utf-8").read()
    if NOVA in s: print(f,"ja aplicado"); continue
    assert s.count(VELHA)==1,f
    open(p,"w",encoding="utf-8").write(s.replace(VELHA,NOVA)); print("gravado",f)
