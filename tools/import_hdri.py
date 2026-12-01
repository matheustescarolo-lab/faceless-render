"""Baja HDRIs CC0 de Poly Haven (1k .hdr) a assets/lib/hdri/ + index. Uso: python tools/import_hdri.py [cantidad]"""
import json
import sys
import urllib.request
from pathlib import Path

N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
OUT = Path("assets/lib/hdri"); OUT.mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "faceless-render (CC0 HDRI importer)"}


def get(u, raw=False):
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=120) as r:
        b = r.read()
    return b if raw else json.loads(b)


assets = get("https://api.polyhaven.com/assets?t=hdris")
want = {"skies": 20, "outdoor": 16, "studio": 10, "indoor": 10, "sunrise-sunset": 8, "night": 6, "urban": 8, "nature": 8}
picked, idx = set(), []
for cat, n in want.items():
    cand = sorted(((k, v) for k, v in assets.items() if cat in v.get("categories", []) and k not in picked),
                  key=lambda kv: -kv[1].get("download_count", 0))[:n]
    for k, v in cand:
        picked.add(k)
        try:
            f = get(f"https://api.polyhaven.com/files/{k}")
            url = f["hdri"]["1k"]["hdr"]["url"]
            (OUT / f"{k}.hdr").write_bytes(get(url, raw=True))
            idx.append({"name": k, "file": f"hdri/{k}.hdr", "categories": v.get("categories", []), "license": "CC0-1.0", "source": "Poly Haven"})
            print("ok", k, flush=True)
        except Exception as e:
            print("err", k, e, flush=True)
        if len(idx) >= N:
            break
    if len(idx) >= N:
        break
(OUT / "index.json").write_text(json.dumps(idx, indent=0), encoding="utf-8")
print(len(idx), "HDRIs")
