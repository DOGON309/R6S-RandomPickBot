
from playwright.sync_api import sync_playwright

URL = "https://www.ubisoft.com/en-au/game/rainbow-six/siege/game-info/operators"


def inspect_request(request):
    if "cms-cache.ubisoft.com/GraphQL" not in request.url:
        return

    headers = request.all_headers()

    print("\n" + "=" * 70)
    print("GraphQL通信を検出")
    print("=" * 70)

    print("\n【URL】")
    print(request.url)

    print("\n【認証関連ヘッダー】")

    for name, value in headers.items():
        if any(
            keyword in name.lower()
            for keyword in [
                "token",
                "authorization",
                "contentful",
                "ubi-app"
            ]
        ):
            print(f"{name}: {value}")

    print("\n【リクエスト種別】")
    print("Method:", request.method)
    print("Resource type:", request.resource_type)


def main():
    print("Ubisoft公式サイトを開いています...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.on("request", inspect_request)

        try:
            page.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            print("\n通信を監視しています...")
            page.wait_for_timeout(15000)

            input("\nEnterキーで終了します。")

        except Exception as e:
            print("エラー:", e)

        finally:
            browser.close()


if __name__ == "__main__":
    main()
