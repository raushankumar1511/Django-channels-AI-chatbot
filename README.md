# Django Channels AI Chatbot

A real-time AI-powered chatbot built with Django Channels and Google Gemini. Users authenticate via Google OAuth 2.0, create conversation threads, and chat with an AI assistant that streams responses over WebSockets.

## Tech Stack

- **Backend**: Django 5.2, Django REST Framework, Daphne (ASGI)
- **Real-time**: Django Channels, Redis (channel layer)
- **AI**: Google Gemini 2.0 Flash (streaming)
- **Auth**: Google OAuth 2.0, JWT (SimpleJWT with blacklisting)
- **Database**: PostgreSQL

## Project Structure

```text
django_channels/        # Project configuration (settings, ASGI, URLs)
users/                  # Google OAuth login, JWT auth, user profiles
chat/                   # Thread & message models, REST APIs
  websocket/            # ChatConsumer, JWT middleware, routing
common/                 # Base model (UUID + timestamps), enums, pagination
llm_server/             # Gemini API service (async streaming)
```

## Setup

### Prerequisites

- Python 3.8+
- PostgreSQL
- Redis

### Installation

```bash
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root:

```env
POSTGRES_USER=your_db_user
POSTGRES_PASSWORD=your_db_password
POSTGRES_PORT=5432
POSTGRES_NAME=chat_db
POSTGRES_HOST=localhost

GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret

GEMINI_API_KEY=your_gemini_api_key

ACCESS_TOKEN_LIFETIME=30        # minutes
REFRESH_TOKEN_LIFETIME=7        # days
```

### Run

```bash
python manage.py migrate
python manage.py runserver       # or: daphne django_channels.asgi:application
```

## API Endpoints

### Authentication

| Method | Endpoint             | Description                          |
| ------ | -------------------- | ------------------------------------ |
| GET    | `/login/`            | Redirect to Google OAuth             |
| GET    | `/auth/callback/`    | OAuth callback, returns JWT + user   |
| POST   | `/logout/`           | Blacklist refresh token              |
| POST   | `/refresh/token/`    | Refresh access token                 |
| GET    | `/users/me/`         | Get current user profile             |

### Chat Threads

| Method | Endpoint                  | Description                     |
| ------ | ------------------------- | ------------------------------- |
| GET    | `/threads/`               | List user's threads (paginated) |
| POST   | `/threads/`               | Create a new thread             |
| PATCH  | `/threads/{id}/`          | Update thread title             |
| DELETE | `/threads/{id}/`          | Delete thread                   |
| GET    | `/threads/{id}/messages/` | Get thread messages (paginated) |

All chat endpoints require a JWT `Authorization: Bearer <token>` header.

## WebSocket API

### Connect

```text
ws://localhost:8000/ws/chat/?token=<jwt_access_token>
```

### Send a message

```json
{
  "thread_id": "<uuid>",
  "content": "Hello, what is 2+2?"
}
```

### Response types

**User message confirmation** (`MESSAGE_CREATED_RESPONSE`):

```json
{
  "response_type": "MESSAGE_CREATED_RESPONSE",
  "details": {
    "message_id": "<uuid>",
    "thread_id": "<uuid>",
    "content": "Hello, what is 2+2?",
    "role": "User"
  }
}
```

**AI response stream** (`RESPONSE_MESSAGE`):

```json
{
  "response_type": "RESPONSE_MESSAGE",
  "data": {
    "thread_id": "<uuid>",
    "message_id": "<uuid>",
    "new_content": "The answer is 4.",
    "is_finished": false
  }
}
```

When `is_finished` is `true`, the stream is complete.

## Architecture

```text
Client ─── REST API ──── Django Views ──── PostgreSQL
  │
  └─── WebSocket ──── JWTAuthMiddleware ──── ChatConsumer
                                                │
                                          Redis Channel Layer
                                                │
                                          Gemini API (streaming)
```

1. User authenticates via Google OAuth and receives JWT tokens
2. Client creates a thread via REST API
3. Client connects to WebSocket with JWT token
4. Messages are sent over WebSocket; AI responses stream back in real-time
5. All messages are persisted to PostgreSQL
