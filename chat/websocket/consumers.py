import copy
import json
import logging
import uuid
from datetime import datetime

from channels.generic.websocket import (
    AsyncJsonWebsocketConsumer,
)

from common.enums import RoleTypeEnum, WebsocketResponseType
from llm_server.gemini_service import GeminiModel

from .utils.db_operations import create_message, get_user_thread_by_id, update_message
from .utils.response_messages import send_error_message
from .utils.validators import validate_request_data

logger = logging.getLogger(__name__)

request_schema = {
    "type": "object",
    "properties": {
        "thread_id": {"type": "string"},
        "content": {"type": "string"},
    },
}

response_schema = {
    "type": "object",
    "properties": {
        "response_type": {"type": "string"},
        "data": {
            "type": "object",
            "properties": {
                "thread_id": {"type": "string"},
                "message_id": {"type": "string"},
                "new_content": {"type": "string"},
            },
            "required": ["thread_id", "message_id", "new_content"],
        },
    },
    "required": ["response_type", "data"],
}


class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        """Handle WebSocket connection and initialize Gemini."""
        try:
            await self.accept()
            logger.info(f"WebSocket connected from channel {self.channel_name}")

            user = await self.scope.get("user")
            if not user or user.is_anonymous or not user.is_authenticated:
                logger.warning(f"Unauthorized connection attempt: {self.channel_name}")
                await send_error_message(
                    self,
                    "Authentication required",
                    "Token is invalid or expired",
                    status_code=401,
                )
                await self.close(code=4001)
                return
            self.user = user

            # Initialize Gemini model (create instance per connection)
            self.gemini_model = GeminiModel()
            self.groups_joined = set()

            await self.send_json(
                {
                    "response_type": WebsocketResponseType.SCHEMA_COMMUNICATION,
                    "details": {
                        "request_schema": request_schema,
                        "response_schema": response_schema,
                    },
                }
            )

        except Exception as e:
            logger.error(
                f"Unexpected error during connection, try again: {e}", exc_info=True
            )
            self.close(code=4002)

    async def disconnect(self, code):
        """Handle WebSocket disconnection."""
        for group in self.groups_joined:
            try:
                await self.channel_layer.group_discard(group, self.channel_name)
            except Exception as e:
                logger.warning(f"Error leaving group {group}: {e}")
        logger.info(f"WebSocket disconnected. Code: {code}")

    async def receive(self, text_data=None, bytes_data=None):
        """Handle incoming WebSocket messages."""
        try:
            text_data_json = json.loads(text_data)
            data = await validate_request_data(self, text_data_json)
            if not data:
                return

            thread_id = uuid.UUID(data["thread_id"])
            content = data["content"]

            thread = await get_user_thread_by_id(thread_id, self.user)
            if not thread:
                await send_error_message(
                    self,
                    "Provided Thread ID is Invalid. Please Provide a valid ID",
                    "Thread not found with this thread_id",
                    400,
                )
                return

            group_name = f"thread_{thread_id}"

            if group_name not in self.groups_joined:
                await self.channel_layer.group_add(group_name, self.channel_name)
                self.groups_joined.add(group_name)

            # Echo user message
            user_message = await create_message(
                thread_id=thread_id, content=content, role=RoleTypeEnum.USER
            )
            await self.channel_layer.group_send(
                group=group_name,
                message={
                    "type": "chat.message",
                    "message": {
                        "response_type": WebsocketResponseType.MESSAGE_CREATED_RESPONSE,
                        "details": {
                            "message_id": str(user_message.id),
                            "thread_id": str(user_message.thread_id),
                            "content": user_message.content,
                            "role": user_message.role,
                        },
                    },
                },
            )

            base_message_content_response = {
                "response_type": WebsocketResponseType.RESPONSE_MESSAGE.value,
                "data": {},
            }

            assistant_message_id_str = ""
            full_message_content = ""

            try:
                start_time = datetime.now()
                logger.info(
                    f"Triggred llm service for thread {thread_id} with message {content}"
                )
                # Get streaming response from Gemini
                llm_resposne = self.gemini_model.invoke_stream(message=content)

                # Stream AI response chunk by chunk
                async for chunk in llm_resposne:
                    if not assistant_message_id_str:
                        assistant_message = await create_message(
                            thread_id=thread_id,
                            content=full_message_content,
                            role=RoleTypeEnum.ASSISTANT,
                        )
                        assistant_message_id_str = str(assistant_message.id)

                    full_message_content += chunk

                    current_message_response = copy.deepcopy(
                        base_message_content_response
                    )

                    current_message_response["data"] = {
                        "thread_id": str(thread_id),
                        "message_id": assistant_message_id_str,
                        "new_content": chunk,
                        "is_finished": False,
                    }
                    await self.channel_layer.group_send(
                        group=group_name,
                        message={
                            "type": "chat.message",
                            "message": current_message_response,
                        },
                    )

                # Send signal that streaming is complete
                last_message = copy.deepcopy(base_message_content_response)
                last_message["data"] = {
                    "thread_id": str(thread_id),
                    "message_id": assistant_message_id_str,
                    "new_content": "",
                    "is_finished": True,
                }
                await self.channel_layer.group_send(
                    group=group_name,
                    message={"type": "chat.message", "message": last_message},
                )

            except Exception as e:
                logger.error(f"Error generating LLM response: {e}", exc_info=True)
                await send_error_message(
                    self,
                    "AI service error",
                    "Failed to generate response. Please try again.",
                    503,
                )

            finally:
                if assistant_message_id_str and full_message_content:
                    await update_message(
                        message_id=assistant_message_id_str,
                        content=full_message_content,
                    )

                end_time = datetime.now()
                logger.info(
                    f"LLM response completed, total execution time is {(start_time - end_time).total_seconds()} seconds."
                )

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON received {e}", exc_info=True)
            await send_error_message(self, "Invalid JSON format", str(e), 400)

        except Exception as e:
            logger.error(f"Error in receive: {e}", exc_info=True)
            await send_error_message(
                self,
                "Internal server error",
                f"An unexpected error occurred while processing your message {str(e)}",
                500,
            )

    async def chat_message(self, event):
        """Handle messages sent to the group."""
        message = event["message"]
        await self.send_json(message)
