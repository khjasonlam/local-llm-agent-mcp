"""発注サーバーが中で呼び出す「発注サービスの API」：架空の本の発注サービス。

本の発注サービス（図書館や書店から注文を受けて本を届ける会社）が、プログラム向けに用意している入口（API）、という想定で作った架空のものです。
実際にはどこにも通信せず、どこにも発注しません。データはこのファイルの中のダミーだけです。

API は、プログラムがプログラムを呼ぶための決まりです。呼ぶ側は「どの URL に何を送れば、何が返ってくるか」を前もって知っている必要があります。
返事は、本物の API によくある英語の名前（id・title・price など）のデータです。

発注サーバー（_order_server.py）は、この API を呼んで、返事を AI が読みやすい日本語の文に包み直します。
3.2 では、この API をプログラムから直接呼ぶ場合と、MCP で発注サーバーに頼む場合を見比べます。

自分で直接実行するものではありません（3.2 のスクリプトと、発注サーバーが使います）。
"""
from datetime import date, timedelta

# ── 発注サービスで発注できる本（架空） ──────────────────────────────
CATALOG = [
    {"id": "C101", "title": "Linuxコマンド入門", "price": 3520, "stock": 0, "days": 14},
    {"id": "C102", "title": "はじめてのRust", "price": 2860, "stock": 12, "days": 3},
    {"id": "C103", "title": "はじめてのGo", "price": 2640, "stock": 5, "days": 3},
    {"id": "C104", "title": "TypeScript入門", "price": 2970, "stock": 8, "days": 3},
    {"id": "C105", "title": "データベース設計のきほん", "price": 3080, "stock": 3, "days": 5},
    {"id": "C106", "title": "図解 ネットワークのしくみ", "price": 2420, "stock": 0, "days": 21},
]

orders: list[dict] = []   # 受け付けた発注（プログラムを動かしている間だけ覚えている）


def request(method: str, path: str, body: dict | None = None) -> dict:
    """発注サービスの API を呼び出したことにして、返事のデータを返す（実際には通信しない）。

    method は GET（調べる）か POST（登録する）。path は「/catalog?q=Rust」のような、URL の後ろの部分。
    使えるのは次の3つ：
      GET  /catalog?q=言葉   書名に言葉を含む本の一覧
      GET  /stock/商品番号   在庫と、届くまでの日数
      POST /orders          body の {"item": 商品番号} の本を1冊発注する
    """
    route, _, query = path.partition("?")
    if method == "GET" and route == "/catalog":
        hits = search(query.removeprefix("q="))
        return {"items": [{"id": b["id"], "title": b["title"], "price": b["price"]} for b in hits]}
    if method == "GET" and route.startswith("/stock/"):
        item = find_item(route.removeprefix("/stock/"))
        if item is None:
            return {"error": "item_not_found"}
        return {"id": item["id"], "title": item["title"], "in_stock": item["stock"] > 0,
                "delivery_days": item["days"]}
    if method == "POST" and route == "/orders":
        item = find_item(str((body or {}).get("item", "")))
        if item is None:
            return {"error": "item_not_found"}
        order = {"order_id": f"PO-{len(orders) + 1:04d}", "id": item["id"], "title": item["title"],
                 "delivery_date": (date.today() + timedelta(days=item["days"])).isoformat()}
        orders.append(order)
        return order
    return {"error": "unknown_request"}


def search(keyword: str) -> list[dict]:
    """書名に keyword を含む本。「Rustの本」「Rust 本」「Rust本」のような言葉でも探せるように、
    「の本」と、言葉の終わりの「本」は除く（_library.py の search_books と同じ処理）。"""
    words = [w.lower().removesuffix("本") for w in keyword.replace("の本", " ").split()]
    words = [w for w in words if w]
    return [b for b in CATALOG if words and all(w in b["title"].lower() for w in words)]


def find_item(item_id: str):
    return next((b for b in CATALOG if b["id"] == item_id.strip().upper()), None)
