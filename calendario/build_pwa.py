#!/usr/bin/env python3
"""Gera a versão instalável (PWA) do calendário na pasta ./app

Uso:  python3 build_pwa.py
Depois publique a pasta ./app em qualquer hospedagem HTTPS (GitHub Pages, Netlify, Firebase Hosting...).
Sempre que editar Calendario_GM_Beauty_Sync.html, rode este script de novo.
"""
import base64, hashlib, json, re
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "Calendario_GM_Beauty_Sync.html"
OUT = HERE / "app"
(OUT / "icons").mkdir(parents=True, exist_ok=True)

html = SRC.read_text(encoding="utf-8")

def save_icon(link_re, name):
    m = re.search(link_re, html)
    path = OUT / "icons" / name
    path.write_bytes(base64.b64decode(m.group(1)))
    return "icons/" + name

apple = save_icon(r'<link rel="apple-touch-icon" href="data:image/png;base64,([^"]+)"', "apple-touch-icon.png")
manifest_src = json.loads(base64.b64decode(
    re.search(r'<link rel="manifest" href="data:application/json;base64,([^"]+)"', html).group(1)))
icons = []
for ic in manifest_src["icons"]:
    size = ic["sizes"].split("x")[0]
    data = re.sub(r"^data:image/png;base64,", "", ic["src"])
    (OUT / "icons" / f"icon-{size}.png").write_bytes(base64.b64decode(data))
    icons.append({"src": f"icons/icon-{size}.png", "sizes": ic["sizes"], "type": "image/png", "purpose": "any"})
    # versão "maskable" (Android recorta o ícone em círculo/quadrado arredondado)
    icons.append({"src": f"icons/icon-{size}.png", "sizes": ic["sizes"], "type": "image/png", "purpose": "maskable"})

manifest = {
    "name": manifest_src["name"],
    "short_name": manifest_src["short_name"],
    "description": "Planejamento, roteiro e controle de gravação de conteúdo da GM Beauty",
    "lang": "pt-BR",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": manifest_src["background_color"],
    "theme_color": manifest_src["theme_color"],
    "icons": icons,
}
(OUT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

# --- HTML: troca ícones/manifest embutidos por arquivos reais + registra service worker
html = re.sub(r'<link rel="apple-touch-icon" href="data:[^"]+">', f'<link rel="apple-touch-icon" href="{apple}">', html)
html = re.sub(r'<link rel="icon" type="image/png" sizes="192x192" href="data:[^"]+">',
              '<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">', html)
html = re.sub(r'<link rel="manifest" href="data:[^"]+">', '<link rel="manifest" href="manifest.webmanifest">', html)
html = html.replace("<meta charset=\"UTF-8\">", "<meta charset=\"UTF-8\">", 1)
html = html.replace('content="width=device-width, initial-scale=1.0"',
                    'content="width=device-width, initial-scale=1.0, viewport-fit=cover"', 1)
sw_reg = """<script>
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("sw.js").catch(console.error));
}
</script>
</body>"""
html = html.replace("</body>", sw_reg, 1)
(OUT / "index.html").write_text(html, encoding="utf-8")

# --- Service worker: versão muda sozinha quando o conteúdo muda
version = hashlib.sha1(html.encode()).hexdigest()[:10]
(OUT / "sw.js").write_text(f"""// gerado por build_pwa.py — não edite à mão
const CACHE = "gm-calendario-{version}";
const CORE = ["./", "index.html", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png"];

self.addEventListener("install", (e) => {{
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
}});

self.addEventListener("activate", (e) => {{
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
}});

self.addEventListener("fetch", (e) => {{
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // Dados do Firestore: sempre direto na rede (o próprio Firebase cuida do modo offline)
  if (url.hostname.endsWith("googleapis.com") && url.pathname.includes("/google.firestore")) return;
  if (url.hostname === "firestore.googleapis.com") return;

  // Páginas: rede primeiro (pega atualização), cache se estiver sem internet
  if (req.mode === "navigate") {{
    e.respondWith(fetch(req).then((r) => {{
      const copy = r.clone(); caches.open(CACHE).then((c) => c.put("index.html", copy)); return r;
    }}).catch(() => caches.match("index.html")));
    return;
  }}
  // Fontes, Firebase SDK, ícones: usa cache e atualiza em segundo plano
  e.respondWith(caches.match(req).then((hit) => {{
    const net = fetch(req).then((r) => {{
      if (r && (r.ok || r.type === "opaque")) {{ const copy = r.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }}
      return r;
    }}).catch(() => hit);
    return hit || net;
  }}));
}});
""", encoding="utf-8")
print("PWA gerado em", OUT, "— versão", version)
