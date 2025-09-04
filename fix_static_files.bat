@echo off
echo Collecting Django static files...
cd /d "%~dp0chatapp_backend"
python manage.py collectstatic --noinput
echo Static files collection complete!
pause
