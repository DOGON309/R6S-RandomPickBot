
import json
import time
import requests

from pathlib import Path
from playwright.sync_api import sync_playwright


# ============================================================
# 設定
# ============================================================

SITE_URL = (
    "https://www.ubisoft.com/en-au/game/rainbow-six/"
    "siege/game-info/operators"
)

API_URL = (
    "https://cms-cache.ubisoft.com/GraphQL/content/v1/"
    "spaces/p0f8o8d25gmk"
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

QUERY = """
query($preview: Boolean, $tag: String) {
  operatorGlobalCollection(
    where: { tags: $tag }
    preview: $preview
    order: operatorLaunchDate_DESC
  ) {
    items {
      slug
      operatorName
      operatorIcon {
        url
      }
      operatorImage {
        url
        width
        height
      }
      side
      roles
    }
  }
}
"""

VARIABLES = {
    "preview": False,
    "tag": "BR-rainbow-six GA-siege",
}

EXPECTED_SIDES = {
    "Solid Snake": True,
    "Noor": False,
    "Doc": False,
}


# ============================================================
# 1. アクセストークンを自動取得
# ============================================================

def get_access_headers():

    print("Ubisoft公式サイトを開いています...")
    print("アクセストークンを取得しています...")

    captured = {}

    def inspect_request(request):

        if "cms-cache.ubisoft.com/GraphQL" not in request.url:
            return

        try:
            headers = request.all_headers()

            app_name = headers.get("ubi-appname", "")

            # RainbowSixSiege用の通信だけを対象にする
            if app_name != "RainbowSixSiege":
                return

            authorization = headers.get("authorization")

            if not authorization:
                return

            captured["authorization"] = authorization
            captured["ubi-appid"] = headers.get("ubi-appid")
            captured["ubi-appname"] = app_name
            captured["user-agent"] = headers.get("user-agent", "")

        except Exception:
            pass

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.on("request", inspect_request)

        try:
            page.goto(
                SITE_URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            # GraphQL通信を待つ
            for _ in range(30):

                if captured.get("authorization"):
                    break

                page.wait_for_timeout(1000)

        finally:
            browser.close()

    if not captured.get("authorization"):
        raise RuntimeError(
            "アクセストークンを取得できませんでした。"
            "公式サイトの通信や認証ヘッダーを確認してください。"
        )

    print("アクセストークンの取得に成功しました。")

    return {
        "authorization": captured["authorization"],
        "ubi-appid": captured["ubi-appid"],
        "ubi-appname": captured["ubi-appname"],
        "User-Agent": captured["user-agent"],
        "Accept": "application/json",
    }


# ============================================================
# 2. GraphQL APIからオペレーターを取得
# ============================================================

def fetch_operators(headers):

    print("\nGraphQL APIに接続しています...")

    response = requests.get(
        API_URL,
        headers=headers,
        params={
            "query": QUERY,
            "variables": json.dumps(VARIABLES),
        },
        timeout=30,
    )

    print("HTTPステータス:", response.status_code)

    response.raise_for_status()

    result = response.json()

    if result.get("errors"):
        raise RuntimeError(
            f"GraphQLエラー: {result['errors']}"
        )

    items = (
        result.get("data", {})
        .get("operatorGlobalCollection", {})
        .get("items", [])
    )

    if not items:
        raise RuntimeError("オペレーターを取得できませんでした。")

    return items


# ============================================================
# 3. データを検証・陣営別に振り分け
# ============================================================

def organize_operators(items):

    attackers = []
    defenders = []

    names = set()

    for item in items:

        name = (item.get("operatorName") or "").strip()
        side = item.get("side")

        icon = item.get("operatorIcon") or {}
        image = item.get("operatorImage") or {}

        icon_url = icon.get("url")
        image_url = image.get("url")

        if not name:
            raise ValueError("名前が空のオペレーターがあります。")

        if name in names:
            raise ValueError(f"名前が重複しています: {name}")

        names.add(name)

        if not isinstance(side, bool):
            raise ValueError(
                f"{name} のsideが不正です: {side}"
            )

        if not icon_url or not image_url:
            raise ValueError(
                f"{name} の画像URLが不足しています。"
            )

        operator = {
            "name": name,
            "thumbnail": image_url,
            "icon": icon_url,
        }

        if side is True:
            attackers.append(operator)

        else:
            defenders.append(operator)

    # 既知のオペレーターで陣営を確認
    side_by_name = {
        item["name"]: True for item in attackers
    }

    side_by_name.update({
        item["name"]: False for item in defenders
    })

    for name, expected_side in EXPECTED_SIDES.items():

        actual_side = side_by_name.get(name)

        if actual_side is not expected_side:
            raise ValueError(
                f"{name} の陣営が想定と異なります。"
            )

    if not attackers or not defenders:
        raise ValueError("攻撃側または防衛側が空です。")

    if len(attackers) + len(defenders) != len(items):
        raise ValueError("陣営別の振り分けに失敗しました。")

    return attackers, defenders


# ============================================================
# 4. JSON保存
# ============================================================

def save_json(filename, data):

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    path = DATA_DIR / filename
    temporary_path = path.with_suffix(".json.tmp")

    with temporary_path.open("w", encoding="utf-8") as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=4,
        )

    temporary_path.replace(path)

    print(f"保存しました: {path}")


# ============================================================
# メイン処理
# ============================================================

def main():

    print("=" * 50)
    print("Rainbow Six Siege オペレーター情報更新")
    print("=" * 50)

    headers = get_access_headers()

    items = fetch_operators(headers)

    attackers, defenders = organize_operators(items)

    print("\n取得・検証結果")
    print("-" * 40)
    print("総取得数:", len(items))
    print("攻撃側:", len(attackers))
    print("防衛側:", len(defenders))

    # 検証がすべて完了してから保存
    save_json("attackers.json", attackers)
    save_json("defenders.json", defenders)

    print("\n更新が完了しました！")


if __name__ == "__main__":
    try:
        main()

    except Exception as e:
        print("\nエラーが発生しました:")
        print(e)
