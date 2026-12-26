import html

HARDCODED_LINKS = {
    "abc123": "https://knmadhu2006-05.github.io/LinkSnip/",
    "awsdoc": "https://docs.aws.amazon.com/lambda/",
}


def _not_found_response(code):
    safe_code = html.escape(code or "")
    body = (
        "<!doctype html><html><head><meta charset='utf-8'><title>404 - Not Found</title></head>"
        "<body style='font-family:sans-serif;padding:2rem;'>"
        f"<h1>404 - Short code not found</h1><p>No redirect exists for <code>{safe_code}</code>.</p>"
        "</body></html>"
    )
    return {
        "statusCode": 404,
        "headers": {"Content-Type": "text/html; charset=utf-8"},
        "body": body,
    }


def lambda_handler(event, context):
    params = (event or {}).get("pathParameters") or {}
    code = (params.get("code") or "").strip()

    target = HARDCODED_LINKS.get(code)
    if not target:
        return _not_found_response(code)

    return {
        "statusCode": 302,
        "headers": {"Location": target},
        "body": "",
    }
