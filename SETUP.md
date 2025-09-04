# Quick Setup Guide

## Prerequisites

1. **Python 3.8+** installed
2. **Node.js 14+** installed
3. **Redis** server (for WebSocket support)

## Quick Start

### Option 1: Using Batch Files (Windows)
1. **Start Redis**: Install and run Redis server
2. **Start Backend**: Double-click `start_backend.bat`
3. **Start Frontend**: Double-click `start_frontend.bat`
4. **Open Browser**: Go to `http://localhost:3000`

### Option 2: Manual Start

1. **Start Redis Server**:
   ```bash
   # Using Docker (recommended)
   docker run -d -p 6379:6379 redis:alpine
   
   # Or if Redis is installed locally
   redis-server
   ```

2. **Start Django Backend**:
   ```bash
   cd chatapp_backend
   python manage.py runserver
   ```

3. **Start React Frontend** (in new terminal):
   ```bash
   cd chatapp-frontend
   npm start
   ```

4. **Access Application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - WebSocket: ws://localhost:8000/ws/chat/

## Testing the Application

1. **Register Two Users**:
   - Open two browser windows/tabs
   - Register different users in each

2. **Send Friend Request**:
   - In first user's account, add second user by email
   - Go to "Friend Requests" page in second user's account
   - Accept the friend request

3. **Start Chatting**:
   - Return to main page in both accounts
   - Select the friend and start messaging
   - Messages should appear in real-time in both windows

## Troubleshooting

### Common Issues:

1. **CORS Errors**: Make sure both servers are running on correct ports
2. **WebSocket Connection Failed**: Ensure Redis server is running
3. **Migration Errors**: Run `python manage.py migrate` in backend directory
4. **npm install fails**: Delete `node_modules` and `package-lock.json`, then reinstall

### Port Configuration:
- Backend: http://localhost:8000
- Frontend: http://localhost:3000
- Redis: localhost:6379
- WebSocket: ws://localhost:8000/ws/chat/

## Database

The application uses SQLite by default. The database file `db.sqlite3` will be created in the `chatapp_backend` directory after running migrations.

## File Structure

```
chatapp/
├── chatapp_backend/          # Django backend
├── chatapp-frontend/         # React frontend
├── start_backend.bat         # Windows batch file to start backend
├── start_frontend.bat        # Windows batch file to start frontend
├── README.md                 # Detailed documentation
└── SETUP.md                 # This file
```
