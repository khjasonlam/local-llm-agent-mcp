"""第3回で Agent につなぐ「外部のツール」：架空の本の発注サーバー（MCP サーバー）。

本の発注サービスが、AI 向けに用意している入口（MCP サーバー）、という想定で作った架空のものです。
同じ発注サービスが、プログラム向けの入口（API、_supplier_api.py）も用意しています。
実際にはどこにも通信せず、どこにも発注しません。

このファイルは Agent とは別のプログラムとして起動され、MCP の決まりで「何ができますか？」「これを実行して」に答えます。
MCP の決まりどおりに受け答えする部分は、公式のライブラリ（mcp）に任せています。
ここに書いてあるのは、ツールの説明と中身だけです。中身は、発注サービスの API（_supplier_api.py）を呼んで、
返ってきたデータを AI が読みやすい日本語の文に包み直しているだけです。MCP は API の代わりではなく、API を包むものです。

自分で直接実行するものではありません（教材のスクリプト 0・3.1〜3.3・4.1・4.2 が起動します）。
"""
import json
import sys
from typing import Annotated

from mcp.server.mcpserver import MCPServer
from pydantic import Field

import _supplier_api

server = MCPServer("本の発注サーバー")

SHOW = 100   # 画面に出す API の返事の長さ（本1冊ぶんの返事は収まる。2冊以上の検索結果は「…」で省く）


def call_api(method: str, path: str, body: dict | None = None) -> dict:
    """発注サービスの API を呼び出し、頼んだものと返事を画面に1行ずつ出す。

    行の [API] は、ここが MCP ではなく、ふつうの API のやりとりだという印（3.2 で見比べる）。
    標準出力は MCP のやりとりに使っているので、標準エラー出力に出す。
    """
    sent = f"{method} {path}" + (f" {json.dumps(body, ensure_ascii=False)}" if body else "")
    print(f"  発注サーバー → 発注サービス  [API] {sent}", file=sys.stderr, flush=True)
    reply = _supplier_api.request(method, path, body)
    shown = json.dumps(reply, ensure_ascii=False)
    if len(shown) > SHOW:
        shown = shown[:SHOW] + "…"
    print(f"  発注サーバー ← 発注サービス  [API] {shown}", file=sys.stderr, flush=True)
    return reply


def text(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False)


def not_found(item_id: str) -> str:
    return text({"エラー": f"商品番号 {item_id} の本はありません。商品番号は C101 のような形です"})


# ── ツール（関数の上の @server.tool(...) で、MCP のツールとして登録される） ─────────
# 関数の説明（""" """ の中）と引数の説明が、そのまま「何ができますか？」の返事になる。
@server.tool(structured_output=False)
def search_catalog(
    keyword: Annotated[str, Field(description="探したい言葉（例：Rust）")],
) -> str:
    """発注サービスで取り扱っている本を、書名のキーワードで探す。商品番号と価格がわかる"""
    items = call_api("GET", f"/catalog?q={keyword}")["items"]
    if not items:
        return text({"結果": f"「{keyword}」を含む本は取り扱っていません"})
    return text({"見つかった本": [{"商品番号": b["id"], "書名": b["title"], "価格": b["price"]} for b in items]})


@server.tool(structured_output=False)
def check_stock(
    item_id: Annotated[str, Field(description="商品番号（例：C101）")],
) -> str:
    """商品番号を指定して、その本の在庫があるかと、発注してから届くまでの日数を調べる"""
    item = call_api("GET", f"/stock/{item_id}")
    if "error" in item:
        return not_found(item_id)
    state = "在庫あり" if item["in_stock"] else "在庫なし（取り寄せ）"
    return text({"商品番号": item["id"], "書名": item["title"], "在庫": state,
                 "届くまで": f"{item['delivery_days']}日"})


@server.tool(structured_output=False)
def place_order(
    item_id: Annotated[str, Field(description="商品番号（例：C101）")],
) -> str:
    """商品番号を指定して、その本を1冊発注する"""
    order = call_api("POST", "/orders", {"item": item_id})
    if "error" in order:
        return not_found(item_id)
    return text({"結果": f"「{order['title']}」を発注しました", "発注番号": order["order_id"],
                 "書名": order["title"], "届く予定日": order["delivery_date"]})


if __name__ == "__main__":
    try:
        server.run()   # 標準入出力で、クライアント（教材のスクリプトや Agent）からのメッセージを待つ
    except KeyboardInterrupt:
        pass   # Ctrl+C はクライアントと同時にここにも届く。英語のエラーを出さずに静かに終わる
