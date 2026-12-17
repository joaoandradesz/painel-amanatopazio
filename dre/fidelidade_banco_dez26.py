# -*- coding: utf-8 -*-
"""Joao, 17/12/2026: painel da Amana o mais fiel possivel ao banco, sem aviso de retificacao.
   Auditoria painel x Omie x extrato conciliado (jan-out/26, saidas). Tres tipos de ajuste, so no DRE
   (o DFC ja vem do extrato e nao muda):
     add  contas do Omie que faltavam no painel, lancadas pelo CSC depois da publicacao (jul-out),
          pagas no banco ou em aberto com documento. Ficam fora os itens da fatura Bradesco de out
          (ja estao na camada da fatura, regra de 30/11: nao dobrar) e a taxa de cartao (vem da GetNet).
     mov  categoria do painel trocada pela do Omie (classificacao do CSC), exceto o marketing de mar/26
          (o Omie esta errado: gravamos no titulo de marco o pedido do Tiago para o de 09/06).
     rem  dois titulos que nunca foram pagos e o CSC excluiu (material 22/05 e uniforme 15/09).
   A lista vem de AJUSTES (fora do repo: tem nome de pessoa). Amana e consolidado, index e socios.
   Lote seguinte (17/12): duplicata de jul/26 dos dois pagamentos de 26/06 da obra do Bangalo (o banco so tem o de junho).
   Lote de 17/12 (pedido do Joao): investimentos da Amana pela competencia (data da nota no Omie), inclusive notas de 2025 pagas em 2026.
   Idempotente.  AJUSTES=<json> [MARCA=<lote>] [ENTS=topazio,consol] GRAVA=1 python3 fidelidade_banco_dez26.py"""
import os, sys, json, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "publica_set.py")
g = {"__file__": _p}; exec(open(_p, encoding="utf-8").read().rsplit("\nmain()", 1)[0], g)
kpis, soma_em, ordena, cats_do_mes, carrega, R2 = g["kpis"], g["soma_em"], g["ordena"], g["cats_do_mes"], g["carrega"], g["R2"]
PAINEL = os.environ.get("PAINEL", os.path.expanduser("~/painel-amanatopazio/")).rstrip("/") + "/"
AJ = json.load(open(os.environ["AJUSTES"], encoding="utf-8"))
MARCA = os.environ.get("MARCA", "fidelidade_banco_17_12_2026")  # um lote, uma marca
norm = lambda x: re.sub(r"\s+", " ", html.unescape(x or "")).strip()

def tot(A): return R2(sum(x["v"] for t, gs in A.items() for gg, cos in gs.items() for co, l in cos.items() for x in l))
def caminhos(E):
    c = {}
    for m in sorted((k for k in E["dre"] if k.isdigit()), key=lambda k: -int(k)):
        for t, gs in E["dre"][m].items():
            for gg, cos in gs.items():
                for co, l in cos.items():
                    for x in l: c.setdefault(norm(x["cat"]), (x["cat"], (t, gg, co)))
    return c
def soma(A, cat, dv, cam):
    for t, gs in A.items():
        for gg, cos in gs.items():
            for co, it in cos.items():
                for x in it:
                    if x["cat"] == cat: x["v"] = R2(x["v"] + dv); return
    nome, (t, gg, co) = cam[norm(cat)]
    A.setdefault(t, {}).setdefault(gg, {}).setdefault(co, []).append({"cat": cat, "v": R2(dv)})
def tira(X, cat, d, v, p=None):
    l = X.get(cat, [])
    ok = lambda t: t["d"] == d and abs(t["v"] + v) < 0.005
    i = next((k for k, t in enumerate(l) if ok(t) and (not p or norm(t["p"]).upper().startswith(norm(p).upper()[:12]))), None)
    if i is None: i = next((k for k, t in enumerate(l) if ok(t)), None)
    assert i is not None, (cat, d, v)
    return l.pop(i)

for arq in ("index.html", "socios.html"):
    s, a, b, D = carrega(PAINEL + arq)
    if D.get(MARCA): print(arq, "ja aplicado"); continue
    for e in os.environ.get("ENTS", "amana,consol").split(","):
        E = D["entities"][e]; cam = caminhos(E); nome = lambda c: cam[norm(c)][0]
        meses = set()
        for r in AJ["rem"]:
            m = r["m"]; A = E["dre"][m]; X = E["tx"][m]; c = nome(r["cat"])
            tira(X, c, r["d"], r["v"], r.get("p")); soma(A, c, r["v"], cam); meses.add(m)
        for r in AJ["mov"]:
            m = r["m"]; A = E["dre"][m]; X = E["tx"][m]; de, para = nome(r["de"]), nome(r["para"])
            ln = tira(X, de, r["d"], r["v"], r.get("p")); soma(A, de, r["v"], cam); soma(A, para, -r["v"], cam)
            X.setdefault(para, []).append(ln); meses.add(m)
        for r in AJ["add"]:
            m = r["m"]; A = E["dre"][m]; X = E["tx"][m]; c = nome(r["cat"])
            soma(A, c, -r["v"], cam); X.setdefault(c, []).append({"d": r["d"], "p": r["p"], "b": "", "nf": "", "v": -R2(r["v"])}); meses.add(m)
        for m in sorted(meses, key=int):
            A = E["dre"][m]; X = E["tx"][m]
            for t_, gs in A.items():
                for g_, cos in gs.items():
                    for co in list(cos):
                        cos[co] = [x for x in cos[co] if abs(x["v"]) > 0.004]
                        if not cos[co]: del cos[co]
            for c in [c for c, l in X.items() if not l]: del X[c]
            antes = dict(D["resumo"][e][m]); E["dre_result"][m] = tot(A)
            r, cc = kpis(A, antes.get("oc"), antes.get("adr")); D["resumo"][e][m] = r; E["comp"][m] = cc; ordena(A)
            print(arq, e, m, "ebitda %.2f -> %.2f | res %.2f -> %.2f" % (antes["ebitda"], r["ebitda"], antes["res"], r["res"]))
        m26 = [str(x) for x in D["anos"]["2026"]["meses"]]; m25 = [str(x) for x in D["anos"]["2025"]["meses"]]
        for T, ms in (("T", m26), ("T25", m25), ("TT", m26 + m25)):
            arv = {}; txa = {}
            for m in ms:
                Am = E["dre"].get(m) or {}; soma_em(arv, Am); Xm = (E.get("tx") or {}).get(m) or {}
                for c in cats_do_mes(Am):
                    if c in Xm: txa.setdefault(c, []).extend(Xm[c])
            ordena(arv); E["dre"][T] = arv; E["tx"][T] = txa; E["dre_result"][T] = tot(arv)
            old = D["resumo"][e].get(T) or {}; rt, ct = kpis(arv, old.get("oc"), old.get("adr")); D["resumo"][e][T] = rt; E["comp"][T] = ct
        # trava: cada linha do DRE bate com a soma do detalhe do clique
        for m in sorted(meses, key=int):
            X = E["tx"][m]
            for t_, gs in E["dre"][m].items():
                for g_, cos in gs.items():
                    for co, l in cos.items():
                        for x in l:
                            if x["cat"] in X: assert abs(R2(sum(t["v"] for t in X[x["cat"]])) - x["v"]) < 0.02, (e, m, x)
    D[MARCA] = True
    if os.environ.get("GRAVA"): open(PAINEL + arq, "w", encoding="utf-8").write(s[:a] + json.dumps(D, ensure_ascii=False) + s[b:]); print("gravado", arq)
    else: print("(nada gravado -- GRAVA=1)")
