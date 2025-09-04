@echo off
echo Installing daphne and starting Django backend server with WebSocket support...
cd /d "%~dp0chatapp_backend"
pip install daphne
python -m daphne -b 0.0.0.0 -p 8000 chatapp_backend.asgi:application
pause
