# みとうメディカル株式会社 Webサイト リニューアル提案

大阪市住吉区のみとうメディカル株式会社（現サイト: https://www.mitouph.com/ ）の
リニューアル提案用プレビューサイトです。制作: Silver Fox Production ATL, Inc.

- 公開URL（プレビュー）: https://silverfoxproductionatl-rgb.github.io/mitou/
- 検索エンジン非公開（全ページ `noindex` ＋ `robots.txt` で Disallow）

## デザイン設定

| 項目 | 設定 |
|---|---|
| 方向性 / 印象 | D05 Corporate / B01 Trustworthy |
| カード | S04 Heavily Rounded・C06 Frosted Glass・K03 Soft Shadow |
| トップ / レイアウト / 写真 | H01 Full-Screen Photo・L04 Bento Grid・P01 Full Bleed |
| メニュー / 背景 / 配色 | M04 Brand Color・BG1 White・CP5 Muted |
| 書体 / 動き | T02 Mincho（Noto Serif JP）・A02 Elegant |

## 構成

```
index.html            トップ
pharmacy/ care/ school/ childcare/ company/ recruit/ news/   各ページ
assets/css/style.css  スタイル
assets/js/main.js     カードの拡大・スワイプ・メニュー等（ライブラリ不使用）
assets/img/           画像（既存サイトから取得・WebP最適化）
tools/content.py      文章・店舗・施設データ
tools/build.py        HTML生成スクリプト
tools/images.json     画像の取得元一覧
tools/fetch_images.py 画像取得・最適化スクリプト
```

## 更新方法

1. 文章や店舗情報は `tools/content.py` を編集
2. `python tools/build.py` で各ページの HTML を再生成
3. コミットして `main` にプッシュすると GitHub Pages に自動反映

画像を追加・差し替える場合は `tools/images.json` を編集してプッシュすると、
GitHub Actions（`fetch-images.yml`）が自動で取得・WebP変換してコミットします。

## 公開方法

GitHub Pages（Settings → Pages → Deploy from a branch: `main` / root）。
`main` へのプッシュごとに自動で再公開されます。

## 未接続・別途設定が必要な項目

- お問い合わせは既存の公式LINE（lin.ee/KMX5d71）と電話へのリンク。フォームは未設置
- 書面掲示事項PDF・重要事項説明書・研修スケジュールは現サイトへのリンク
- 正式公開時は `noindex` と `robots.txt` を外し、独自ドメインと旧URLからのリダイレクトを設定
