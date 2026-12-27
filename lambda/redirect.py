import json
import os

TABLE_NAME = os.environ.get("LINKS_TABLE", "links")
LOCAL_DB_FILE = os.path.join(os.path.dirname(__file__), "..", "links.json")
USE_LOCAL = os.environ.get("USE_LOCAL_DB", "1") == "1"

def get_local(code):
    if not os.path.exists(LOCAL_DB_FILE):
        return None
    with open(LOCAL_DB_FILE, "r") as f:
        data = json.load(f)
    return data.get(code)

def lambda_handler(event, context=None):
    code = (event.get("pathParameters") or {}).get("code", "")
    try:
        if USE_LOCAL:
            item = get_local(code)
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
