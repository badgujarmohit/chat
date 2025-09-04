# Fix WebSocket Connection Issues

## Problem
WebSocket connection to 'ws://localhost:8000/ws/chat/' is failing.

## Root Cause
Django Channels requires **Redis server** to be running for WebSocket support, but Redis is likely not installed or running.

## Solution Options

### Option 1: Install and Run Redis (Recommended)

#### On Windows (using Docker - Easiest):
```bash
# Install Docker Desktop first, then run:
docker run -d -p 6379:6379 redis:alpine
```

#### On Windows (using WSL):
```bash
# In WSL terminal:
sudo apt update
sudo apt install redis-server
redis-server
```

#### On Windows (using Chocolatey):
```bash
# Install Chocolatey first, then:
choco install redis-64
redis-server
```

### Option 2: Use In-Memory Channel Layer (Quick Fix)

If you can't install Redis, modify Django settings to use in-memory channels (loses messages on server restart):

**Edit `chatapp_backend/chatapp_backend/settings.py`:**

Replace the CHANNEL_LAYERS section with:
```python
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
}
```

## Testing the Fix

### 1. Start Redis (if using Option 1):
```bash
# Docker method:
docker run -d -p 6379:6379 redis:alpine

# Or if installed locally:
redis-server
```

### 2. Start Django with ASGI:
```bash
cd chatapp_backend
# Use this instead of normal runserver for WebSocket support:
python -m uvicorn chatapp_backend.asgi:application --host 0.0.0.0 --port 8000 --reload
```

**OR** for development, Django's runserver should work:
```bash
cd chatapp_backend
python manage.py runserver
```

### 3. Test WebSocket Connection:
1. Login to the app
2. Go to main page
3. Check browser console - should see "WebSocket connected"
4. Try sending a message (need 2 users who are friends)

## Verifying Redis is Running

Test if Redis is accessible:
```bash
# Test Redis connection
redis-cli ping
# Should return "PONG"
```

## Expected Result

After fixing Redis:
- No more WebSocket connection errors
- Console should show "WebSocket connected"
- Real-time messaging should work between friends

## If Still Having Issues

1. **Check Django terminal** for any WebSocket-related errors
2. **Verify Redis is running** on port 6379
3. **Check firewall** isn't blocking port 6379
4. **Try the in-memory option** as a temporary workaround

## Alternative: Disable WebSocket Temporarily

If you want to test other features without WebSocket, you can comment out the WebSocket connection in `MainPage.js`:

```javascript
// Temporarily disable WebSocket
// connectWebSocket();
```

But real-time messaging won't work without WebSocket + Redis.
