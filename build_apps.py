# Arma las 4 apps del dueño (ventas, soporte, familias, sistema) a partir de admin.html.
# Uso: python3 build_apps.py   (se corre cada vez que cambia admin.html)
import json, re

APPS = {
    "ventas":   ("Comitag Ventas",   "#16a34a", "Pedidos, planilla, cupones y stock"),
    "soporte":  ("Comitag Soporte",  "#2563eb", "Chats con las familias"),
    "familias": ("Comitag Familias", "#ea580c", "Fichas, dispositivos, anuncios y encuestas"),
    "sistema":  ("Comitag Sistema",  "#475569", "Resumen, números, estado y actividad"),
}
src = open("admin.html", encoding="utf-8").read()
for app, (name, color, desc) in APPS.items():
    h = src.replace('<html lang="es">', f'<html lang="es" data-app="{app}">', 1)
    h = re.sub(r"<title>.*?</title>", f"<title>{name}</title>", h, count=1)
    h = h.replace('href="/admin-icon.png"', f'href="/{app}-icon.png"')
    h = h.replace('href="/admin-manifest.json"', f'href="/{app}-manifest.json"')
    h = h.replace('content="Comitag Admin"', f'content="{name}"')
    h = h.replace('<meta name="mobile-web-app-capable" content="yes">',
                  f'<meta name="mobile-web-app-capable" content="yes">\n<meta name="theme-color" content="{color}">', 1)
    assert f'data-app="{app}"' in h and f"/{app}-manifest.json" in h
    open(f"{app}.html", "w", encoding="utf-8").write(h)
    json.dump({
        "id": f"/{app}", "name": name, "short_name": name.replace("Comitag ", ""), "description": desc,
        "start_url": f"/{app}", "scope": f"/{app}", "display": "standalone",
        "background_color": "#f4f3ef", "theme_color": color, "lang": "es",
        "icons": [{"src": f"/{app}-icon.png", "sizes": "180x180", "type": "image/png"},
                  {"src": f"/{app}-icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"}],
    }, open(f"{app}-manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", app)

v = json.load(open("vercel.json", encoding="utf-8"))
rw = [r for r in v["rewrites"] if r["source"].lstrip("/") not in APPS]
rw += [{"source": f"/{a}", "destination": f"/{a}.html"} for a in APPS]
v["rewrites"] = rw
srcs = {h["source"] for h in v.get("headers", [])}
nc = [{"key": "Cache-Control", "value": "no-cache, must-revalidate"}]
for a in APPS:
    for s in (f"/{a}", f"/{a}.html"):
        if s not in srcs: v.setdefault("headers", []).append({"source": s, "headers": nc})
json.dump(v, open("vercel.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open("vercel.json", "a").write("\n")
