"""Explora fuentes de modelos CC0 y escribe report.json (se usa para armar assets/packs.json)."""
import json
import os
import re
import urllib.request

H = {"User-Agent": "Mozilla/5.0 (faceless-render asset explorer)"}
GH = {**H, "Authorization": f"Bearer {os.environ.get('GH_TOKEN', '')}", "Accept": "application/vnd.github+json"}
rep = {}


def get(url, headers=H, raw=False):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        b = r.read()
    return b if raw else b.decode("utf-8", "ignore")


def safe(key, fn):
    try:
        rep[key] = fn()
    except Exception as e:
        rep[key] = f"ERROR {e}"


def gh_tree(repo):
    info = json.loads(get(f"https://api.github.com/repos/{repo}", GH))
    br = info["default_branch"]
    t = json.loads(get(f"https://api.github.com/repos/{repo}/git/trees/{br}?recursive=1", GH))
    files = [x for x in t["tree"] if x["type"] == "blob"]
    models = [x for x in files if x["path"].lower().endswith((".glb", ".gltf", ".fbx", ".obj", ".blend", ".zip"))]
    by = {}
    for m in models:
        parts = m["path"].split("/")
        top = "/".join(parts[:2]) if len(parts) > 2 else parts[0]
        ext = m["path"].rsplit(".", 1)[-1].lower()
        by.setdefault(top, {}).setdefault(ext, 0)
        by[top][ext] += 1
    return {"branch": br, "license": (info.get("license") or {}).get("spdx_id"), "size_kb": info["size"], "truncated": t.get("truncated"),
            "n_files": len(files), "by_folder": by, "sample": [m["path"] for m in models[:30]]}


safe("kaykit_repos", lambda: [(r["full_name"], r["size"], r["default_branch"]) for r in
                              json.loads(get("https://api.github.com/orgs/KayKit-Game-Assets/repos?per_page=100", GH))])
for repo in ["beep2bleep/FreeAssetsByKenneyNLandQuaternius", "shorepine/kenney", "trebeljahr/quaternius-showcase",
             "KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0", "KayKit-Game-Assets/KayKit-City-Builder-Bits-1.0",
             "J-Ponzo/gltf-universal-animation-library", "Malcolmnixon/Quaternius-Ultimate-Spaceships-Pack"]:
    safe("tree:" + repo, lambda repo=repo: gh_tree(repo))


def kenney():
    out, page = [], 1
    while page < 15:
        html = get(f"https://kenney.nl/assets/category:3D?page={page}" if page > 1 else "https://kenney.nl/assets/category:3D")
        links = sorted(set(re.findall(r'href="(https://kenney\.nl/assets/[a-z0-9\-]+)"', html)))
        links = [l for l in links if "category" not in l and "tag" not in l]
        new = [l for l in links if l not in out]
        if not new:
            break
        out += new
        page += 1
    res = []
    for l in out:
        try:
            h = get(l)
            z = re.findall(r'href="([^"]+\.zip)"', h)
            res.append((l, z[:2]))
        except Exception as e:
            res.append((l, f"ERR {e}"))
    return res


safe("kenney_3d", kenney)


def quaternius():
    html = get("https://quaternius.com/assets.html")
    packs = sorted(set(re.findall(r'href="(packs/[^"]+\.html)"', html)))
    res = []
    for p in packs:
        try:
            h = get("https://quaternius.com/" + p)
            dl = re.findall(r'href="([^"]+)"[^>]*>\s*(?:<[^>]+>\s*)*(?:Download|DOWNLOAD|Free)', h)
            any_links = [x for x in re.findall(r'href="([^"]+)"', h) if any(k in x for k in ("drive.google", ".zip", "itch.io", "poly.pizza", "opengameart"))]
            res.append((p, dl[:3], any_links[:6]))
        except Exception as e:
            res.append((p, f"ERR {e}"))
    return res


safe("quaternius", quaternius)
safe("polyhaven_models", lambda: len(json.loads(get("https://api.polyhaven.com/assets?t=models"))))
safe("polyhaven_hdris", lambda: len(json.loads(get("https://api.polyhaven.com/assets?t=hdris"))))
safe("polyhaven_sample", lambda: get("https://api.polyhaven.com/files/abandoned_parking")[:600])
json.dump(rep, open("report.json", "w"), indent=1, ensure_ascii=False)
print({k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in rep.items()})
