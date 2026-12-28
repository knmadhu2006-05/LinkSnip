import json
import os

TABLE_NAME = os.environ.get("LINKS_TABLE", "links")
LOCAL_DB_FILE = os.path.join(os.path.dirname(__file__), "..", "links.json")
USE_LOCAL = os.environ.get("USE_LOCAL_DB", "1") == "1"


def _cors_headers():
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }


def _get_local(code):
    if not os.path.exists(LOCAL_DB_FILE):
        return None
    with open(LOCAL_DB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get(code)


def lambda_handler(event, context=None):
    code = ((event.get("pathParameters") or {}).get("code") or "").strip()
    if not code:
        return {
            "statusCode": 400,
            "headers": _cors_headers(),
            "body": json.dumps({"error": "Short code is required."}),
        }

    try:
        if USE_LOCAL:
            item = _get_local(code)
        else:
            import boto3
            dynamodb = boto3.resource("dynamodb")
            table = dynamodb.Table(TABLE_NAME)
            res = table.get_item(Key={"code": code})
            item = res.get("Item")

        if not item:
            return {
                "statusCode": 404,
                "headers": _cors_headers(),
                "body": json.dumps({"error": "Short code not found."}),
            }

        return {
            "statusCode": 200,
            "headers": _cors_headers(),
            "body": json.dumps({
                "code": code,
                "longUrl": item.get("longUrl"),
                "createdAt": item.get("createdAt"),
                "clicks": int(item.get("clicks", 0)),
            }),
        }
    except Exception:
        return {
            "statusCode": 500,
            "headers": _cors_headers(),
            "body": json.dumps({"error": "Something went wrong while fetching stats."}),
        }
