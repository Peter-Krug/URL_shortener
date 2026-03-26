import json
import os
import string
import random
import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.environ["TABLE_NAME"]

CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
}


def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


def respond(status_code, body):
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body),
    }


def lambda_handler(event, context):
    method = event.get("httpMethod", "")
    path = event.get("path", "")

    # OPTIONS Preflight (Browser schickt das vor jedem Cross-Origin Request)
    if method == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    # POST /shorten
    if method == "POST" and path == "/shorten":
        try:
            body = json.loads(event.get("body") or "{}")
            long_url = body.get("url", "").strip()
        except json.JSONDecodeError:
            return respond(400, {"error": "Ungültiger JSON-Body"})

        if not long_url or not long_url.startswith(("http://", "https://")):
            return respond(400, {"error": "Bitte eine gültige URL mit http/https angeben"})

        table = dynamodb.Table(TABLE_NAME)
        for _ in range(5):
            code = generate_code()
            try:
                table.put_item(
                    Item={"code": code, "long_url": long_url},
                    ConditionExpression="attribute_not_exists(code)",
                )
                break
            except ClientError as e:
                if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
                    raise
        else:
            return respond(500, {"error": "Konnte keinen eindeutigen Code erzeugen"})

        host = event.get("headers", {}).get("Host", "")
        stage = event.get("requestContext", {}).get("stage", "Prod")
        short_url = f"https://{host}/{stage}/{code}"

        return respond(200, {"short_url": short_url, "code": code})

    # GET /{code}
    if method == "GET" and len(path) > 1:
        code = path.lstrip("/")
        table = dynamodb.Table(TABLE_NAME)

        result = table.get_item(Key={"code": code})
        item = result.get("Item")

        if not item:
            return respond(404, {"error": "Kurzlink nicht gefunden"})

        return {
            "statusCode": 301,
            "headers": {
                "Location": item["long_url"],
                **CORS_HEADERS,
            },
            "body": "",
        }

    return respond(400, {"error": "Unbekannte Route"})
