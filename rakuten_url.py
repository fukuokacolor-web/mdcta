"""
楽天検索URLをもしもアフィリエイト経由でアフィリエイトリンク化するモジュール。

書名(または検索キーワード)を渡すと、もしもアフィリ どこでもリンク経由の
楽天市場検索結果ページへのリンクを返す。

【二重エンコードの仕様】
もしもの url= パラメータは「URLそのもの」として扱われ、リダイレクト時に1段デコードされる。
そのため、楽天検索URL(漢字を含む)は二重エンコードして渡す必要がある。
- ASCII記号(/, :, +): 1段エンコード(%2F, %3A, %2B)
- 漢字部分: UTF-8で1段エンコード後、% を %25 に置換(=2段)

【参考】過去メモ feedback_book_link_cta.md の楽天URL組み立てロジックを移植。
"""
from urllib.parse import quote


MOSHIMO_BASE = "https://af.moshimo.com/af/c/click"
RAKUTEN_SEARCH_BASE = "https://search.rakuten.co.jp/search/mall"


def _double_encode_keyword_parts(parts: list[str]) -> str:
    """検索キーワードのパーツ配列を + で繋ぎ、二重エンコード形式の文字列を返す。

    例: ['AI', '思考', '技法'] → 'AI%2B%25E6%2580%259D%25E8%2580%2583%2B%25E6%258A%2580%25E6%25B3%2595'
    """
    encoded_parts = []
    for p in parts:
        if all(ord(c) < 128 for c in p):
            # ASCII(英数字)はそのまま
            encoded_parts.append(p)
        else:
            # 漢字は1段エンコード → % を %25 に置換(2段)
            single = quote(p, safe="")
            double = single.replace("%", "%25")
            encoded_parts.append(double)
    return "%2B".join(encoded_parts)


def build_rakuten_search_url(
    keyword_parts: list[str],
    *,
    a_id: str,
    p_id: str = "54",
    pc_id: str = "54",
    pl_id: str = "616",
) -> str:
    """書名(分かち書きで複数パーツ)から、もしも経由楽天検索URLを返す。

    Args:
        keyword_parts: 検索キーワードのパーツ配列。例: ['AI', '思考', '技法']
        a_id: もしもの a_id(各ブロガー固有、もしも管理画面で確認)
        p_id, pc_id, pl_id: もしもの楽天市場プロモーション固定ID(通常は変更不要)

    Returns:
        もしもアフィリ どこでもリンク経由の楽天市場検索URL(完全形)
    """
    keyword_encoded = _double_encode_keyword_parts(keyword_parts)
    search_url_encoded = (
        f"https%3A%2F%2Fsearch.rakuten.co.jp%2Fsearch%2Fmall%2F"
        f"{keyword_encoded}%2F"
    )
    return (
        f"{MOSHIMO_BASE}"
        f"?a_id={a_id}&p_id={p_id}&pc_id={pc_id}&pl_id={pl_id}"
        f"&url={search_url_encoded}"
    )


def split_keyword(title: str, sep: str = "+") -> list[str]:
    """書名文字列を検索パーツ配列に分割する。

    デフォルトは + 区切り。例: 'AI+思考+技法' → ['AI', '思考', '技法']
    + が含まれていない場合は単一パーツのリストを返す。
    """
    return title.split(sep) if sep in title else [title]


if __name__ == "__main__":
    # 動作確認
    parts = split_keyword("AI+思考+技法")
    url = build_rakuten_search_url(
        parts,
        a_id="5511643",  # サンプル(過去メモから)
    )
    print(f"keyword parts: {parts}")
    print(f"楽天URL: {url}")
