# mdcta

Markdown のマーカー1個で、Amazon + 楽天 の並列CTAを自動展開するツール。

「同じ作業を100回繰り返す前に、自動化する側に回る」── 書籍リンクの貼り替え地獄から解放されたい人のための、最小限のスクリプトです。

---

## ✨ できること

Markdown 原稿に1行マーカーを書くと:

```markdown
{{cta:AI+思考+技法|amzn.to/3OPJMMA}}
```

WordPress Gutenberg にそのまま貼れる、Amazon オレンジ + 楽天 深緑 の縦並列CTAブロックに展開されます:

- **Amazon ボタン**:`amzn.to` 短縮URLにそのまま遷移
- **楽天 ボタン**:書名検索URL(もしもアフィリ経由)を **自動生成**
- PR表記、`rel="sponsored nofollow noopener"`、`target="_blank"` 込み

---

## 🚀 Quick Start

### 1. リポジトリをクローン

```bash
git clone https://github.com/USERNAME/mdcta.git
cd mdcta
```

### 2. 設定ファイルを作る

`.env.example` をコピーして `.env` を作り、もしもアフィリの `a_id` を記入します。

```bash
cp .env.example .env
# .env をエディタで開いて MOSHIMO_A_ID=XXXXXXX を記入
```

`a_id` の取り方は `.env.example` 内のコメントを参照してください。

### 3. 原稿を変換

```bash
python mdcta.py input.md output.md
```

`input.md` 内のマーカーがすべて HTML ブロックに置換された `output.md` が生成されます。

---

## 📝 マーカー記法

```
{{cta:書名|amzn.to/xxx}}
{{cta:書名|amzn.to/xxx|導入文}}
```

### 引数

| 位置 | 内容 | 必須 | 例 |
|---|---|---|---|
| 1 | 書名(=楽天検索キーワード) | ✅ | `AI+思考+技法` |
| 2 | Amazon短縮URL(`amzn.to/xxx`) | ✅ | `amzn.to/3OPJMMA` |
| 3 | 導入文(=書籍紹介の1〜2文) | ⏸ オプション | `今回の発想はこの本に背中を押された。` |

### 書名のフォーマット

複数キーワードは `+` で区切ります(=楽天検索URLでスペースを表す記号):

| マーカー | 楽天検索結果 |
|---|---|
| `{{cta:GA4\|amzn.to/xxx}}` | 「GA4」で検索 |
| `{{cta:WordPress+入門\|amzn.to/xxx}}` | 「WordPress 入門」で検索 |
| `{{cta:AI+思考+技法\|amzn.to/xxx}}` | 「AI 思考 技法」で検索 |

---

## 🔧 動作の詳細

### 楽天URL組み立て(二重エンコード方式)

もしもの `url=` パラメータは「URLそのもの」として扱われ、リダイレクト時に1段デコードされます。そのため、楽天検索URL(漢字を含む)は **二重エンコード** が必要です:

- ASCII記号(`/`, `:`, `+`):1段エンコード(`%2F`, `%3A`, `%2B`)
- 漢字部分:UTF-8で1段エンコード後、`%` を `%25` に置換(=2段)

詳細は `rakuten_url.py` の `_double_encode_keyword_parts()` を参照してください。

### CTAテンプレート

`cta_template.py` の `CTA_BLOCK_TEMPLATE` を編集すると、ボタンの色、文言、レイアウトを変更できます。

- Amazon ボタン:オレンジ `#ff8c42` 塗り
- 楽天 ボタン:深緑 `#1f6e5b` 塗り(=Amazonオレンジとの色衝突を避けて選定)
- 共通:`min-width:280px`、`border-radius:6px`、`box-shadow`、PR表記統合

### マーカー誤記時の挙動

- 書名が空 → エラー停止+メッセージ
- Amazon短縮URLが不正(`amzn.` を含まない)→ エラー停止+メッセージ
- マーカーが見つからない → 何もせず原稿をそのまま出力(=部分的にマーカーがある場合のため)

---

## 📁 ディレクトリ構成

```
mdcta/
├── README.md           ← このファイル
├── LICENSE             ← MIT
├── .gitignore          ← .env を除外
├── .env.example        ← 設定テンプレート
├── requirements.txt    ← 依存ライブラリ(=空、標準ライブラリのみ)
├── mdcta.py            ← エントリポイント
├── rakuten_url.py      ← 楽天検索URL二重エンコード
├── cta_template.py     ← CTA HTMLテンプレ
└── examples/
    ├── input.md        ← サンプル原稿
    └── output.md       ← 変換後の出力(.gitignore で除外)
```

---

## 🧪 使い方の例

### コマンドライン

```bash
# ファイル → ファイル
python mdcta.py input.md output.md

# stdin → stdout
cat input.md | python mdcta.py > output.md

# stdin → ファイル
python mdcta.py < input.md > output.md
```

### Python から呼ぶ

```python
from mdcta import transform_markdown, load_env
from pathlib import Path

env = load_env(Path(".env"))
md_text = Path("input.md").read_text(encoding="utf-8")
output, count = transform_markdown(md_text, env)
print(f"{count} 件のマーカーを変換しました")
Path("output.md").write_text(output, encoding="utf-8")
```

---

## ⚠️ アフィリエイト規約に関する注意

- **Amazon Associates**:`amzn.to` 短縮URLは Amazon管理画面で生成したものをそのまま使ってください。第三者のタグを含むURLを流用すると規約違反になります。
- **楽天アフィリエイト(もしも経由)**:`MOSHIMO_A_ID` はあなた自身のもしもアカウントのIDを使ってください。
- **自己クリック**:作成したリンクを自分でクリックすると、ASPによっては成果無効化や垢BANのリスクがあります。`.env` のIDは自己クリック判定対象です。
- **PR表記**:本ツールは「※Amazonアソシエイト・楽天アフィリエイト・PR」を CTAブロック末尾に自動付加します。ステマ規制対応として、この表記を消さずに使ってください。

---

## 📄 ライセンス

MIT License。詳細は `LICENSE` を参照してください。

---

## 🙋 作者・由来

このツールは、ブログ「[非エンジニアAIラボ](https://nonengineer-lab.com/)」の運営の中で、自分の手作業を自動化するために作りました。AI 5視点会議で設計を詰めた経緯と実装記録は、第17記事に書いています:

[【実録】同じ作業を100回繰り返す前に、自動化する側に回った日 ── Markdown のマーカー1個で Amazon+楽天 CTA が完成する仕組み](https://nonengineer-lab.com/)

X: [@mona_ai256](https://twitter.com/mona_ai256)
