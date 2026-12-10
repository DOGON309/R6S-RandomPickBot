
import json
import requests


URL = (
    "https://cms-cache.ubisoft.com/"
    "GraphQL/content/v1/spaces/p0f8o8d25gmk"
)


# Ubisoft公式サイトのRainbowSixSiege用認証情報
# inspect_operator_api.py で取得した値を設定してください。
ACCESS_TOKEN = "SkG4eubnwNTm5m8wVRuJURB9w-EjS1iXNpQ2kS8DzGg"


HEADERS = {
    "ubi-appid": "685a3038-2b04-47ee-9c5a-6403381a46aa",
    "ubi-appname": "RainbowSixSiege",
    "authorization": f"Bearer {ACCESS_TOKEN}",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/159.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}


QUERY = """
query(
    $preview: Boolean
    $tag: String
) {
    operatorGlobalCollection(
        where: { tags: $tag }
        preview: $preview
        order: operatorLaunchDate_DESC
    ) {
        items {
            sys {
                id
            }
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


def main():
    print("Ubisoft GraphQL APIに接続しています...")

    if ACCESS_TOKEN == "ここにRainbowSixSiege用のトークンを入力":
        print("アクセストークンを設定してください。")
        return

    params = {
        "query": QUERY,
        "variables": json.dumps(
            VARIABLES,
            ensure_ascii=False
        ),
    }

    try:
        response = requests.get(
            URL,
            params=params,
            headers=HEADERS,
            timeout=30
        )

        print(f"\nHTTPステータス: {response.status_code}")

        try:
            result = response.json()
        except ValueError:
            print("\nJSON形式ではないレスポンスです。")
            print(response.text)
            return

        if response.status_code != 200:
            print("\n【APIエラー】")
            print(
                json.dumps(
                    result,
                    indent=4,
                    ensure_ascii=False
                )
            )
            return

        if "errors" in result:
            print("\n【GraphQLエラー】")
            print(
                json.dumps(
                    result["errors"],
                    indent=4,
                    ensure_ascii=False
                )
            )
            return

        operators = (
            result
            .get("data", {})
            .get("operatorGlobalCollection", {})
            .get("items", [])
        )

        print("\n" + "=" * 60)
        print("オペレーター取得結果")
        print("=" * 60)

        print(f"取得件数: {len(operators)}")

        for operator in operators:
            name = operator.get("operatorName", "不明")
            side = operator.get("side")
            slug = operator.get("slug")

            print(f"{name} | side={side} | slug={slug}")

        print("\n【取得データ】")
        print(
            json.dumps(
                operators,
                indent=4,
                ensure_ascii=False
            )
        )

    except requests.RequestException as e:
        print(f"\n通信エラー: {e}")


if __name__ == "__main__":
    main()
