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
    print("🔔 Slack /checkstock command received")

    item_name = request.form.get("text")
    print("📝 Item received from Slack:", item_name)

    if not item_name:
        print("⚠️ No item name provided")
        return "❌ Usage: /checkstock <item name>"

    headers = {
        "Authorization": f"Bearer {DANABOOKS_TOKEN}",
        "identifier": DANABOOKS_IDENTIFIER
    }

    params = {
        "name": item_name
    }

    # 🔍 DEBUG LOGS
    print("🔐 DANABOOKS TOKEN:", DANABOOKS_TOKEN)
    print("🆔 IDENTIFIER:", DANABOOKS_IDENTIFIER)
    print("📤 REQUEST HEADERS:", headers)
    print("📤 REQUEST PARAMS:", params)
    print("🌐 Calling Danabooks API...")

    try:
        response = requests.get(
            DANABOOKS_URL,
            headers=headers,
            params=params,
            timeout=15
        )

        print("📥 Danabooks status code:", response.status_code)
        print("📥 Danabooks raw response:", response.text)

        response.raise_for_status()
        data = response.json()

    except Exception as e:
        print("❌ API ERROR:", str(e))
        return f"❌ API error: {str(e)}"

    if not data.get("success"):
        print("⚠️ API returned success = false")
        return f"❌ No data found for *{item_name}*"

    print("✅ Stock data received successfully")
    return format_slack_response(data)


def format_slack_response(data):
    print("🧾 Formatting Slack response")

    exact = data.get("exact_match")
    matches = data.get("matches", [])

    if not matches:
        print("⚠️ No matches found")
        return "❌ No matching items found."

    msg = f"*Stock check result*\n"
    msg += f"Item searched: `{data.get('item_input')}`\n"
    msg += f"Exact match: {'✅ Yes' if exact else '❌ No'}\n\n"

    msg += "```"
    msg += "ID    | Item Name                     | Stock\n"
    msg += "-" * 45 + "\n"

    for m in matches:
        print("📦 Match found:", m)
        msg += (
            f"{m['id']:<5} | "
            f"{m['name'][:28]:28} | "
            f"{m['stock_qty']}\n"
        )

    msg += "```"

    print("📨 Sending response back to Slack")
    return msg


if __name__ == "__main__":
    print("🚀 Flask app starting...")
    app.run()