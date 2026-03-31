from common.enums import WebsocketResponseType


async def send_error_message(
    consumer, message: str, error_details=None, status_code=400
):
    await consumer.send_json(
        {
            "response_type": WebsocketResponseType.ERROR_RESPONSE,
            "status_code": status_code,
            "message": message,
            "details": error_details,
        }
    )
