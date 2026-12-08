"""3.3 ツールの説明を見る（もっと試す）

内蔵の図書館のツールの説明と、発注サーバー（架空）から MCP で受け取ったツールの説明を見比べます。
  ① 内蔵：Agent のプログラムに書いてある説明（第2回と同じ、_library.py の TOOLS）
  ② 外部：発注サーバーに「何ができますか？」（tools/list）と聞いて返ってきた説明
  ③ ② を、Agent が LLM に渡す形に入れ替えたもの（4.1 の Agent も、起動したときに同じことをする）
LLM が受け取るのは ① と ③ です。① と ③ が同じ形になっていることを確かめます。
LLM は使わないので、Ollama が起動していなくても動きます。

② で見る発注サーバーのツールは差し替えられます（search_catalog・check_stock・place_order）。

実行:
    uv run session3/3.3_tool_descriptions.py
    uv run session3/3.3_tool_descriptions.py place_order
"""
import sys

from _agent import to_ollama
from _common import Server, heading, pretty, run
from _library import TOOLS


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "search_catalog"

    # 発注サーバーに「何ができますか？」と聞いておく（3.1 の ② と同じやりとり）
    server = Server("_order_server.py", "発注サーバー")
    try:
        server.hello()
        tools = server.list_tools()
    finally:
        server.close()
    tool = next((t for t in tools if t["name"] == name), None)
    if tool is None:
        sys.exit(f"発注サーバーに {name} というツールはありません。使えるのは {', '.join(t['name'] for t in tools)} です。")

    # ① 内蔵：自分たちで書いて、Agent のプログラムの中に持っている説明
    print(heading("① 内蔵：Agent のプログラムに書いてある説明"))
    print(pretty(TOOLS[0]))
    print("自分たちで書いて、Agent の中に持っている（第2回と同じ）\n")

    # ② 外部：発注サーバーが書いて、MCP で返してきた説明
    print(heading("② 外部：発注サーバーから MCP で受け取った説明（tools/list）"))
    print(pretty(tool))
    print("発注サーバーが書いたもの。Agent のプログラムには書かれていない\n")

    # ③ Agent が、② を ① と同じ形に入れ替える（中身は変えずに、入れ物の名前をそろえるだけ）
    print(heading("③ ② を、Agent が LLM に渡す形に入れ替えたもの"))
    print(pretty(to_ollama(tool)))
    print("中身は ② のまま。inputSchema を parameters に入れ替えて、① と同じ入れ物に入れただけ\n")

    print(heading("まとめ"))
    print("LLM が受け取るのは ① と ③。同じ形なので、LLM には内蔵か外部かの区別がつかない")
    print("4.1 の Agent は、起動したときにこの入れ替えをして、内蔵と外部の説明を1つの一覧にして LLM に渡す")


if __name__ == "__main__":
    run(main)
