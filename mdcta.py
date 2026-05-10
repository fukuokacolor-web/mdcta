"""
mdcta — Markdown のマーカー1個で Amazon+楽天 CTA を自動展開するツール。

【マーカー記法】
{{cta:書名|amzn.to/xxx}}

例(原稿):
    本文の最後に、関連書籍を1つ。
    {{cta:AI+思考+技法|amzn.to/3OPJMMA}}

【動作】
- 書名(=楽天検索キーワード)とAmazon短縮URLを抽出
- 楽天URLは書名から自動生成(もしも経由二重エンコード方式)
- 書籍CTA v2 HTMLブロック(Amazon オレンジ+楽天 深緑 並列)に置換

【設定】
.env ファイルに以下を記述(.env.example をコピーして使用):
    MOSHIMO_A_ID=あなたのもしも a_id
    MOSHIMO_P_ID=54
    MOSHIMO_PC_ID=54
    MOSHIMO_PL_ID=616

【使い方】
    python mdcta.py input.md output.md

    または、stdin/stdout で:
    python mdcta.py < input.md > output.md
"""
import os
import re
import sys
from pathlib import Path

from rakuten_url import build_rakuten_search_url, split_keyword
from cta_template import build_cta_block


# マーカー記法: {{cta:書名|amzn.to/xxx}} または {{cta:書名|amzn.to/xxx|導入文}}
# 書名: + で区切ったキーワードもOK(楽天検索URLに使う)
# Amazon URL: amzn.to/xxx 形式(プロトコルは省略可)
# 導入文(オプション): 書籍紹介の1〜2文
MARKER_RE = re.compile(
    r"\{\{cta:"
    r"([^|}]+)"          # group 1: 書名(=楽天検索キーワード)
    r"\|"
    r"([^|}]+)"          # group 2: Amazon短縮URL(amzn.to/xxx)
    r"(?:\|([^}]+))?"    # group 3: 導入文(オプション)
    r"\}\}"
)


def load_env(env_path: Path | None = None) -> dict[str, str]:
    """.env ファイルを読み込み、環境変数として使える辞書を返す。

    .env が存在しない場合は os.environ から取得。
    """
    env: dict[str, str] = {}

    # .env を優先で読み込み
    if env_path and env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, _, value = line.partition("=")
                    env[key.strip()] = value.strip().strip('"').strip("'")

    # os.environ で上書き(=明示的に環境変数で渡された値を優先)
    for key in ("MOSHIMO_A_ID", "MOSHIMO_P_ID", "MOSHIMO_PC_ID", "MOSHIMO_PL_ID"):
        if key in os.environ:
            env[key] = os.environ[key]

    return env


# Markdownのコードブロック(```...```)とインラインコード(`...`)を保護する。
# このパターン内の `{{cta:...}}` はマーカーとして展開せず、表示テキストとして残す。
CODE_BLOCK_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")


def transform_markdown(md_text: str, env: dict[str, str]) -> tuple[str, int]:
    """Markdown 内のマーカーを書籍CTA HTMLブロックに置換する。

    コードブロック(```...```)とインラインコード(`...`)の中にあるマーカーは
    展開対象外(=表示テキストとして残す)。
    マーカー誤記時は ValueError を投げる(=ビルド停止+警告、5視点会議の決定事項)。
    """
    a_id = env.get("MOSHIMO_A_ID", "")
    if not a_id:
        raise ValueError(
            "MOSHIMO_A_ID が設定されていません。.env ファイルか環境変数で指定してください。\n"
            "テンプレートは .env.example にあります。"
        )

    p_id = env.get("MOSHIMO_P_ID", "54")
    pc_id = env.get("MOSHIMO_PC_ID", "54")
    pl_id = env.get("MOSHIMO_PL_ID", "616")

    # コードブロック・インラインコードを一時的にプレースホルダに退避
    stashed: list[str] = []

    def stash(m: re.Match) -> str:
        stashed.append(m.group(0))
        return f"\x00MDCTA_STASH_{len(stashed) - 1}\x00"

    md_text_protected = CODE_BLOCK_RE.sub(stash, md_text)
    md_text_protected = INLINE_CODE_RE.sub(stash, md_text_protected)

    found_count = 0
    errors: list[str] = []

    def replace_one(m: re.Match) -> str:
        nonlocal found_count
        found_count += 1

        title_raw = m.group(1).strip()
        amzn = m.group(2).strip()
        intro = m.group(3).strip() if m.group(3) else ""

        if not title_raw:
            errors.append(f"マーカー #{found_count}: 書名が空です ({m.group(0)!r})")
            return m.group(0)
        if not amzn or "amzn." not in amzn:
            errors.append(
                f"マーカー #{found_count}: Amazon短縮URLが不正です ({amzn!r})。"
                f"amzn.to/xxx または amzn.asia/xxx の形式で指定してください。"
            )
            return m.group(0)

        # 楽天URLを書名から自動生成
        keyword_parts = split_keyword(title_raw)
        rakuten_url = build_rakuten_search_url(
            keyword_parts,
            a_id=a_id,
            p_id=p_id,
            pc_id=pc_id,
            pl_id=pl_id,
        )

        # 書名表示用(+ をスペースに戻す、もしくはそのまま漢字+漢字なら+残す)
        # 表示は + を空白に置換した方が読みやすい
        title_display = title_raw.replace("+", " ")

        return build_cta_block(
            title=title_display,
            amzn_url=amzn,
            rakuten_url=rakuten_url,
            intro=intro,
        )

    output = MARKER_RE.sub(replace_one, md_text_protected)

    # 保護したコードブロック・インラインコードを戻す
    def unstash(m: re.Match) -> str:
        idx = int(m.group(1))
        return stashed[idx]

    output = re.sub(r"\x00MDCTA_STASH_(\d+)\x00", unstash, output)

    if errors:
        raise ValueError(
            f"マーカーの解析に失敗しました({len(errors)}件):\n"
            + "\n".join(f"  - {e}" for e in errors)
        )

    return output, found_count


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)

    # .env はスクリプトと同じディレクトリ、または現在の作業ディレクトリにあるものを読む
    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        env_path = Path.cwd() / ".env"
    env = load_env(env_path)

    # 入力: 引数があればファイル、なければ stdin
    if len(sys.argv) >= 2:
        input_path = Path(sys.argv[1])
        md_text = input_path.read_text(encoding="utf-8")
    else:
        md_text = sys.stdin.read()

    try:
        output, found_count = transform_markdown(md_text, env)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    # 出力: 引数2つ目があればファイル、なければ stdout
    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
        output_path.write_text(output, encoding="utf-8")
        print(
            f"OK: {found_count} 件のマーカーを変換し、{output_path} に保存しました。",
            file=sys.stderr,
        )
    else:
        sys.stdout.write(output)
        print(
            f"OK: {found_count} 件のマーカーを変換しました。",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
