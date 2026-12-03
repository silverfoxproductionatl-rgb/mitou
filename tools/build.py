"""静的HTMLを生成するビルドスクリプト。

`python tools/build.py` で各ページの index.html を再生成します。
文章・店舗・施設などのデータは tools/content.py にまとめています。
"""
import pathlib
from urllib.parse import quote
from html import escape

from content import (CARE_GROUPS, CHILDCARE, COMPANY, HISTORY, HOMES, NEWS,
                     PHARMACIES, PRECEPTS, SCHOOLS, STAFF, SITE)

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = SITE["base"]  # GitHub Pages のサブパス

NAV = [
    ("concept", "強み", f"{BASE}/#concept"),
    ("pharmacy", "薬局事業", f"{BASE}/pharmacy/"),
    ("care", "介護事業", f"{BASE}/care/"),
    ("school", "スクール事業", f"{BASE}/school/"),
    ("childcare", "保育事業", f"{BASE}/childcare/"),
    ("company", "会社案内", f"{BASE}/company/"),
    ("recruit", "採用情報", f"{BASE}/recruit/"),
    ("news", "お知らせ", f"{BASE}/news/"),
]

SVG = {
    "line": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3C6.5 3 2 6.6 2 11c0 3.9 3.5 7.2 8.3 7.9.3.1.8.2.9.5.1.3.1.7 0 1l-.1.9c0 .3-.2 1 .9.5s5.9-3.5 8-5.9C21.4 14.4 22 12.8 22 11c0-4.4-4.5-8-10-8z"/></svg>',
    "tel": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2"/></svg>',
    "map": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0119 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".9" fill="currentColor" stroke="none"/></svg>',
    "ext": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1h5"/></svg>',
    # quick-link icons
    "pharmacy": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="5" y="9" width="22" height="18" rx="4"/><path d="M11 9V6h10v3M16 13v10M11 18h10"/></svg>',
    "care": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M16 27s-10-6-10-13a5.5 5.5 0 0110-3 5.5 5.5 0 0110 3c0 7-10 13-10 13z"/></svg>',
    "school": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 12l13-6 13 6-13 6z"/><path d="M9 15v6c3 3 11 3 14 0v-6M29 12v8"/></svg>',
    "childcare": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="16" cy="10" r="4.5"/><path d="M7 27c1-6 4.5-9 9-9s8 3 9 9"/></svg>',
    "company": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M6 27V8l10-3v22M16 12h10v15M4 27h24M10 12h2M10 17h2M10 22h2M20 17h2M20 22h2"/></svg>',
    "recruit": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="11" cy="11" r="4"/><circle cx="22" cy="12" r="3.2"/><path d="M3 26c.8-5 4-7.5 8-7.5s7.2 2.5 8 7.5M19 19.5c4 0 8 1.5 9 6.5"/></svg>',
    "news": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="5" y="6" width="22" height="20" rx="3"/><path d="M10 12h12M10 17h12M10 22h7"/></svg>',
}

def img(name, alt, cls="", eager=False, pos="", sizes="(max-width: 640px) 50vw, 420px"):
    style = f' style="object-position:{pos}"' if pos else ""
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    if name.startswith(("logo", "about-", "banner-")):
        src = f'src="{BASE}/assets/img/{name}.png"'
    else:
        p = f"{BASE}/assets/img/{name}"
        src = f'src="{p}.webp" srcset="{p}-m.webp 800w, {p}.webp 1600w" sizes="{sizes}"'
    return f'<img {src} alt="{escape(alt)}" {load}{style}{" class=" + chr(34) + cls + chr(34) if cls else ""}>'


def maps_link(addr):
    from urllib.parse import quote
    return f"https://www.google.com/maps/search/?api=1&query={quote(addr)}"


def dl(rows):
    return '<dl class="dl">' + "".join(f"<dt>{escape(k)}</dt><dd>{v}</dd>" for k, v in rows) + "</dl>"


def tel(n):
    return f'<a href="tel:{n.replace("-", "")}">{n}</a>'


def card(title, *, k="", summary="", detail="", image=None, alt="", cls="", pos="", portrait=False, date="", contain=False):
    classes = ["card"]
    if portrait: classes.append("card--portrait")
    if contain: classes.append("card--contain")
    if cls: classes.append(cls)
    media = f'<div class="card-media">{img(image, alt or title, pos=pos)}</div>'
    date_html = f'<span class="date">{date}</span>' if date else ""
    k_html = f'<span class="k">{k}</span>' if k else ""
    sum_html = f"<p>{summary}</p>" if summary else ""
    return (f'<article class="{" ".join(classes)}" data-card>{media}'
            f'<span class="card-more" aria-hidden="true">+</span>'
            f'<div class="card-text">{date_html}{k_html}<h3>{title}</h3>{sum_html}</div>'
            f'<div class="card-detail">{detail}</div></article>')


def head(title, desc, path):
    full = f"{title} | {SITE['name']}" if title else f"{SITE['name']} | {SITE['tagline']}"
    return f"""<!DOCTYPE html>
<html lang="ja" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(full)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#2f6a4d">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(full)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{SITE['url']}/assets/img/hero-staff.webp">
<link rel="icon" href="{BASE}/assets/img/about-outline.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@400;600&display=swap">
<link rel="stylesheet" href="{BASE}/assets/css/style.css">
<script defer src="{BASE}/assets/js/main.js"></script>
</head>
<body>
<a class="skip" href="#main">本文へスキップ</a>
"""


def header(active):
    items = "".join(
        f'<li><a href="{href}"{" aria-current=" + chr(34) + "page" + chr(34) if key == active else ""}>{label}</a></li>'
        for key, label, href in NAV)
    return f"""<header class="site-header">
  <div class="hdr-in">
    <a class="brand" href="{BASE}/" aria-label="{SITE['name']} トップページ">
      <span class="brand-plate"><img src="{BASE}/assets/img/logo-wide.png" alt="Mitou" width="625" height="251"></span>
      <span class="brand-name">みとうメディカル</span>
    </a>
    <nav class="site-nav" id="site-nav" aria-label="メインメニュー">
      <ul>{items}</ul>
      <div class="nav-cta">
        <a class="btn btn-line" href="{SITE['line']}" target="_blank" rel="noopener">{SVG['line']}LINEでお問い合わせ</a>
        <a class="btn btn-tel" href="tel:{SITE['tel'].replace('-', '')}">{SVG['tel']}TEL {SITE['tel']}</a>
        <a class="btn btn-tel btn-ig" href="https://www.instagram.com/mitoumedicalco.ltd/" target="_blank" rel="noopener">{SVG['ig']}公式Instagram</a>
      </div>
    </nav>
    <div class="hdr-cta">
      <a class="ig-link" href="https://www.instagram.com/mitoumedicalco.ltd/" target="_blank" rel="noopener" aria-label="みとうメディカル公式Instagram（新しいタブで開きます）">{SVG['ig']}</a>
      <a class="btn btn-tel" href="tel:{SITE['tel'].replace('-', '')}">{SVG['tel']}{SITE['tel']}</a>
      <a class="btn btn-line" href="{SITE['line']}" target="_blank" rel="noopener">{SVG['line']}お問い合わせ</a>
    </div>
    <button class="menu-btn" type="button" aria-label="メニュー" aria-controls="site-nav" aria-expanded="false"><span></span><span></span><span></span></button>
  </div>
</header>
"""


def cta_block():
    return f"""<section class="section glow cta" aria-labelledby="cta-h">
  <div class="wrap reveal">
    <div class="panel">
      <span class="eyebrow">Contact</span>
      <h2 id="cta-h" style="font-size:clamp(22px,3vw,32px)">ご相談・お問い合わせ</h2>
      <p class="lead" style="margin-top:12px">お薬のこと、介護のこと、保育のこと。ささいなことでもお気軽にご相談ください。</p>
      <a class="tel-big" href="tel:{SITE['tel'].replace('-', '')}">TEL {SITE['tel']}</a>
      <p class="note">受付時間：{SITE['hours']}（代表）／ <span style="white-space:nowrap">FAX {SITE['fax']}</span></p>
      <div class="cta-actions">
        <a class="btn btn-primary" href="{SITE['line']}" target="_blank" rel="noopener">{SVG['line']}LINEでお問い合わせ</a>
        <a class="btn btn-ghost" href="{BASE}/company/#access">{SVG['map']}アクセス</a>
      </div>
      <p class="note" style="margin-top:14px">各店舗・施設へのお問い合わせは、それぞれのページに記載の電話番号へお願いいたします。</p>
    </div>
  </div>
</section>
"""


def about_block():
    items = [("message", "創業者あいさつ", "Message", "about-founder", "創業者の写真"),
             ("outline", "会社概要", "Outline", "about-outline", "みとうメディカルのロゴ"),
             ("precepts", "みとうメディカルの20訓", "20 Precepts", "about-precepts", "みとうメディカル20訓の書")]
    cards = "".join(
        f'<a class="about-card{" pikon" if a == "message" else ""}" href="{BASE}/company/#{a}"><span class="about-media">{img(im, alt)}</span>'
        f'<span class="about-text"><small>{en}</small><b>{t}</b></span></a>'
        for a, t, en, im, alt in items)
    return f"""<section class="about-mini" aria-labelledby="about-h">
  <div class="wrap">
    <div class="about-mini-head reveal"><span class="eyebrow">About us</span><h2 id="about-h">みとうメディカルについて</h2></div>
    <div class="about-grid reveal-stagger">{cards}</div>
    <div class="partner-banners reveal">
      <a href="http://www.kuraokaclinic.com/" target="_blank" rel="noopener"><img src="{BASE}/assets/img/banner-kuraoka.png" alt="Kuraoka Clinic バイリンガルの最先端医療サービス" loading="lazy"></a>
      <a href="http://kanaedental.com/" target="_blank" rel="noopener"><img src="{BASE}/assets/img/banner-kanae.png" alt="かなえデンタルクリニック" loading="lazy"></a>
    </div>
    <div class="home-access reveal" id="access">
      <div class="home-access-head">
        <span class="eyebrow">Access</span><h2>アクセスマップ</h2>
        <p>{SITE['zip']} {SITE['address']}<br>地下鉄御堂筋線「長居」駅 5番出口すぐ</p>
        <a class="btn btn-ghost" href="{maps_link(SITE['zip'] + ' ' + SITE['address'])}" target="_blank" rel="noopener">{SVG['map']}Googleマップで開く</a>
      </div>
      <div class="map"><iframe title="みとうメディカル株式会社 地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={quote(SITE['zip'] + ' ' + SITE['address'])}&z=16&output=embed"></iframe></div>
    </div>
  </div>
</section>
"""


def footer():
    links = "".join(f'<li><a href="{h}">{l}</a></li>' for _, l, h in NAV)
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-brand">
        <span class="brand-plate"><img src="{BASE}/assets/img/logo-wide.png" alt="Mitou" width="625" height="251" loading="lazy"></span>
        <p style="margin:0;font-weight:600;letter-spacing:.1em">{SITE['name']}</p>
        <p style="margin:6px 0 0">{SITE['zip']} {SITE['address']}<br>TEL {tel(SITE['tel'])}　FAX {SITE['fax']}<br>受付時間：{SITE['hours']}</p>
      </div>
      <div><h4>MENU</h4><ul>{links}</ul></div>
      <div><h4>LINKS</h4><ul>
        <li><a href="{SITE['line']}" target="_blank" rel="noopener">公式LINE（お問い合わせ）</a></li>
        <li><a href="https://www.instagram.com/mitoumedicalco.ltd/" target="_blank" rel="noopener">公式Instagram</a></li>
        <li><a href="http://www.kuraokaclinic.com/" target="_blank" rel="noopener">Kuraoka Clinic（バイリンガルの医療サービス）</a></li>
        <li><a href="http://kanaedental.com/" target="_blank" rel="noopener">かなえデンタルクリニック</a></li>
        <li><a href="{BASE}/care/#disclosure">重要事項説明書（介護事業）</a></li>
      </ul></div>
    </div>
    <div class="foot-bottom">
      <span>Copyright © Mitou Medical CO.,LTD All Rights Reserved.<br><small>本サイトはリニューアル提案用のプレビューです（検索エンジン非公開）。</small></span>
      <span class="credit">Website designed by <a href="https://silverfoxpro.com/jap/" target="_blank" rel="noopener" style="white-space:nowrap">Silver Fox Production ATL, Inc.</a></span>
    </div>
  </div>
</footer>
</body>
</html>
"""


def page_hero(eyebrow, title, sub, image, alt, pos="50% 50%"):
    return f"""<section class="page-hero">
  {img(image, alt, eager=True, pos=pos, sizes="100vw")}
  <div class="glass-title reveal"><span class="eyebrow">{eyebrow}</span><h1>{title}</h1>{f'<p>{sub}</p>' if sub else ''}</div>
</section>
"""


def crumbs(label):
    return f'<nav class="crumbs wrap" aria-label="パンくず"><ol><li><a href="{BASE}/">ホーム</a></li><li aria-current="page">{label}</li></ol></nav>'


def write(path, html):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html, encoding="utf-8")
    print("wrote", path)


def detail_actions(*buttons):
    return '<div class="sheet-actions">' + "".join(buttons) + "</div>"


def btn(href, label, kind="ghost", icon="arrow", ext=False):
    t = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a class="btn btn-{kind}" href="{href}"{t}>{SVG[icon]}{label}</a>'


def yt(vid, title):
    return (f'<button class="yt" type="button" data-id="{vid}" data-title="{escape(title)}" aria-label="動画を再生：{escape(title)}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy"><span class="play"></span>'
            f'<span class="cap">{escape(title)}</span></button>')


# ===================================================================== pages

def build_home():
    biz = [
        dict(t="薬局事業", k="Pharmacy", img="ph-160", cls="s7 tall m-full",
             s="大阪市住吉区・阿倍野区に10店舗。調剤から服薬指導、在宅のフォローまで。",
             d="みとうメディカル株式会社薬局部門は、本店および各支店ともに地域に根ざした薬局づくりをめざし、単に薬の販売だけではなく、調剤から来院者の服薬指導、栄養指導、ヘルパー派遣と一環管理をすることで、ご家族全員が安心して暮らせるように、スタッフ一丸となって取り組んでおります。",
             href="/pharmacy/"),
        dict(t="介護事業", k="Care", img="care-122", cls="s5 tall",
             s="デイサービス、小規模多機能、グループホーム、特定施設、在宅支援。",
             d="スタッフがしっかりと成長できるよう、初任者研修や実務者研修を通じてスキルアップをサポートしています。また、介護現場での人手不足を補うため、外国人留学生や特定技能の受け入れにも力を入れています。多様な背景を持つ仲間たちと一緒に、皆さまに質の高いサービスをお届けできるよう、日々取り組んでいます。",
             href="/care/"),
        dict(t="スクール事業", k="School", img="school-class", cls="s4",
             s="介護職員初任者研修・介護福祉士実務者研修。",
             d="未経験者の方、介護福祉士の受験をお考えの方向けに研修スクールを行っています。",
             href="/school/"),
        dict(t="保育事業", k="Childcare", img="child-140", cls="s4",
             s="大阪市認可のみとう保育ルーム・みとう保育園。",
             d="お子さま一人ひとりを大切にし、保護者からも信頼され、地域のみなさまにも愛される保育園をめざします。",
             href="/childcare/"),
    ]
    biz_cards = "".join(
        card(b["t"], k=b["k"], summary=b["s"], image=b["img"], cls=b["cls"],
             detail=f'<span class="k">{b["k"]}</span><h2>{b["t"]}</h2><p>{b["d"]}</p>'
                    + detail_actions(btn(BASE + b["href"], "詳細を見る", "primary")))
        for b in biz)
    biz_cards += card("派遣事業", k="Dispatch", summary="現在準備中です。", image="group", alt="みとうメディカルグループのスタッフ集合写真", cls="s4",
                      detail='<span class="k">Dispatch</span><h2>派遣事業</h2><p>派遣事業は現在準備中です。詳細が決まりしだい、お知らせいたします。</p>')

    news_cards = "".join(news_card(n, "feature" if i == 0 else "") for i, n in enumerate(NEWS[:3]))

    QUICK = {
        "pharmacy": ("ph-160", "みとう薬局 あびこ店の外観",
                     "<p>大阪市住吉区・阿倍野区に10店舗。本店および各支店ともに地域に根ざした薬局づくりをめざし、単に薬の販売だけではなく、調剤から来院者の服薬指導、栄養指導、ヘルパー派遣と一環管理をすることで、ご家族全員が安心して暮らせるように取り組んでいます。</p>"
                     "<ul><li>住吉区：本店・清水丘店・美戸薬局・西みとう薬局・センター店・あびこ店</li><li>阿倍野区：西田辺店・阪南店・北畠店・しらかば薬局</li></ul>"),
        "care": ("care-122", "八尾みとうの里の外観",
                 "<p>大阪市・堺市・八尾市で、施設介護と在宅介護の両面から地域の暮らしを支えています。初任者研修や実務者研修を通じたスキルアップ、外国人留学生や特定技能の受け入れにも力を入れています。</p>"
                 "<ul><li>通所介護（デイサービス）3事業所</li><li>小規模多機能型居宅介護 3事業所</li><li>グループホーム 4事業所</li><li>特定施設 3事業所</li><li>在宅部門（居宅介護支援・訪問介護）</li></ul>"),
        "school": ("school-class", "研修スクールの講義風景",
                   "<p>未経験者の方、介護福祉士の受験をお考えの方向けに研修スクールを行っています（大阪市住吉区長居西 みとう研修センター）。</p>"
                   "<ul><li>みとう介護職員初任者研修：未経験の方向け、約2～3か月</li><li>みとう介護福祉士実務者研修：介護福祉士の受験をお考えの方向け、約半年</li></ul>"),
        "childcare": ("child-140", "みとう保育ルームで遊ぶ子どもたち",
                      "<p>お子さま一人ひとりを大切にし、保護者からも信頼され、地域のみなさまにも愛される保育園をめざします。</p>"
                      "<ul><li>大阪市認可小規模保育園 みとう保育ルーム（6カ月～2歳児）</li><li>大阪市認可保育所 みとう保育園（6カ月～5歳児）</li></ul>"),
        "company": ("group", "みとうメディカルグループの集合写真",
                    "<p>昭和47（1972）年、町の小さな薬局から歴史をスタート。「軽医療と福祉の融合」という理念のもと、薬の提供から看取りまでを担える存在として地域貢献をめざしています。</p>"
                    + dl([("設立", "昭和63年7月8日"), ("代表者", "倉岡　七恵"), ("所在地", "大阪府大阪市住吉区長居東4-6-8"), ("従業員数", "392名（2024年4月1日時点）")])),
        "recruit": ("colleague-2", "屋外イベントで乾杯するスタッフ",
                    "<p>「安心して一つの街に暮らせる社会をつくる」ためのサービスの提供を使命とし、一緒に働いてくれる方を募集しています。</p>"
                    + dl([("求める人物像", "健康で明るく、笑顔で楽しく働ける人"), ("社風", "走りながら考える。即行動。")])
                    + "<p style=\"margin-top:14px\">薬剤師・受付事務・介護スタッフなど、先輩スタッフの声もご覧いただけます。</p>"),
    }
    quick = "".join(
        f'<article class="qcard" data-card data-img="{BASE}/assets/img/{QUICK[key][0]}.webp" data-alt="{QUICK[key][1]}">'
        f'{SVG[key]}<b>{l}</b><small>{key.upper()}</small>'
        f'<div class="card-detail"><span class="k">{key.upper()}</span><h2>{l}</h2>{QUICK[key][2]}'
        + detail_actions(btn(h, "詳細を見る", "primary")) + '</div></article>'
        for key, l, h in NAV if key in QUICK)

    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization",'
          f'"name":"{SITE["name"]}","url":"https://www.mitouph.com/","telephone":"+81-6-6607-0404",'
          '"foundingDate":"1988-07-08","address":{"@type":"PostalAddress","postalCode":"558-0004",'
          '"addressRegion":"大阪府","addressLocality":"大阪市住吉区","streetAddress":"長居東4-6-8","addressCountry":"JP"}}</script>\n')
    html = head("", SITE["desc"], "/").replace("</head>", ld + "</head>") + header("home") + f"""<main id="main">
<section class="hero" aria-label="メインビジュアル">
  {img("hero-staff", "笑顔で並ぶみとうメディカルのスタッフ", eager=True, sizes="100vw")}
  <div class="hero-glass glass-title reveal">
    <span class="eyebrow">Since 1972 ― Osaka</span>
    <h1>安心して一つの街に<br>暮らせる社会をつくる。</h1>
    <p class="hero-sub">薬局・介護・保育・介護スクール。<br class="sp">大阪市住吉区のみとうメディカル株式会社です。</p>
    <div class="hero-actions">
      <a class="btn btn-ghost" href="#business">{SVG['arrow']}事業を見る</a>
      <a class="btn btn-line" href="{SITE['line']}" target="_blank" rel="noopener">{SVG['line']}お問い合わせ</a>
    </div>
  </div>
  <span class="hero-scroll" aria-hidden="true">SCROLL</span>
</section>

<section class="section first" aria-label="メニュー">
  <div class="wrap"><div class="quick" data-anim="drop" data-group="quick" aria-label="事業・会社の概要">{quick}</div></div>
</section>

<section class="section glow" id="concept" aria-labelledby="concept-h">
  <div class="wrap">
    <div class="split">
      <div class="reveal">
        <span class="eyebrow">Concept</span>
        <h2 id="concept-h" style="font-size:clamp(24px,3.2vw,36px)">ちょっとしたことでも<br>頼られる存在に。</h2>
        <p class="lead" style="margin-top:18px">「お客さまが抱える日常生活への不安を少しでも解消したい」。そういった思いで、みとうメディカルグループ従業員一同、みなさまへのサービスにあたっています。ちょっとしたことでも頼られる存在であることが、みとうメディカルの強みだと考えています。</p>
        <p>昭和47年（1972年）、町の小さな薬局から歴史をスタート。大阪府大阪市住吉区・阿倍野区を中心に店舗を増やし、平成13年（2001年）には介護保険制度の導入にともない介護事業にも乗り出しました。幼いお子さまから高齢者の方まで、保育・医療・介護と、地域のみなさまの暮らしにかかせないサービスを幅広く提供できる体制を整えています。</p>
        <p>これからも、ちょっとしたことでも頼られる「みとうさん」でいられるように。</p>
      </div>
      <div class="split-media reveal">{img("group", "みとうメディカルグループのスタッフ集合写真")}</div>
    </div>
    <div class="stats reveal-stagger">
      <div class="stat"><b>1972<small>年</small></b><span>町の小さな薬局から創業</span></div>
      <div class="stat"><b>10<small>店舗</small></b><span>住吉区・阿倍野区の調剤薬局</span></div>
      <div class="stat"><b>392<small>名</small></b><span>従業員数（2024年4月1日時点）</span></div>
      <div class="stat"><b>5<small>事業</small></b><span>薬局・介護・スクール・保育・派遣</span></div>
    </div>
  </div>
</section>

<section class="section tint" id="business" aria-labelledby="biz-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Business</span><h2 id="biz-h">事業紹介</h2>
      <p>保育・医療・介護。地域の暮らしにかかせないサービスを、ひとつのグループで。</p></div>
    <div class="bento" data-anim="deal" data-group="biz">{biz_cards}</div>
  </div>
</section>

<section class="band" aria-labelledby="global-h">
  {img("care-537", "グループホームで利用者さまと笑顔で過ごす外国人スタッフ", pos="60% 18%", sizes="100vw")}
  <div class="wrap">
    <div class="glass-title reveal">
      <span class="eyebrow">Diversity</span>
      <h2 id="global-h">様々な国籍の仲間が活躍しています。</h2>
      <p>外国人の方も多数活躍しています。特定技能をお持ちの外国人の方も募集しています。外国人の方の雇用を積極的に受け入れサポートしていますので、安心してお気軽にお問い合わせください。<br><small>※在籍者国籍（インドネシア、ネパール、ブータン、ベトナム、ミャンマー、中国等）</small></p>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="movie-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Movie</span><h2 id="movie-h">創業50周年記念ムービー</h2></div>
    <div class="grid c2 movies reveal-stagger">
      {yt("_exSJeUjiwo", "創業50周年記念ムービー")}
      {yt("bGWrQFTwi4c", "みとうメディカル 紹介ムービー")}
    </div>
  </div>
</section>

<section class="section tint" aria-labelledby="news-h">
  <div class="wrap">
    <div class="sec-head reveal" style="display:flex;justify-content:space-between;align-items:end;max-width:none;gap:16px;flex-wrap:wrap">
      <div><span class="eyebrow">News</span><h2 id="news-h">お知らせ</h2></div>
      <a class="btn btn-ghost" href="{BASE}/news/">{SVG['arrow']}一覧を見る</a>
    </div>
    <div class="grid c3 reveal-stagger" data-anim="float" data-group="news-home">{news_cards}</div>
  </div>
</section>

<section class="band" aria-labelledby="rec-h">
  {img("colleague-2", "屋外イベントで乾杯するスタッフ", pos="50% 40%", sizes="100vw")}
  <div class="wrap">
    <div class="glass-title reveal">
      <span class="eyebrow">Recruit</span>
      <h2 id="rec-h">健康で明るく、笑顔で楽しく働ける方を。</h2>
      <p>「安心して一つの街に暮らせる社会をつくる」ためのサービスの提供を使命とし、一緒に働いてくれる方を募集しています。</p>
      <div class="hero-actions"><a class="btn btn-ghost" href="{BASE}/recruit/">{SVG['arrow']}採用情報を見る</a></div>
    </div>
  </div>
</section>
</main>
""" + cta_block() + about_block() + footer()
    write("index.html", html)


def news_card(n, cls=""):
    detail = f'<span class="k">{n["date"]}</span><h2>{n["title"]}</h2>{n["body"]}'
    return card(n["title"], date=n["date"], image=n["img"], alt=n["alt"], contain=n.get("contain", False), cls=cls, detail=detail)


def store_detail(p):
    hours = "".join(f"<li>{d}　{h}</li>" for d, h in p["hours"])
    rows = [("住所", f'{p["zip"]} {p["addr"]}'), ("TEL", tel(p["tel"])), ("FAX", p["fax"]),
            ("アクセス", p["access"]), ("管理薬剤師", p["manager"])]
    if p.get("mail"):
        rows.insert(3, ("メール", f'<a href="mailto:{p["mail"]}">{p["mail"]}</a>'))
    return (f'<span class="k">Pharmacy</span><h2>{p["name"]}</h2>'
            + "".join(f"<p>{x}</p>" for x in p["msg"])
            + "<h4>営業時間</h4><ul>" + hours + "</ul><p class=\"note\">日曜・祝日の営業は店舗へお問い合わせください。</p>"
            + dl(rows)
            + "<p class=\"note\" style=\"margin-top:14px\">・オンライン資格確認を行う体制を有しております。<br>・来局した患者様に対し、薬剤情報、特定健診情報その他必要な情報を取得、活用し調剤等を行っております。</p>"
            + detail_actions(btn("tel:" + p["tel"].replace("-", ""), "電話する", "primary", "tel"),
                             btn(maps_link(p["zip"] + " " + p["addr"].split("（")[0]), "地図を開く", "ghost", "map", True),
                             btn(p["src"], "書面掲示事項（現サイト）", "ghost", "ext", True)))


def build_pharmacy():
    areas = {}
    for p in PHARMACIES:
        areas.setdefault(p["area"], []).append(p)
    blocks = ""
    for area, items in areas.items():
        cards_html = "".join(
            card(p["name"], k=p["area_short"], summary=p["access"], image=p["img"],
                 cls="feature" if (len(items) % 2 and i == 0) else "", detail=store_detail(p))
            for i, p in enumerate(items))
        blocks += (f'<div class="sub-head reveal"><h3>{area}の店舗</h3><span>{len(items)}店舗</span></div>'
                   f'<div class="grid c3 reveal-stagger">{cards_html}</div>')
    html = head("薬局事業", "大阪市住吉区・阿倍野区のみとう薬局。調剤から服薬指導、栄養指導、在宅のフォローまで、地域に根ざした薬局づくりをめざしています。店舗一覧・営業時間・アクセス。", "/pharmacy/") + header("pharmacy") + f"""<main id="main">
{page_hero("Pharmacy", "薬局事業", "大阪市住吉区・阿倍野区に10店舗", "ph-166", "みとう薬局 西田辺店の外観")}
{crumbs("薬局事業")}
<section class="section first glow" data-group="page">
  <div class="wrap">
    <div class="sec-head reveal"><h2>地域に根ざした、<br>「まちの相談所」として。</h2>
      <p>みとうメディカル株式会社薬局部門は、本店および各支店ともに地域に根ざした薬局づくりをめざし、単に薬の販売だけではなく、調剤から来院者の服薬指導、栄養指導、ヘルパー派遣と一環管理をすることで、ご家族全員が安心して暮らせるように、スタッフ一丸となって取り組んでおります。</p></div>
    {blocks}
  </div>
</section>
</main>
""" + cta_block() + footer()
    write("pharmacy/index.html", html)


def facility_detail(f, group_label):
    rows = [("住所", f["addr"]), ("TEL", tel(f["tel"]))]
    if f.get("fax"): rows.append(("FAX", f["fax"]))
    if f.get("manager"): rows.append(("管理者", f["manager"]))
    video = yt(f["video"], f["name"] + " 紹介動画") if f.get("video") else ""
    return (f'<span class="k">{group_label}</span><h2>{f["name"]}</h2>'
            + "".join(f"<p>{x}</p>" for x in f["about"]) + video + dl(rows)
            + detail_actions(btn("tel:" + f["tel"].replace("-", ""), "電話する", "primary", "tel"),
                             btn(maps_link(f["addr"]), "地図を開く", "ghost", "map", True)))


def build_care():
    blocks = ""
    for gi, g in enumerate(CARE_GROUPS):
        cards_html = "".join(
            card(f["name"], k=g["en"], summary=f["addr"].split("区")[0] + "区" if "区" in f["addr"] else f["addr"],
                 image=f["img"], cls="feature" if (len(g["items"]) % 2 and i == 0) else "",
                 detail=facility_detail(f, g["title"]))
            for i, f in enumerate(g["items"]))
        cols = "c3" if len(g["items"]) % 3 == 0 else "c4" if len(g["items"]) == 4 else "c3"
        blocks += (f'<div class="sub-head reveal"><h3>{g["title"]}</h3><span>{len(g["items"])}事業所</span></div>'
                   f'<p class="reveal" style="max-width:820px;color:var(--ink-2)">{g["lead"]}</p>'
                   f'<div class="grid {cols} reveal-stagger">{cards_html}</div>')
    homes = "".join(
        card(h["name"], k=h["dept"], summary=h["addr"], image=h["img"], alt="在宅部門の事業所の外観",
             detail=f'<span class="k">{h["dept"]}</span><h2>{h["name"]}</h2>'
                    + dl([("部門", h["dept"]), ("住所", h["addr"]), ("TEL", tel(h["tel"]))])
                    + detail_actions(btn("tel:" + h["tel"].replace("-", ""), "電話する", "primary", "tel"),
                                     btn(maps_link(h["addr"]), "地図を開く", "ghost", "map", True)))
        for h in HOMES)
    html = head("介護事業", "大阪市・堺市・八尾市でデイサービス、小規模多機能型居宅介護、グループホーム、特定施設、居宅介護支援・訪問介護を運営。施設紹介動画・アクセス。", "/care/") + header("care") + f"""<main id="main">
{page_hero("Care", "介護事業", "施設介護・在宅介護で、地域の暮らしを支えます", "care-707", "南花田みとうの里の外観")}
{crumbs("介護事業")}
<section class="section first glow" data-group="page">
  <div class="wrap">
    <div class="sec-head reveal"><h2>多様な仲間とともに、<br>質の高いケアを。</h2>
      <p>みとうメディカル株式会社の介護部門では、スタッフがしっかりと成長できるよう、初任者研修や実務者研修を通じてスキルアップをサポートしています。また、介護現場での人手不足を補うため、外国人留学生や特定技能の受け入れにも力を入れています。多様な背景を持つ仲間たちと一緒に、皆さまに質の高いサービスをお届けできるよう、日々取り組んでいます。</p></div>
    {blocks}
    <div class="sub-head reveal" id="homes"><h3>在宅部門</h3><span>居宅介護支援・訪問介護</span></div>
    <div class="grid c4 reveal-stagger">{homes}</div>
    <div class="panel reveal" id="disclosure" style="margin-top:clamp(40px,6vw,64px)">
      <span class="eyebrow">Document</span>
      <h3 style="font-size:20px">重要事項説明書・説明動画</h3>
      <p style="margin-top:10px">介護事業4種類の部門における重要事項説明書と、その説明動画をご用意しています。ご契約前にご確認いただくと、施設サービスについてより理解が深まります。ご契約時には施設担当者から直接ご説明いたします。</p>
      <a class="btn btn-ghost" href="https://www.mitouph.com/disclosure-statement/" target="_blank" rel="noopener">{SVG['ext']}重要事項説明書を見る（現サイト）</a>
    </div>
  </div>
</section>
</main>
""" + cta_block() + footer()
    write("care/index.html", html)


def build_school():
    cards_html = "".join(
        card(s["name"], k="School", summary=s["short"], image=s["img"], cls="",
             detail=f'<span class="k">School</span><h2>{s["name"]}</h2>' + s["body"]
                    + dl(s["rows"])
                    + detail_actions(btn("tel:066696" + "1111", "電話で問い合わせる", "primary", "tel"),
                                     btn(s["src"], "スケジュール・学則（現サイト）", "ghost", "ext", True)))
        for s in SCHOOLS)
    html = head("スクール事業", "みとう介護職員初任者研修・みとう介護福祉士実務者研修。未経験の方、介護福祉士の受験をお考えの方向けの研修スクールです（大阪市住吉区長居西）。", "/school/") + header("school") + f"""<main id="main">
{page_hero("School", "スクール事業", "未経験から介護福祉士受験まで", "school-class", "研修スクールの講義風景")}
{crumbs("スクール事業")}
<section class="section first glow" data-group="page">
  <div class="wrap">
    <div class="sec-head reveal"><h2>現場で通用する力を、<br>現場を知る講師から。</h2>
      <p>未経験者の方、介護福祉士の受験をお考えの方向けに研修スクールを行っています。会場は大阪市住吉区長居西2-11-14 みとう研修センター内です。</p></div>
    <div class="grid c2 reveal-stagger" data-group="school">{cards_html}</div>
    <div class="panel reveal" style="margin-top:var(--gap)">
      <h3 style="font-size:18px">お問い合わせ先</h3>
      <p style="margin:8px 0 0">TEL {tel("06-6696-1111")}　FAX 06-6696-1181</p>
    </div>
  </div>
</section>
</main>
""" + cta_block() + footer()
    write("school/index.html", html)


def build_childcare():
    cards_html = "".join(
        card(c["name"], k=c["kind"], summary=c["addr"], image=c["img"], pos=c.get("pos", ""),
             detail=f'<span class="k">{c["kind"]}</span><h2>{c["name"]}</h2>'
                    + "<h4>保育理念</h4><p>お子さま一人ひとりを大切にし、保護者からも信頼され、地域のみなさまにも愛される保育園をめざします。</p>"
                    + "<h4>保育方針</h4><ul><li>一人ひとりを大切にした保育と日課の充実を図る</li><li>個々の状態を把握し、健康で安全な生活に必要な生活習慣が身につくよう配慮する</li><li>豊かな人間性、感性をもった子どもを育成する</li></ul>"
                    + "<h4>保育目標</h4><ul><li>心もからだも健やかで元気な子</li><li>よく遊び、豊かな人間性・感性と創造力にあふれる子</li><li>明るく、思いやりのある子</li></ul>"
                    + "<h4>施設案内</h4>" + dl(c["rows"])
                    + "<h4>年間行事予定</h4>" + dl(CHILDCARE["events"])
                    + detail_actions(btn("tel:" + c["tel"].replace("-", ""), "電話する", "primary", "tel"),
                                     btn(maps_link(c["addr"]), "地図を開く", "ghost", "map", True)))
        for c in CHILDCARE["items"])
    html = head("保育事業", "大阪市認可小規模保育園 みとう保育ルーム、大阪市認可保育所 みとう保育園（大阪市住吉区長居西）。保育理念・保育時間・年間行事。", "/childcare/") + header("childcare") + f"""<main id="main">
{page_hero("Childcare", "保育事業", "大阪市認可の保育ルーム・保育園", "child-140", "みとう保育ルームで遊ぶ子どもたち", "50% 60%")}
{crumbs("保育事業")}
<section class="section first glow" data-group="page">
  <div class="wrap">
    <div class="sec-head reveal"><h2>地域のみなさまにも<br>愛される保育園を。</h2>
      <p>お子さま一人ひとりを大切にし、保護者からも信頼され、地域のみなさまにも愛される保育園をめざします。</p></div>
    <div class="grid c2 reveal-stagger" data-group="childcare">{cards_html}</div>
  </div>
</section>
</main>
""" + cta_block() + footer()
    write("childcare/index.html", html)


def build_company():
    rows = [(k, v) for k, v in COMPANY]
    tabs = ""
    panels = ""
    for i, (key, label, items) in enumerate(HISTORY):
        sel = "true" if i == 0 else "false"
        tabs += f'<button type="button" role="tab" id="tab-{key}" aria-controls="tl-{key}" aria-selected="{sel}" tabindex="{0 if i == 0 else -1}">{label}</button>'
        lis = "".join(f'<li><time>{d}</time><span>{t}</span></li>' for d, t in items)
        panels += f'<ol class="tl" role="tabpanel" id="tl-{key}" aria-labelledby="tab-{key}"{"" if i == 0 else " hidden"}>{lis}</ol>'
    precepts = "".join(f"<li>{p}</li>" for p in PRECEPTS)
    addr_q = SITE["zip"] + " " + SITE["address"]
    from urllib.parse import quote
    html = head("会社案内", "みとうメディカル株式会社の会社案内。創業者あいさつ、みとうメディカル20訓、会社概要、沿革、アクセスマップ。大阪府大阪市住吉区長居東4-6-8。", "/company/") + header("company") + f"""<main id="main">
{page_hero("Company", "会社案内", "町の小さな薬局から、地域の暮らしを支えるグループへ", "group", "みとうメディカルグループの集合写真", "50% 40%")}
{crumbs("会社案内")}
<section class="section first glow" id="message" aria-labelledby="msg-h">
  <div class="wrap">
    <div class="split rev">
      <div class="reveal" style="max-width:340px;justify-self:center;width:100%">
        <div class="split-media" style="aspect-ratio:262/336">{img("founder", "創業者の写真")}</div>
      </div>
      <div class="panel reveal">
        <span class="eyebrow">Message</span>
        <h2 id="msg-h" style="font-size:clamp(22px,3vw,32px)">創業者あいさつ</h2>
        <p style="margin-top:16px">昭和47（1972）年、みとうメディカルは町の小さな薬局からその歴史をスタートさせました。以来、大阪府大阪市住吉区・阿倍野区という地域に根ざす存在として調剤薬局を拡げてまいりました。</p>
        <p>約10年前からは介護事業にも参入し、同エリア内にてヘルパー派遣やケアプランの作成、デイサービスの提供、小規模多機能ホームの運営など、高齢者の暮らしをささえるさまざまなサービスを展開しています。</p>
        <p>私たちが介護分野に乗り出したのは、薬局を訪れる高齢者の方々から直接お聞きする日常生活への不安を少しでも解消したいと考えたからです。</p>
        <p style="font-size:1.12em;color:var(--brand-deep);font-weight:600">「軽医療と福祉の融合」という理念のもと、<br>薬の提供から看取りまでを担える存在として地域貢献したい。</p>
        <p style="margin-bottom:0">そんな思いが、薬局と介護という2つの事業を展開する私どもの原点となっています。</p>
      </div>
    </div>
  </div>
</section>

<section class="section tint" id="precepts" aria-labelledby="p-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">20 Precepts</span><h2 id="p-h">みとうメディカル20訓</h2></div>
    <div class="panel reveal"><ol class="precepts">{precepts}</ol></div>
  </div>
</section>

<section class="section" id="outline" aria-labelledby="o-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Outline</span><h2 id="o-h">会社概要</h2></div>
    <div class="reveal">{dl(rows)}</div>
  </div>
</section>

<section class="section tint glow" id="history" aria-labelledby="h-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">History</span><h2 id="h-h">沿革</h2></div>
    <div class="panel reveal">
      <div class="tl-tabs" role="tablist" aria-label="沿革の区分" data-tabs>{tabs}</div>
      {panels}
    </div>
  </div>
</section>

<section class="section" id="access" aria-labelledby="a-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Access</span><h2 id="a-h">アクセスマップ</h2>
      <p>{SITE['zip']} {SITE['address']}<br>地下鉄御堂筋線「長居」駅 5番出口すぐ（みとう薬局 本店と同所）</p></div>
    <div class="map reveal"><iframe title="みとうメディカル株式会社 地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={quote(addr_q)}&z=16&output=embed"></iframe></div>
    <div class="cta-actions reveal" style="justify-content:flex-start">
      <a class="btn btn-ghost" href="{maps_link(addr_q)}" target="_blank" rel="noopener">{SVG['map']}Googleマップで開く</a>
    </div>
  </div>
</section>
</main>
""" + cta_block() + footer()
    write("company/index.html", html)


def build_recruit():
    staff_cards = "".join(
        card(s["role"], k=s["kind"], image=s["img"], portrait=True, alt=f'{s["role"]}の写真', pos="50% 25%",
             detail=f'<span class="k">{s["kind"]}</span><h2>{s["role"]}</h2>'
                    + "".join(f"<h4>{q}</h4><p>{a}</p>" for q, a in s["qa"]))
        for s in STAFF)
    html = head("採用情報", "みとうメディカル株式会社の採用情報。求める人物像、先輩スタッフの声、働く仲間。薬剤師・受付事務・介護スタッフなど。", "/recruit/") + header("recruit") + f"""<main id="main">
{page_hero("Recruit", "採用情報", "健康で明るく、笑顔で楽しく働ける方を募集しています", "colleague-2", "屋外イベントで乾杯するスタッフ", "50% 40%")}
{crumbs("採用情報")}
<section class="section first glow" data-group="page">
  <div class="wrap">
    <div class="split">
      <div class="panel reveal">
        <span class="eyebrow">Our Vision</span>
        <h2 style="font-size:clamp(22px,3vw,32px)">求める人物像</h2>
        <p style="margin-top:14px">「安心して一つの街に暮らせる社会をつくる」ためのサービスの提供を使命とし、一緒に働いてくれる方を募集しています。</p>
        {dl([("当社の特長", "地域に根差した保育・医療・介護と、暮らしにかかせないサービスを展開し、利用者のさまざまなニーズに対応することで「町の相談所」として機能しています。"),
             ("求める人物像", "健康で明るく、笑顔で楽しく働ける人"),
             ("社風", "走りながら考える。即行動。")])}
        <div class="sheet-actions"><a class="btn btn-primary" href="{SITE['line']}" target="_blank" rel="noopener">{SVG['line']}LINEで問い合わせる</a></div>
        <p class="note" style="margin-top:10px">募集要項は現在掲載準備中です。詳しくはお問い合わせください。</p>
      </div>
      <div class="split-media reveal">{img("colleague-4", "スタッフの食事会の様子")}</div>
    </div>
  </div>
</section>

<section class="section tint" id="voice" aria-labelledby="v-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Voice</span><h2 id="v-h">先輩スタッフの声</h2>
      <p>どの職場も共通してアットホームな雰囲気で、スタッフ同士も仲が良く、どんなことでも相談しあえる環境です。</p></div>
    <div class="grid c5 sm reveal-stagger" data-group="staff">{staff_cards}</div>
  </div>
</section>

<section class="section" id="colleague" aria-labelledby="c-h">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Colleague</span><h2 id="c-h">働く仲間</h2>
      <p>みとうメディカルは、社内イベントや勉強会、研修会が非常に多い会社です。BBQを企画したり、フットサルチームがあったり、釣りクラブがあったり、スキー旅行があったり、ネスタリゾートへの研修旅行があったり。外部の研修を含めて、様々な機会を会社で企画し、外国人にも経験させてあげたいという、社長の思い、考えが社内に浸透しています。</p></div>
    <div class="bento reveal-stagger">
      <figure class="split-media s8" style="margin:0;aspect-ratio:auto">{img("group", "新年総会での集合写真")}</figure>
      <figure class="split-media s4" style="margin:0;aspect-ratio:auto">{img("colleague-2", "屋外イベントで乾杯するスタッフ")}</figure>
      <figure class="split-media s6" style="margin:0;aspect-ratio:auto">{img("colleague-3", "スキー旅行のスタッフ")}</figure>
      <figure class="split-media s6" style="margin:0;aspect-ratio:auto">{img("colleague-4", "食事会のスタッフ")}</figure>
    </div>
  </div>
</section>
</main>
""" + cta_block() + footer()
    write("recruit/index.html", html)


def build_news():
    cards_html = "".join(news_card(n) for n in NEWS)
    html = head("お知らせ", "みとうメディカル株式会社からのお知らせ。", "/news/") + header("news") + f"""<main id="main">
{page_hero("News", "お知らせ", "", "hero-staff", "みとうメディカルのスタッフ", "50% 30%")}
{crumbs("お知らせ")}
<section class="section first glow" data-group="page">
  <div class="wrap">
    <div class="grid c3 reveal-stagger" data-group="news">{cards_html}</div>
    <p class="note reveal" style="margin-top:24px">それ以前のお知らせは<a href="https://www.mitouph.com/category/news/page/2/" target="_blank" rel="noopener">現サイトのお知らせ一覧</a>をご覧ください（移行時に統合予定）。</p>
  </div>
</section>
</main>
""" + cta_block() + footer()
    write("news/index.html", html)


def build_misc():
    write("robots.txt", "User-agent: *\nDisallow: /\n")
    write(".nojekyll", "")
    urls = ["", "pharmacy/", "care/", "school/", "childcare/", "company/", "recruit/", "news/"]
    sm = "".join(f"<url><loc>{SITE['url']}/{u}</loc></url>" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    write("404.html", head("ページが見つかりません", "", "/404") + header("") + f"""<main id="main"><section class="section glow"><div class="wrap cta"><div class="panel">
<h1 style="font-size:28px">ページが見つかりません</h1><p style="margin-top:12px">お探しのページは移動または削除された可能性があります。</p>
<div class="cta-actions"><a class="btn btn-primary" href="{BASE}/">{SVG['arrow']}トップページへ</a></div></div></div></section></main>""" + footer())


if __name__ == "__main__":
    build_home(); build_pharmacy(); build_care(); build_school(); build_childcare()
    build_company(); build_recruit(); build_news(); build_misc()
