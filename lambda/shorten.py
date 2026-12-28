import json
import os
import random
import re
import string
from datetime import datetime, timezone

TABLE_NAME = os.environ.get("LINKS_TABLE", "links")
API_HOST = os.environ.get("API_HOST", "")  # e.g., "127.0.0.1:8000"
LOCAL_DB_FILE = os.path.join(os.path.dirname(__file__), "..", "links.json")
USE_LOCAL = os.environ.get("USE_LOCAL_DB", "1") == "1"
ALIAS_PATTERN = re.compile(r"^[A-Za-z0-9-]{3,20}$")

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Content-Type": "application/json",
}


def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


def validate_url(long_url):
    if not isinstance(long_url, str) or not long_url.strip():
        return "URL is required."
    long_url = long_url.strip()
    if not (long_url.startswith("http://") or long_url.startswith("https://")):
        return "URL must start with http:// or https://."
    if len(long_url) > 2048:
        return "URL is too long (max 2048 characters)."
    if API_HOST and API_HOST in long_url:
        return "You cannot shorten a link that points to this API."
    return None


def validate_alias(alias):
    if alias is None:
        return None, ""
    if not isinstance(alias, str):
        return "Alias must be a string.", ""
    cleaned = alias.strip()
    if not cleaned:
        return None, ""
    if not ALIAS_PATTERN.match(cleaned):
        return "Alias must be 3-20 characters using only letters, numbers, and dashes.", ""
    return None, cleaned


def save_local(code, long_url, created_at):
    data = {}
    if os.path.exists(LOCAL_DB_FILE):
        with open(LOCAL_DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    if code in data:
        raise FileExistsError("ConditionalCheckFailedException")
    data[code] = {
        "code": code,
        "longUrl": long_url,
        "createdAt": created_at,
        "clicks": 0,
    }
    with open(LOCAL_DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def lambda_handler(event, context=None):
    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return {"statusCode": 400, "headers": CORS_HEADERS, "body": json.dumps({"error": "Invalid JSON body."})}

    long_url = body.get("url", "")
    err = validate_url(long_url)
    if err:
        return {"statusCode": 400, "headers": CORS_HEADERS, "body": json.dumps({"error": err})}

    alias_err, custom_alias = validate_alias(body.get("alias"))
    if alias_err:
        return {"statusCode": 400, "headers": CORS_HEADERS, "body": json.dumps({"error": alias_err})}

    long_url = long_url.strip()
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        if USE_LOCAL:
            if custom_alias:
                try:
                    save_local(custom_alias, long_url, created_at)
                    return {
                        "statusCode": 200,
                        "headers": CORS_HEADERS,
                        "body": json.dumps({
                            "code": custom_alias,
                            "longUrl": long_url,
                            "createdAt": created_at,
                            "clicks": 0,
                            "statsPath": f"/stats/{custom_alias}",
                        }),
                    }
                except FileExistsError:
                    return {
                        "statusCode": 409,
                        "headers": CORS_HEADERS,
                        "body": json.dumps({"error": "That alias is already taken."}),
                    }

            for _ in range(5):
                code = generate_code()
                try:
                    save_local(code, long_url, created_at)
                    return {
                        "statusCode": 200,
                        "headers": CORS_HEADERS,
                        "body": json.dumps({
                            "code": code,
                            "longUrl": long_url,
                            "createdAt": created_at,
                            "clicks": 0,
                            "statsPath": f"/stats/{code}",
                        }),
                    }
                except FileExistsError:
                    continue
            return {"statusCode": 500, "headers": CORS_HEADERS, "body": json.dumps({"error": "Could not generate a unique code. Please try again."})}
        else:
            import boto3
            from botocore.exceptions import ClientError

            dynamodb = boto3.resource("dynamodb")
            table = dynamodb.Table(TABLE_NAME)

            if custom_alias:
                try:
                    table.put_item(
                        Item={
                            "code": custom_alias,
                            "longUrl": long_url,
                            "createdAt": created_at,
                            "clicks": 0,
                        },
                        ConditionExpression="attribute_not_exists(code)",
                    )
                    return {
                        "statusCode": 200,
                        "headers": CORS_HEADERS,
                        "body": json.dumps({
                            "code": custom_alias,
                            "longUrl": long_url,
                            "createdAt": created_at,
                            "clicks": 0,
                            "statsPath": f"/stats/{custom_alias}",
                        }),
                    }
                except ClientError as e:
                    if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                        return {
                            "statusCode": 409,
                            "headers": CORS_HEADERS,
                            "body": json.dumps({"error": "That alias is already taken."}),
                        }
                    raise

            for _ in range(5):
                code = generate_code()
                try:
                    table.put_item(
                        Item={
                            "code": code,
                            "longUrl": long_url,
                            "createdAt": created_at,
                            "clicks": 0,
                        },
                        ConditionExpression="attribute_not_exists(code)",
                    )
                    return {
                        "statusCode": 200,
                        "headers": CORS_HEADERS,
                        "body": json.dumps({
                            "code": code,
                            "longUrl": long_url,
                            "createdAt": created_at,
                            "clicks": 0,
                            "statsPath": f"/stats/{code}",
                        }),
                    }
                except ClientError as e:
                    if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                        continue
                    raise
            return {"statusCode": 500, "headers": CORS_HEADERS, "body": json.dumps({"error": "Could not generate a unique code."})}
    except Exception:
        return {"statusCode": 500, "headers": CORS_HEADERS, "body": json.dumps({"error": "Internal server error while saving the link."})}
