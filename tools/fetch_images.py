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
KEEP_PNG = {"logo", "logo-wide", "about-founder", "about-outline", "about-precepts", "about-access", "banner-kuraoka", "banner-kanae"}
MAX_W = {"hero-staff": 2400, "group": 2000}


TRIM_SIDES = {"ph-24", "ph-168", "news-showacho"}  # 左右に単色の帯がある写真


def trim_sides(im):
    """左右の単色の帯（余白）を切り落とす。"""
    rgb = im.convert("RGB")
    w, h = rgb.size
    def flat(x):
        col = [rgb.getpixel((x, y)) for y in range(0, h, max(1, h // 60))]
        ref = col[0]
        return all(sum(abs(a - b) for a, b in zip(c, ref)) < 30 for c in col)
    left = 0
    while left < w // 3 and flat(left):
        left += 1
    right = w - 1
    while right > w * 2 // 3 and flat(right):
        right -= 1
    return im.crop((left + 2, 0, right - 1, h)) if (left or right < w - 1) else im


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
    if name in TRIM_SIDES:
        im = trim_sides(im)
    w = MAX_W.get(name, 1600)
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(OUT / f"{name}.webp", "WEBP", quality=78, method=6)
    # small version for phones / card thumbnails (faster decode, smoother scrolling)
    sm = im if im.width <= 800 else im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
    sm.save(OUT / f"{name}-m.webp", "WEBP", quality=76, method=6)
    print(f"ok {name}.webp {im.size} + {name}-m.webp {sm.size}")

if failed:
    print("FAILED:", ", ".join(failed))
    sys.exit(1)
