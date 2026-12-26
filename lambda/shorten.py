import base64
import json
import os
import secrets
import string

ALPHABET = string.ascii_letters + string.digits
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")


def _cors_headers():
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
        "Access-Control-Allow-Methods": "POST,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }


def lambda_handler(event, context):
    method = (event or {}).get("requestContext", {}).get("http", {}).get("method", "")
    if method == "OPTIONS":
        return {"statusCode": 204, "headers": _cors_headers(), "body": ""}

    raw_body = (event or {}).get("body") or "{}"
    if (event or {}).get("isBase64Encoded"):
        raw_body = base64.b64decode(raw_body).decode("utf-8")

    try:
        data = json.loads(raw_body)
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": _cors_headers(),
            "body": json.dumps({"error": "Invalid JSON body"}),
        }

    url = (data.get("url") or "").strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        return {
            "statusCode": 400,
            "headers": _cors_headers(),
            "body": json.dumps({"error": "url must start with http:// or https://"}),
        }

    code = "".join(secrets.choice(ALPHABET) for _ in range(6))
    return {
        "statusCode": 200,
        "headers": _cors_headers(),
        "body": json.dumps({"code": code, "url": url}),
    }
