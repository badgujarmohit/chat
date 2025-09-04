# Troubleshooting "Failed to load friend requests"

## Issue
Getting "Failed to load friend requests" error when accessing the requests page.

## Debugging Steps

### 1. Check if Django Server is Running
Make sure the Django backend is running:
```bash
cd chatapp_backend
python manage.py runserver
```

### 2. Check Authentication Status
The requests page now includes debug components to help troubleshoot:

- **DebugAuth Component**: Shows local user state and tests backend authentication
- **SimpleRequestTest Component**: Tests the friend requests API directly

### 3. Test the API Manually

#### Test CSRF Token:
```bash
curl -X GET http://localhost:8000/api/chat/csrf/ -c cookies.txt
```

#### Test Authentication:
```bash
curl -X GET http://localhost:8000/api/chat/test-auth/ -b cookies.txt
```

#### Test Friend Requests:
```bash
curl -X GET http://localhost:8000/api/chat/friend-requests/ -b cookies.txt
```

### 4. Common Issues and Solutions

#### Issue: 401 Unauthorized
**Cause**: User not properly authenticated
**Solution**: 
- Log out and log back in
- Check if session cookies are being sent
- Verify CSRF token is working

#### Issue: 403 Forbidden
**Cause**: Permission denied
**Solution**: 
- Check user permissions in Django admin
- Verify authentication middleware is working

#### Issue: 500 Internal Server Error
**Cause**: Server-side error
**Solution**: 
- Check Django logs in terminal
- Look for database migration issues
- Check model relationships

### 5. Enhanced Error Logging

The RequestPage now includes detailed error logging. Check the browser console for:
- Network errors
- Authentication issues
- API response details

### 6. Manual Testing Steps

1. **Register a new user**
2. **Login successfully** 
3. **Check the debug components** on the requests page
4. **Look at browser network tab** to see actual API calls
5. **Check Django terminal** for any error messages

### 7. Reset Authentication

If authentication seems broken:
```bash
# Clear browser cookies and localStorage
# Then restart both servers
cd chatapp_backend
python manage.py runserver

# In another terminal
cd chatapp-frontend  
npm start
```

### 8. Database Check

Verify the database has the correct tables:
```bash
cd chatapp_backend
python manage.py shell
```

```python
from chat.models import User, FriendRequest
print(User.objects.all())
print(FriendRequest.objects.all())
```

## Expected Behavior

When working correctly:
1. Debug components should show authenticated user
2. Friend requests API should return empty array `[]` if no requests
3. No 401/403 errors in browser console
4. Django terminal should show successful API calls

## Next Steps

1. Visit the requests page: http://localhost:3000/requests
2. Check both debug components
3. Look at browser console and network tab
4. Report specific error messages from the debug output
