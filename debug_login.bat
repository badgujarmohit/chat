@echo off
echo Testing Django login functionality...
cd /d "%~dp0chatapp_backend"

echo.
echo Creating a test user (if not exists)...
python manage.py shell -c "
from chat.models import User
try:
    user = User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123',
        first_name='Test',
        last_name='User'
    )
    print('✅ Test user created successfully')
except Exception as e:
    print(f'ℹ️ Test user might already exist: {e}')

# Test authentication
from django.contrib.auth import authenticate
user = authenticate(username='test@example.com', password='testpass123')
if user:
    print('✅ Authentication working - user found')
    print(f'User: {user.username} ({user.email})')
else:
    print('❌ Authentication failed')

# Check if user exists
try:
    user = User.objects.get(email='test@example.com')
    print(f'✅ User exists in database: {user.username}')
except User.DoesNotExist:
    print('❌ User not found in database')
"

echo.
echo Debug complete! Now test login at: http://localhost:8000/api/chat/login/
echo Use credentials: test@example.com / testpass123
pause


