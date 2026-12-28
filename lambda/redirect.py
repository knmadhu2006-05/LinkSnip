import json
import os

TABLE_NAME = os.environ.get("LINKS_TABLE", "links")
LOCAL_DB_FILE = os.path.join(os.path.dirname(__file__), "..", "links.json")
USE_LOCAL = os.environ.get("USE_LOCAL_DB", "1") == "1"


def get_local(code):
    if not os.path.exists(LOCAL_DB_FILE):
        return None
    with open(LOCAL_DB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get(code)


def increment_local_clicks(code):
    if not os.path.exists(LOCAL_DB_FILE):
        return
    with open(LOCAL_DB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    item = data.get(code)
    if not item:
        return
    item["clicks"] = int(item.get("clicks", 0)) + 1
    data[code] = item
    with open(LOCAL_DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def lambda_handler(event, context=None):
    code = (event.get("pathParameters") or {}).get("code", "")
    try:
        if USE_LOCAL:
            item = get_local(code)
            if not item:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "text/html"},
                    "body": f"<h1>404 - Short code not found</h1><p>No redirect exists for <code>{code}</code>.</p>",
                }
            increment_local_clicks(code)
        else:
            import boto3
            dynamodb = boto3.resource("dynamodb")
            table = dynamodb.Table(TABLE_NAME)
            res = table.get_item(Key={"code": code})
            item = res.get("Item")
            if not item:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "text/html"},
                    "body": f"<h1>404 - Short code not found</h1><p>No redirect exists for <code>{code}</code>.</p>",
                }
            table.update_item(
                Key={"code": code},
                UpdateExpression="ADD clicks :one",
                ExpressionAttributeValues={":one": 1},
            )

        return {
            "statusCode": 302,
            "headers": {"Location": item["longUrl"]},
            "body": "",
        }
    except Exception:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "text/html"},
            "body": "<h1>500 - Server Error</h1><p>Something went wrong while looking up this link.</p>",
        }
