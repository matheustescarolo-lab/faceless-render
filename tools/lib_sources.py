"""Arma la matriz de paquetes a importar (Kenney, Quaternius, KayKit). Escribe matrix=... en $GITHUB_OUTPUT.
Uso: python tools/lib_sources.py [filtro_regex]"""
import json
import os
import re
import sys
import urllib.request

H = {"Authorization": f"Bearer {os.environ.get('GH_TOKEN', '')}", "Accept": "application/vnd.github+json", "User-Agent": "faceless"}
FILTER = re.compile(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else None


def api(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60) as r:
        return json.loads(r.read())


def folders(repo, prefix, depth):
    info = api(f"https://api.github.com/repos/{repo}")
    t = api(f"https://api.github.com/repos/{repo}/git/trees/{info['default_branch']}?recursive=1")
    out = set()
    for x in t["tree"]:
        p = x["path"]
        if p.startswith(prefix) and p.lower().endswith((".glb", ".gltf", ".fbx", ".obj")):
            parts = p[len(prefix):].split("/")
            if len(parts) > depth:
                out.add(prefix + "/".join(parts[:depth]))
    return sorted(out)


items = []
for f in folders("shorepine/kenney", "3d/", 1):
    items.append({"repo": "shorepine/kenney", "path": f, "pack": "kenney-" + f.split("/")[-1], "source": "Kenney (kenney.nl)"})
for f in folders("trebeljahr/quaternius-showcase", "public/glb/", 1):
    name = re.sub(r"[^a-z0-9]+", "-", f.split("/")[-1].lower()).strip("-").replace("-pack", "")
    items.append({"repo": "trebeljahr/quaternius-showcase", "path": f, "pack": "quaternius-" + name, "source": "Quaternius (quaternius.com)"})
for r in api("https://api.github.com/users/KayKit-Game-Assets/repos?per_page=100"):
    nm = r["name"]
    if not nm.startswith("KayKit"):
        continue
    pack = "kaykit-" + re.sub(r"[^a-z0-9]+", "-", nm.lower().replace("kaykit-", "").replace("-1.0", "")).strip("-")
    items.append({"repo": r["full_name"], "path": "addons", "pack": pack, "source": "KayKit (Kay Lousberg)"})
if FILTER:
    items = [i for i in items if FILTER.search(i["pack"])]
print(len(items), "paquetes:", [i["pack"] for i in items])
gh = os.environ.get("GITHUB_OUTPUT")
if gh:
    with open(gh, "a") as f:
        f.write(f"matrix={json.dumps({'include': items})}\n")
