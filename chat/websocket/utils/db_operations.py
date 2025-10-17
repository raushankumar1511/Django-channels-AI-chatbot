from uuid import UUID

from channels.db import database_sync_to_async

from chat.models import Message, Thread


@database_sync_to_async
def create_message(thread_id: UUID, content: str, role: str) -> Message:
    """
    Create a new message in the database and return the instance.
    """
    thread = Thread.objects.get(id=thread_id)
    message = Message.objects.create(thread=thread, content=content, role=role)
    return message


@database_sync_to_async
def update_message(message_id: UUID, content: str):
    Message.objects.filter(id=message_id).update(content=content)


@database_sync_to_async
def get_user_thread_by_id(thread_id: UUID, user):
    return Thread.objects.filter(id=thread_id, user_id=user).first()
