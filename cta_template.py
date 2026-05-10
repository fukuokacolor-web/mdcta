"""
書籍CTA v2(Amazon オレンジ + 楽天 深緑 縦並列)の HTML ブロックテンプレート。

【デザイン仕様】
- Amazon ボタン: オレンジ #ff8c42 塗り、白文字、上段
- 楽天 ボタン: 深緑 #1f6e5b 塗り、白文字、下段(margin-top:10px)
- 共通: padding:14px 32px / border-radius:6px / box-shadow / min-width:280px
- ボタン文言:「Amazonで中身とレビューを見る ▶」「楽天市場でポイント還元を見る ▶」
- PR表記: 両ボタン下に1行統合「※Amazonアソシエイト・楽天アフィリエイト・PR」
- 属性: rel="sponsored nofollow noopener" target="_blank"

【出力フォーマット】
WordPress Gutenberg の <!-- wp:html --> ブロックに包んだ HTML 文字列を返す。
Markdown 原稿に直接埋め込めば、publish_article_NN.py 系列のスクリプトが
そのままパススルーで WordPress に送る。
"""

CTA_BLOCK_TEMPLATE = """<!-- wp:html -->
<div class="information-box bb-blue">
<strong>📚 関連書籍で深掘りしたい方へ</strong><br>
<strong>『{title}』</strong><br>
{intro}
</div>

<div style="text-align:center; margin:1.5em 0;">
<a href="{amzn_url}" rel="sponsored nofollow noopener" target="_blank" style="display:inline-block; background:#ff8c42; color:#fff; padding:14px 32px; border-radius:6px; font-weight:bold; text-decoration:none; box-shadow:0 2px 4px rgba(0,0,0,0.15); min-width:280px;">Amazonで中身とレビューを見る ▶</a><br>
<a href="{rakuten_url}" rel="sponsored nofollow noopener" target="_blank" style="display:inline-block; background:#1f6e5b; color:#fff; padding:14px 32px; border-radius:6px; font-weight:bold; text-decoration:none; box-shadow:0 2px 4px rgba(0,0,0,0.15); min-width:280px; margin-top:10px;">楽天市場でポイント還元を見る ▶</a><br>
<small style="color:#888;">※Amazonアソシエイト・楽天アフィリエイト・PR</small>
</div>
<!-- /wp:html -->"""


def build_cta_block(
    *,
    title: str,
    amzn_url: str,
    rakuten_url: str,
    intro: str = "",
) -> str:
    """書籍CTA v2 の HTML ブロックを返す。

    Args:
        title: 書籍タイトル(=ボックス内に太字で表示)
        amzn_url: Amazon の amzn.to 短縮URL(完全URL、https:// 付き)
        rakuten_url: もしも経由楽天検索URL(完全URL、build_rakuten_search_url の戻り値)
        intro: 書籍紹介の導入文(=ボックス内、書名の下に1〜2文)

    Returns:
        Gutenberg <!-- wp:html --> ブロックでラップされた HTML 文字列
    """
    # amzn.to にプロトコルが付いていなければ補完
    if amzn_url.startswith("amzn.to/"):
        amzn_url = "https://" + amzn_url

    return CTA_BLOCK_TEMPLATE.format(
        title=title,
        intro=intro if intro else "気になった方は、こちらから手に取れます。",
        amzn_url=amzn_url,
        rakuten_url=rakuten_url,
    )


if __name__ == "__main__":
    # 動作確認
    sample = build_cta_block(
        title="AIを使って考えるための全技術 ── 「最高の発想」を一瞬で生み出す56の技法",
        amzn_url="https://amzn.to/3OPJMMA",
        rakuten_url="https://af.moshimo.com/af/c/click?a_id=5511643&p_id=54&pc_id=54&pl_id=616&url=https%3A%2F%2Fsearch.rakuten.co.jp%2Fsearch%2Fmall%2FAI%2B%25E6%2580%259D%25E8%2580%2583%2B%25E6%258A%2580%25E6%25B3%2595%2F",
        intro="今回の発想は、この本に背中を押された。AIを「相棒」として使うための56の技法。",
    )
    print(sample)
