#!/usr/bin/env python3
"""Gera clientes/index.html (catalogo com carrinho -> WhatsApp) a partir de romaneio.json.
romaneio.json = lista de [codigo, nome do romaneio, preco, qtd]. Rodar: python3 gerar_clientes.py"""
import json, re, pathlib
d = pathlib.Path(__file__).parent
raw = json.load(open(d/'romaneio.json', encoding='utf8'))
ABR = {'PUL':'Pulseira','TORN':'Tornozeleira','COR':'Colar','CHOKER':'Choker','AN':'Anel','BR':'Brinco','PING':'Pingente'}
FIX = {'TRIANGULOS':'TRIÂNGULOS','RETANGULO':'RETÂNGULO','ORGANICO':'ORGÂNICO','SOLITARIO':'SOLITÁRIO','MEDIA':'MÉDIA','PENTACONO':'PENTÁGONO','PENTAGONO':'PENTÁGONO','TRANÇADA':'TRANÇADA'}
SMALL = {'com','e','de','do','da'}
# palavras completas = as que aparecem (sem abreviacao) em nomes que nao foram cortados (o romaneio corta em 38 letras)
ok = set()
for _, n, _, _ in raw:
    if len(n.strip()) < 38: ok |= set(n.upper().split()[1:])
ok -= {'BR'}
def bonito(n):
    s = n.strip().upper()
    if len(s) >= 38:                                   # nome possivelmente cortado: tira a ultima palavra se estiver incompleta
        w = s.split(); u = w[-1]
        if any(p.startswith(u) and p != u for p in ('BRANCO', 'BRANCA')) or (u not in ok and u not in ('BRANCO', 'BRANCA')):
            s = ' '.join(w[:-1])
        s = re.sub(r'(\s(C/|E|DE))+$', '', s)
    s = re.sub(r'BRANC[OA]\d*', ' ', s).replace('C/', ' com ').replace('/', ' ')
    s = s.replace('VASAD','VAZAD').replace('ZIRCONIA','ZIRCÔNIA').replace('CORACAO','CORAÇÃO').replace('TRES ','TRÊS ')
    s = s.replace('OLHO GREGOS','OLHOS GREGOS')
    s = re.sub(r'\bNSRA\b', 'NOSSA SENHORA', s); s = re.sub(r'\bC\b', 'com', s)
    w = s.split(); t = ABR.get(w[0]); rest = w[1:] if t else w
    out = [x.lower() if x.lower() in SMALL else FIX.get(x, x).capitalize() for x in rest]
    return ' '.join(([t] if t else []) + out), (t or 'Outros')
itens = [[c, *bonito(n), p, q] for c, n, p, q in raw]   # [codigo, nome, tipo, preco, qtd]
if __name__ == '__main__':
    for i in itens:
        if len(raw[itens.index(i)][1]) >= 38: print(i[0], i[1])
    tpl = open(d/'modelo.html', encoding='utf8').read()
    data = json.dumps(itens, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    (d/'index.html').write_text(tpl.replace('/*ITENS*/[]', data).replace('__N__', str(len(itens))), encoding='utf8')
    print('ok', len(itens), 'itens,', sum(i[4] for i in itens), 'pecas')
