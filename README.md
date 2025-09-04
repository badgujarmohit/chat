# Chat Application

A real-time chat application built with Django Channels and React.

## Features

- **User Registration and Authentication**: Secure user registration and login system
- **Friend Request System**: Send and manage friend requests via email
- **Real-time Chat**: Live messaging between friends using WebSockets
- **Online Status**: See when friends are online
- **Message History**: Persistent chat history stored in database

## Pages

1. **Registration Page**: User registration with email verification
2. **Login Page**: User authentication with error handling
3. **Main Page**: Chat interface with friend list and messaging
4. **Request Page**: Manage incoming friend requests

## Project Structure

```
chatapp/
├── chatapp_backend/          # Django backend
│   ├── chat/                 # Main chat app
│   │   ├── models.py         # User, Message, FriendRequest models
│   │   ├── views.py          # API endpoints
│   │   ├── consumers.py      # WebSocket consumer
│   │   ├── serializers.py    # DRF serializers
│   │   └── routing.py        # WebSocket routing
│   └── chatapp_backend/      # Django settings
└── chatapp-frontend/         # React frontend
    └── src/
        ├── components/       # React components
        ├── context/          # Auth context
        └── api.js           # API client
```

## Setup Instructions

### Backend Setup (Django)

1. Navigate to backend directory:
   ```bash
   cd chatapp_backend
   ```

2. Install dependencies (already done):
   ```bash
   pip install django djangorestframework channels channels-redis django-cors-headers
   ```

3. Run migrations (already done):
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. Start Redis server (required for Channels):
   ```bash
   # On Windows with Docker:
   docker run -d -p 6379:6379 redis:alpine
   
   # Or install Redis and run:
   redis-server
   ```

5. Start Django development server:
   ```bash
   python manage.py runserver
   ```

### Frontend Setup (React)

1. Navigate to frontend directory:
   ```bash
   cd chatapp-frontend
   ```

2. Install dependencies (already done):
   ```bash
   npm install
   ```

3. Start React development server:
   ```bash
   npm start
   ```

## Usage

1. **Register**: Create a new account at `/register`
2. **Login**: Sign in at `/login`
3. **Add Friends**: Send friend requests by email on the main page
4. **Accept Requests**: Manage friend requests on `/requests`
5. **Chat**: Select a friend and start messaging in real-time

## API Endpoints

- `POST /api/chat/register/` - User registration
- `POST /api/chat/login/` - User login
- `POST /api/chat/logout/` - User logout
- `POST /api/chat/friend-request/` - Send friend request
- `GET /api/chat/friend-requests/` - Get pending requests
- `POST /api/chat/friend-request/{id}/respond/` - Accept/reject request
- `GET /api/chat/friends/` - Get friend list
- `GET /api/chat/messages/{friend_id}/` - Get chat history

## WebSocket Connection

- WebSocket URL: `ws://localhost:8000/ws/chat/`
- Requires authentication
- Handles real-time messaging between friends

## Technologies Used

- **Backend**: Django, Django Channels, Django REST Framework
- **Frontend**: React, React Router, Axios
- **Database**: SQLite (can be changed to PostgreSQL/MySQL)
- **WebSocket**: Django Channels with Redis
- **Authentication**: Django session authentication

## Security Features

- Email-based user authentication
- Friend request system prevents spam
- CORS protection configured
- WebSocket authentication required
- Input validation and sanitization

## Development Notes

- Users must be friends to send messages
- Friend requests are email-based
- Real-time updates for online status
- Responsive design for mobile devices
- Error handling and user feedback
