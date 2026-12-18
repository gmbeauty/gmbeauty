#!/usr/bin/env python3
"""Gera ../netlify/index.html: catalogo das clientes em UM unico arquivo HTML
(dados e fotos embutidos, sem modo administradora, sem depender do Claude).
Entradas: index.html (modelo), dados.json (estoque + mapa de fotos), fotos/<codigo>.jpg.
Uso: python3 gerar_netlify.py   (Pillow necessario)"""
import json, base64, io, pathlib
from PIL import Image
d = pathlib.Path(__file__).parent
S = json.load(open(d/'dados.json', encoding='utf8'))
fotos = {}
for k in S.get('fotos', {}):
    p = d/'fotos'/f'{k}.jpg'
    if not p.exists(): continue
    im = Image.open(p).convert('RGB'); im.thumbnail((480, 600))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=72, optimize=True)
    fotos[k] = {'p': 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode(), 'v': 0}
S['fotos'] = fotos
h = open(d/'index.html', encoding='utf8').read()
def troca(a, b):
    global h
    assert h.count(a) == 1, a
    h = h.replace(a, b)
troca("const f=S.fotos[k];return f?f.p+'?v='+f.v:null;", "const f=S.fotos[k];return f?(f.p.startsWith('data:')?f.p:f.p+'?v='+f.v):null;")
troca("try{const r=await fetch('dados.json',{cache:'no-cache'});S=await r.json();S.fotos=S.fotos||{}}", "try{S=window.__DADOS;S.fotos=S.fotos||{}}")
troca("adm=/^#admin/.test(location.hash);\n  if(adm){try{art=await claude.use('artifact')}catch{}}", "adm=false;")
troca("<script>", "<script>window.__DADOS=" + json.dumps(S, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ";</script>\n<script>")
out = d.parent/'netlify'; out.mkdir(exist_ok=True)
open(out/'index.html', 'w', encoding='utf8').write(h)
print('ok', len(h)//1024, 'KB', len(fotos), 'fotos')
