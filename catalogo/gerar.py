#!/usr/bin/env python3
"""Gera catalogo/index.html a partir de produtos.json.
Atualizar dados: curl https://jim.com/bff/catalog/gmbeauty_sp  (e ?cursor=MjA= para a 2a pagina),
juntar as listas 'products' em produtos.json e rodar: python3 gerar.py"""
import json, html, re, pathlib, urllib.parse
d = pathlib.Path(__file__).parent
ps = json.load(open(d/'produtos.json', encoding='utf8'))
# alguns itens foram cadastrados em reais (ex.: 59) em vez de centavos (5900)
for p in ps:
    if p['price'] < 1000: p['price'] *= 100
ZAP = '5515988199116'
def zap(msg): return f'https://wa.me/{ZAP}?text=' + urllib.parse.quote(msg)
def tipo(n): return {'Corrente':'Colar'}.get(n.split()[0], n.split()[0])
def cor(p): return 'Dourada' if 'dourad' in (p['name']+p['description']).lower() else 'Prata'
def brl(c): return f"R$ {c/100:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
tipos = sorted({tipo(p['name']) for p in ps})
cards = []
for p in ps:
    nome = re.sub(r'\s*Semijoia\s*', ' ', p['name']).replace('Corrente ','Colar ',1).replace(' Dourada','').strip()
    esgot = '' if p['in_stock'] else '<span class="tag esg">Esgotado</span>'
    cards.append(f'''<div class="card" data-tipo="{tipo(p['name'])}" data-cor="{cor(p)}">
<div class="foto"><img loading="lazy" src="{html.escape(p['image_url'])}" alt="{html.escape(p['name'])}" referrerpolicy="no-referrer"><span class="tag">{cor(p)}</span>{esgot}</div>
<h3>{html.escape(nome)}</h3><p>{html.escape(p['description'])}</p><b>{brl(p['price'])}</b><a class="zap" href="{zap('Oi! Quero esta peça do catálogo: '+nome+' ('+brl(p['price'])+')')}" target="_blank" rel="noopener">Quero esta</a></div>''')
btn = lambda a,v,t,on='': f'<button data-{a}="{v}" class="{on}">{t}</button>'
page = f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Catálogo de Semijoias | GM Beauty</title><style>
:root{{--l:#7b4fb8;--lc:#efe7fa;--t:#2a2133}}*{{box-sizing:border-box}}
body{{margin:0;font-family:Georgia,'Times New Roman',serif;color:var(--t);background:#fff}}
header{{text-align:center;padding:42px 16px 20px;background:linear-gradient(#f6f0fd,#fff)}}
header small{{letter-spacing:.3em;color:var(--l);font:600 12px sans-serif}}
h1{{margin:6px 0;font-size:clamp(28px,5vw,44px);font-weight:400}}header p{{margin:0;font:15px sans-serif;color:#6b5f78}}
nav{{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;padding:10px 16px;position:sticky;top:0;background:#fffe;backdrop-filter:blur(6px);z-index:2}}
nav button{{border:1px solid var(--l);background:#fff;color:var(--l);border-radius:99px;padding:7px 16px;font:14px sans-serif;cursor:pointer}}
nav button.on{{background:var(--l);color:#fff}}nav i{{width:1px;background:#ddd}}
main{{max-width:1100px;margin:auto;padding:18px;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px}}
.card{{text-decoration:none;color:inherit;border:1px solid #eee;border-radius:14px;overflow:hidden;display:flex;flex-direction:column;break-inside:avoid;transition:.2s}}
.card:hover{{box-shadow:0 8px 24px #7b4fb824;transform:translateY(-2px)}}
.foto{{position:relative;aspect-ratio:1;background:var(--lc)}}.foto img{{width:100%;height:100%;object-fit:cover;display:block}}
.tag{{position:absolute;top:8px;left:8px;background:#fffd;font:600 11px sans-serif;padding:3px 9px;border-radius:99px;color:var(--l)}}.esg{{left:auto;right:8px;background:#333;color:#fff}}
.card h3{{margin:12px 12px 4px;font-size:16px;font-weight:600}}.card p{{margin:0 12px;font:13px/1.4 sans-serif;color:#6b5f78;flex:1}}
.card b{{margin:10px 12px 8px;color:var(--l);font:700 18px sans-serif}}
a.zap{{margin:0 12px 14px;text-align:center;background:#25d366;color:#fff;text-decoration:none;border-radius:99px;padding:9px;font:700 14px sans-serif}}
.fab{{position:fixed;right:16px;bottom:16px;background:#25d366;color:#fff;text-decoration:none;border-radius:99px;padding:12px 20px;font:700 15px sans-serif;box-shadow:0 6px 18px #0003;z-index:3}}
footer{{text-align:center;padding:30px 16px 50px;font:14px sans-serif;color:#6b5f78}}footer a{{color:var(--l);font-weight:600}}
.hide{{display:none!important}}
@media print{{nav,.fab,a.zap{{display:none}}main{{grid-template-columns:repeat(3,1fr)}}.card{{box-shadow:none!important}}header{{padding-top:0}}}}
</style></head><body>
<header><small>GM BEAUTY · UNIVERSO GM</small><h1>Catálogo de Semijoias</h1><p>{len(ps)} peças · Sorocaba, SP · embalagem para presente</p></header>
<nav id="f">{btn('tipo','','Todas','on')}{''.join(btn('tipo',t+'','Colares' if t=='Colar' else t+'s') for t in tipos)}<i></i>{btn('cor','','Todas as cores','on')}{btn('cor','Prata','Prata')}{btn('cor','Dourada','Dourada')}</nav>
<main>{''.join(cards)}</main>
<a class="fab" href="{zap('Oi! Vi o catálogo de semijoias e quero tirar uma dúvida.')}" target="_blank" rel="noopener">Falar no WhatsApp</a>
<footer>Preços e disponibilidade podem mudar.</footer>
<script>
const s={{tipo:'',cor:''}};
document.querySelectorAll('#f button').forEach(b=>b.onclick=()=>{{
 const k=b.dataset.tipo!==undefined?'tipo':'cor';s[k]=b.dataset[k];
 document.querySelectorAll('#f button').forEach(x=>{{if(k in x.dataset)x.classList.toggle('on',x===b)}});
 document.querySelectorAll('.card').forEach(c=>c.classList.toggle('hide',(s.tipo&&c.dataset.tipo!==s.tipo)||(s.cor&&c.dataset.cor!==s.cor)))}});
</script></body></html>'''
(d/'index.html').write_text(page, encoding='utf8')
print('ok', len(ps), 'produtos', tipos)
