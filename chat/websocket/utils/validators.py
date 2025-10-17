import uuid

from common.enums import WebsocketResponseType

from .response_messages import send_error_message  # if you moved the helper to utils


async def validate_request_data(consumer, data: dict):
    """
    Validate the incoming WebSocket message payload manually.
    Expected format:
    {
        "thread_id": "<uuid-string>",
        "content": "<string>"
    }
    """
    # Check that data is a dict
    if not isinstance(data, dict):
        await send_error_message(
            consumer,
            "Invalid request format",
            {"error": "Expected JSON object"},
            status_code=400,
        )
        return None

    # Required fields
    required_fields = ["thread_id", "content"]
    missing_fields = [f for f in required_fields if f not in data]
    if missing_fields:
        await send_error_message(
            consumer,
            "Missing required fields",
            {"missing_fields": missing_fields},
            status_code=400,
        )
        return None

    thread_id = data["thread_id"]
    content = data["content"]

    # Validate field types
    if not isinstance(thread_id, str):
        await send_error_message(
            consumer,
            "Invalid field type",
            {"field": "thread_id", "expected": "string"},
            status_code=400,
        )
        return None

    if not isinstance(content, str):
        await send_error_message(
            consumer,
            "Invalid field type",
            {"field": "content", "expected": "string"},
            status_code=400,
        )
        return None

    # Validate UUID format
    try:
        uuid.UUID(thread_id)
    except Exception:
        await send_error_message(
            consumer,
            "Invalid thread_id format",
            {"field": "thread_id", "expected": "valid UUID string"},
            status_code=400,
        )
        return None

    # Validate non-empty content
    if not content.strip():
        await send_error_message(
            consumer,
            "Content cannot be empty",
            {"field": "content"},
            status_code=400,
        )
        return None

    return data
