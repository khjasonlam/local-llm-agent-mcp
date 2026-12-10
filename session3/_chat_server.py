"""4.2 で Agent にもう1つつなぐ「外部のツール」：架空の社内チャットの通知サーバー（MCP サーバー）。

社内チャットのサービスが提供している MCP サーバー、という想定で作った架空のものです。
実際にはどこにも通信せず、だれにもメッセージは届きません。

自分で直接実行するものではありません（4.2 のスクリプトが起動します）。
"""
import json
import sys
from typing import Annotated

from mcp.server.mcpserver import MCPServer
from pydantic import Field

server = MCPServer("チャット通知サーバー")

sent: list[dict] = []   # 送ったことにしたメッセージ（プログラムを動かしている間だけ覚えている）


@server.tool(structured_output=False)
def send_message(
    to: Annotated[str, Field(description="送る相手（例：図書館の担当者）")],
    message: Annotated[str, Field(description="送る文章")],
) -> str:
    """社内チャットで、相手を指定してメッセージを送る"""
    # 本物の MCP サーバーなら、ここで社内チャットの API を呼び出す（実際には通信しない）。
    # 行の [API] は、ここが MCP ではなく、ふつうの API のやりとりだという印（発注サーバーと同じ）
    body = json.dumps({"to": to, "message": message}, ensure_ascii=False)
    print(f"  チャット通知 → 社内チャット  [API] POST /messages {body}", file=sys.stderr, flush=True)
    sent.append({"to": to, "message": message})
    print(f"  チャット通知 ← 社内チャット  [API] {{\"ok\": true, \"message_id\": \"M{len(sent):04d}\"}}",
          file=sys.stderr, flush=True)
    return json.dumps({"結果": f"{to}にメッセージを送りました", "送った文章": message}, ensure_ascii=False)


if __name__ == "__main__":
    try:
        server.run()   # 標準入出力で、クライアント（Agent）からのメッセージを待つ
    except KeyboardInterrupt:
        pass   # Ctrl+C はクライアントと同時にここにも届く。英語のエラーを出さずに静かに終わる
