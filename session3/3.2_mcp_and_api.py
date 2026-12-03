"""3.2 MCP と API の関係を見る

同じ「本を探す」を、2通りのやり方で実行して見比べます。
  ① 取次サービスの API を、プログラムから直接呼ぶ
  ② 発注サーバー（架空）に、MCP で頼む（サーバーの中で、① と同じ API が呼ばれる）
行の [API] と [MCP] の印で、どこで API が使われ、どこで MCP が使われているかがわかります。
[MCP] のメッセージは、読みやすいように改行して表示します（実際のやりとりは1行ずつです）。
LLM は使わないので、Ollama が起動していなくても動きます。

探す言葉は差し替えられます。

実行:
    uv run session3/3.2_mcp_and_api.py
    uv run session3/3.2_mcp_and_api.py "Go"
"""
import json
import sys

from _common import Server, heading, pad, pretty, run
from _supplier_api import request

WHO_WIDTH = 31   # 行の先頭の「誰と誰のやりとりか」の幅（サーバーの中から出る [API] の行と、印の位置をそろえる）


def main():
    keyword = sys.argv[1] if len(sys.argv) > 1 else "Rust"
    path = f"/catalog?q={keyword}"

    # ① API を直接呼ぶ：呼ぶ側のプログラムが、URL・引数・返事の形を前もって知っていて、自分で呼ぶ
    print(heading("① API を直接呼ぶ（呼ぶのはプログラム）"))
    say("プログラム → 取次サービス", f"[API] GET {path}")
    say("プログラム ← 取次サービス", "[API] " + json.dumps(request("GET", path), ensure_ascii=False))
    print("呼ぶ側が「どの URL に何を送れば、何が返ってくるか」を前もって知っている\n")

    # ② 同じことを MCP で頼む：クライアントはツールの名前と引数だけを書く。API はサーバーの中で呼ばれる
    print(heading("② 同じことを MCP で頼む"))
    server = Server("_order_server.py", "発注サーバー")
    try:
        server.hello()   # はじめまして（initialize）。3.1 と同じなので、表示は省く
        print("（はじめまして（initialize）は 3.1 と同じなので、表示を省きます）")
        msg = server.message("tools/call", {"name": "search_catalog", "arguments": {"keyword": keyword}})
        say("クライアント → 発注サーバー", "[MCP]\n" + pretty(msg))
        reply = server.send(msg)   # この間に、サーバーの中から [API] の行が出る
        say("クライアント ← 発注サーバー", "[MCP]\n" + pretty(reply))
    finally:
        server.close()
    print("サーバーを終了しました。\n")

    print(heading("まとめ"))
    print("MCP：クライアントと発注サーバーの間。ツールの名前と引数を、決まった形で頼む")
    print("API：発注サーバーと取次サービスの間。① と同じ頼みを、今までどおりプログラムが送る")
    print("発注サーバーは、API の返事（英語の名前のデータ）を、AI が読みやすい日本語の文に包み直して返す")


def say(who: str, text: str) -> None:
    """「誰と誰のやりとりか」を行の先頭にそろえて表示する。2行目からは、1行目の text の位置にそろえる。"""
    print(pad(who, WHO_WIDTH) + text.replace("\n", "\n" + " " * WHO_WIDTH))


if __name__ == "__main__":
    run(main)
