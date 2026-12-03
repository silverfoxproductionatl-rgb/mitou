"""既存サイト (mitouph.com) の写真・ロゴを取得し、assets/img/ に最適化して保存する。

GitHub Actions (.github/workflows/fetch-images.yml) から実行される想定。
ローカルでも `python tools/fetch_images.py` で実行可能（要 Pillow）。
"""
import io
import json
import pathlib
import sys
import urllib.request

from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)
MANIFEST = json.loads((ROOT / "tools" / "images.json").read_text(encoding="utf-8"))
UA = {"User-Agent": "Mozilla/5.0 (site-renewal asset fetch)"}
KEEP_PNG = {"logo", "logo-mark"}
MAX_W = {"hero-staff": 2400, "group": 2000}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


failed = []
for name, urls in MANIFEST.items():
    if name.startswith("_"):
        continue
    data = None
    for u in urls:
        try:
            data = fetch(u)
            Image.open(io.BytesIO(data)).verify()
            break
        except Exception as e:  # noqa: BLE001
            print(f"  ! {name}: {u} -> {e}")
            data = None
    if data is None:
        failed.append(name)
        continue
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
    if name in KEEP_PNG:
        (OUT / f"{name}.png").write_bytes(data)
        print(f"ok {name}.png {im.size}")
        continue
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    w = MAX_W.get(name, 1600)
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(OUT / f"{name}.webp", "WEBP", quality=78, method=6)
    print(f"ok {name}.webp {im.size}")

if failed:
    print("FAILED:", ", ".join(failed))
    sys.exit(1)
