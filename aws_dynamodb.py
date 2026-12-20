"""
Pixora DynamoDB connection foundation.

Credentials are deliberately not stored in source code. Boto3 uses the standard
AWS credential provider chain (IAM role, environment variables, shared profile,
or other supported providers).
"""
import os
import boto3
from botocore.exceptions import BotoCoreError, ClientError

AWS_REGION = os.environ.get("AWS_REGION", "ap-southeast-2")

TABLE_NAMES = {
    "availability": "Pixora_Availability",
    "bookings": "Pixora_Bookings",
    "customers": "Pixora_Customers",
    "feedback": "Pixora_Feedback",
    "notifications": "Pixora_Notifications",
    "photographer_prices": "Pixora_PhotographerPrices",
    "photographers": "Pixora_Photographers",
    "photographer_settings": "Pixora_PhotographerSettings",
}

# Key names/types read from the user's DynamoDB Tables screenshots.
EXPECTED_KEYS = {
    "Pixora_Availability": [("photographer_id", "HASH"), ("slot_datetime", "RANGE")],
    "Pixora_Bookings": [("booking_id", "HASH")],
    "Pixora_Customers": [("email", "HASH")],
    "Pixora_Feedback": [("photographer_id", "HASH"), ("booking_id", "RANGE")],
    "Pixora_Notifications": [("recipient_key", "HASH"), ("notification_key", "RANGE")],
    "Pixora_PhotographerPrices": [("photographer_id", "HASH"), ("service_name", "RANGE")],
    "Pixora_Photographers": [("photographer_id", "HASH")],
    "Pixora_PhotographerSettings": [("photographer_id", "HASH")],
}


def dynamodb_resource():
    """Return a regional DynamoDB resource using the standard AWS credential chain."""
    return boto3.resource("dynamodb", region_name=AWS_REGION)


def dynamodb_client():
    """Return a regional low-level DynamoDB client."""
    return boto3.client("dynamodb", region_name=AWS_REGION)


def table(logical_name):
    """Get a table by its Pixora logical name, e.g. table('bookings')."""
    if logical_name not in TABLE_NAMES:
        raise KeyError(f"Unknown Pixora DynamoDB table key: {logical_name}")
    return dynamodb_resource().Table(TABLE_NAMES[logical_name])


def verify_tables():
    """
    Verify that all expected tables exist and that their partition/sort key names
    match the schema visible in the supplied AWS screenshots. Does not write data.
    """
    client = dynamodb_client()
    results = []
    for table_name, expected in EXPECTED_KEYS.items():
        try:
            description = client.describe_table(TableName=table_name)["Table"]
            actual = sorted(
                (item["AttributeName"], item["KeyType"])
                for item in description.get("KeySchema", [])
            )
            expected_sorted = sorted(expected)
            results.append({
                "table": table_name,
                "status": description.get("TableStatus", "UNKNOWN"),
                "expected_keys": expected_sorted,
                "actual_keys": actual,
                "keys_match": actual == expected_sorted,
            })
        except (ClientError, BotoCoreError) as exc:
            code = getattr(exc, "response", {}).get("Error", {}).get("Code", type(exc).__name__)
            results.append({
                "table": table_name,
                "status": "ERROR",
                "keys_match": False,
                "error": code,
            })
    return results
