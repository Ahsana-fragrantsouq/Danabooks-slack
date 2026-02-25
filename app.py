import os
import requests
from flask import Flask, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

DANABOOKS_URL = "https://transactionhub.zerobook.fun/api/v1/check-stock"
DANABOOKS_TOKEN = os.getenv("DANABOOKS_TOKEN")
DANABOOKS_IDENTIFIER = os.getenv("DANABOOKS_IDENTIFIER")


@app.route("/slack/checkstock", methods=["POST"])
def check_stock():
    item_name = request.form.get("text")

    if not item_name:
        return "❌ Usage: /checkstock <item name>"

    headers = {
        "Authorization": f"Bearer {DANABOOKS_TOKEN}",
        "identifier": DANABOOKS_IDENTIFIER
    }

    params = {
        "name": item_name
    }

    print("TOKEN:", DANABOOKS_TOKEN)
    print("IDENTIFIER:", DANABOOKS_IDENTIFIER)
    print("HEADERS:", headers)
    print("PARAMS:", params)
    try:
        response = requests.get(
            DANABOOKS_URL,
            headers=headers,
            params=params,
            timeout=15
        )
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        return f"❌ API error: {str(e)}"

    if not data.get("success"):
        return f"❌ No data found for *{item_name}*"

    return format_slack_response(data)


def format_slack_response(data):
    exact = data.get("exact_match")
    matches = data.get("matches", [])

    if not matches:
        return "❌ No matching items found."

    msg = f"*Stock check result*\n"
    msg += f"Item searched: `{data.get('item_input')}`\n"
    msg += f"Exact match: {'✅ Yes' if exact else '❌ No'}\n\n"

    msg += "```"
    msg += "ID    | Item Name                     | Stock\n"
    msg += "-" * 45 + "\n"

    for m in matches:
        msg += (
            f"{m['id']:<5} | "
            f"{m['name'][:28]:28} | "
            f"{m['stock_qty']}\n"
        )

    msg += "```"

    return msg


if __name__ == "__main__":
    app.run()