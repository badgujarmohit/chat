@echo off
echo Restarting Django server with WebSocket fix...
echo.
echo IMPORTANT: Press Ctrl+C to stop current Django server first!
echo Then press any key to start with WebSocket support...
pause
echo.
cd chatapp_backend
echo Starting Django server...
python manage.py runserver
pause
