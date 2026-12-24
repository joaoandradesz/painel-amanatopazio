# -*- coding: utf-8 -*-
"""O painel e o repositorio sao publicos: CPF, telefone e e-mail (chave PIX de pessoa) saem mascarados.
CNPJ, numero de nota e chave aleatoria ficam. O dado inteiro continua no Omie e na base local.
python3 mascara.py           confere a regra e todo arquivo versionado
python3 mascara.py --aplica  mascara no lugar as paginas e os JSONs versionados
A trava do commit (conferencia/varredura.py) usa a mesma regra."""
import json
import os
import re
import subprocess
import sys

_CPF = re.compile(r'(?<![\d.])\d{3}\.\d{3}\.\d{3}\s?[-.]\s?(\d{2})(?!\d)')
_HIFEN = re.compile(r'(?<![\d.,/])\d{9}-\d{2}(?!\d)')
_FONE = re.compile(r'(?<!\d)(?:\+?55\s?)?\(?[1-9]\d\)?\s?9\d{4}[-\s]?(\d{4})(?!\d)')
_ONZE = re.compile(r'(?<![\d.,/])\d{11}(?!\d)')
_MAIL = re.compile(r'([\w.+-])[\w.+-]*@(?=\w)')


def _e_cpf(d):
    return len(set(d)) > 1 and all(
        sum(int(d[i]) * (n + 1 - i) for i in range(n)) * 10 % 11 % 10 == int(d[n]) for n in (9, 10))


def texto(s):
    s = _CPF.sub(r'***.***.***-\1', s)
    s = _ONZE.sub(lambda m: '***.***.***-' + m[0][-2:] if _e_cpf(m[0]) else m[0], s)
    s = _HIFEN.sub(lambda m: '***.***.***-' + m[0][-2:] if _e_cpf(m[0].replace('-', '')) else m[0], s)
    s = _FONE.sub(r'*******\1', s)
    return _MAIL.sub(r'\1***@', s)


def mascara(o):
    if isinstance(o, str):
        return texto(o)
    if isinstance(o, list):
        return [mascara(x) for x in o]
    if isinstance(o, dict):
        return {k: mascara(v) for k, v in o.items()}
    return o


def arquivo(caminho):
    """(texto como esta, texto mascarado). Na pagina so mexe no `const D=`; no JSON, so em string."""
    s = open(caminho, encoding='utf-8').read()
    m = re.search(r'const D\s*=\s*(?={)', s) if caminho.endswith('.html') else None
    if caminho.endswith('.html') and not m:
        return s, s
    i = m.end() if m else 0
    o, f = json.JSONDecoder().raw_decode(s, i)
    novo = mascara(o)
    if novo == o:
        return s, s
    ascii_ = not re.search(r'[^\x00-\x7f]', s[i:f])
    ind = 1 if '\n' in s[i:f] else None
    return s, s[:i] + json.dumps(novo, ensure_ascii=ascii_, indent=ind) + s[f:]


if __name__ == '__main__':
    assert texto('ANA 529.982.247-25') == 'ANA ***.***.***-25'          # CPF de teste
    assert texto('ANA 52998224725') == texto('ANA 529982247-25') == texto('ANA 529.982.247.25') == 'ANA ***.***.***-25'
    assert texto('81987654321') == texto('+5581987654321') == '*******4321'
    assert texto('fulano@x.com') == 'f***@x.com'
    for fica in ('45.270.781/0002-53', '45270781000253', '000000316', '30/11/2026', '002/014', 'PE20261234567'):
        assert texto(fica) == fica, fica
    raiz = os.path.dirname(os.path.abspath(__file__))
    aplica, ruim = '--aplica' in sys.argv, 0
    for f in subprocess.check_output(['git', 'ls-files', '*.html', '*.json'], cwd=raiz, text=True).split('\n'):
        p = os.path.join(raiz, f)
        if not f or not os.path.exists(p):
            continue
        antes, depois = arquivo(p)
        if antes != depois:
            if aplica:
                open(p, 'w', encoding='utf-8').write(depois)
            else:
                ruim += 1
            print('mascarado:' if aplica else 'SEM MASCARA:', f)
    sys.exit('reprovado: rode python3 mascara.py --aplica' if ruim else print('OK: nenhum CPF, telefone ou e-mail aberto'))
