# 世界クリーチャー図鑑 公式サイト

YouTubeチャンネル「世界クリーチャー図鑑」（https://www.youtube.com/@world_creature_zukan ）の公式サイト。静的サイト一式（ビルド不要・単一HTML＋プライバシーポリシー）。

## ファイル構成

| ファイル | 役割 |
|---|---|
| `episodes.json` | 全300話のデータ（番号・名前・分類・フック・ステータス・公開日・YouTube URL）。**更新はこのファイルだけを編集する** |
| `build_site.py` | `episodes.json` から `index.html` を生成するスクリプト |
| `index.html` | 生成済みの完成品（単一ファイル完結。CSS/JSインライン、データ埋め込み） |
| `privacy.html` | プライバシーポリシー（AdSense審査用に必須） |

## 更新手順

1. `episodes.json` を編集する
   - 新しい動画を公開したら、該当話の `status` と `youtube_url` を更新する
   - フィールドの意味：
     - `no`: 通し番号（1〜300）
     - `name`: 題材名
     - `category`: 分類（例：`実在・海`、`古代`、`伝説`、`オリジナル`、`偉人`）
     - `hook`: フック1行（空文字でも可。その場合はカードに表示されない）
     - `status`: `published`（公開中）／`scheduled`（公開予約）／`in_production`（制作中）／`planned`（制作予定）
     - `date`: 公開日 `YYYY-MM-DD`（未定なら `null`）。公開は18:00固定で表示される
     - `youtube_url`: `https://youtu.be/<動画ID>`（未公開なら `null`）
2. 生成スクリプトを実行する
   ```bash
   cd ~/workspace/kieta_mono_zukan/website
   python3 build_site.py
   ```
3. リポジトリへ push する（GitHub Pages 等のホスティング側で自動公開される）

## 表示仕様メモ

- **予約分の自動切り替え**：`scheduled` の話は、閲覧者のブラウザが公開日を過ぎたと判定した時点で、自動的に「公開中」としてYouTubeへのリンク＋サムネイル表示に切り替わる。公開日まではURLを表示せず「◯月◯日 18:00公開予定」バッジのみ表示する。サイト側の再生成は不要。
- **統計**（公開中◯体／公開予定◯体／全300体）も同じ判定で自動計算される。
- **分類フィルターチップ**は `episodes.json` に現れる分類キーワード（実在／古代／深海／危険／UMA／伝説／オリジナル／偉人／絶滅／身近な危険 等）から自動生成される。
- No.298（ウサイン・ボルト）は番号順の位置に「先行公開」バッジ付きで表示される。

## 公開時のチェック

- [ ] `index.html` と `privacy.html` が同じ階層に置かれていること（フッターからリンク）
- [ ] AdSense審査に出す場合は `privacy.html` が公開URLで開けること
- [ ] 本編プレイリスト：https://www.youtube.com/playlist?list=PLOZLUPs_fgis

## 多言語対応（2026-12-01追加）

- `build_site.py` は4言語ページを生成する：`index.html`（日本語）／`en.html`（英語）／`ko.html`（韓国語）／`zh.html`（中国語・簡体字）。あわせて `sitemap.xml` と `robots.txt` も生成する。
- 各ページ右上に言語スイッチャー（JA/EN/KO/ZH）があり、canonical・hreflang（ja/en/ko/zh＋x-default）・OGP・JSON-LDも言語ごとに設定される。
- `episodes.json` の追加フィールド：
  - `name_en` / `name_ko` / `name_zh`：各言語のクリーチャー名（全300件整備済み）
  - `hook_en` / `hook_ko` / `hook_zh`：フックの翻訳（公開済み・予約済み・制作中分のみ。制作予定分は常時マスク表示のため不要）
- ネタバレ防止マスク（公開中のみ本名表示、それ以外は「？？？」）は全言語で適用される。検索も各言語の公開中タイトルだけが対象。
