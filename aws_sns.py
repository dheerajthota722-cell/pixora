"""Optional Amazon SNS integration for Pixora.

The topic is intended for non-personal booking-event alerts (for example,
operations/admin monitoring). Do not publish customer-specific booking details
to a shared topic: every topic subscriber receives every published message.
For private customer/photographer messages, use a separately designed,
recipient-targeted delivery flow and obtain consent before SMS delivery.
"""
import json
import os
from datetime import datetime, timezone

import boto3
from botocore.exceptions import BotoCoreError, ClientError

AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-2")
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "").strip()


def publish_booking_event(event_type, booking_reference, status):
    """Publish a minimal, non-PII booking event to the configured SNS topic.

    Returns None when SNS is not configured. Raises a RuntimeError with a
    safe error code when AWS rejects a configured publish operation.
    """
    if not SNS_TOPIC_ARN:
        return None
    payload = {
        "source": "pixora",
        "event_type": str(event_type),
        "booking_reference": str(booking_reference),
        "status": str(status),
        "occurred_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        response = boto3.client("sns", region_name=AWS_REGION).publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="Pixora booking event",
            Message=json.dumps(payload, separators=(",", ":")),
        )
        return response.get("MessageId")
    except (ClientError, BotoCoreError) as exc:
        code = getattr(exc, "response", {}).get("Error", {}).get("Code", type(exc).__name__)
        raise RuntimeError(f"SNS publish failed ({code})") from exc
