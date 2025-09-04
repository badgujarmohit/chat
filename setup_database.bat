@echo off
echo Setting up Django database...
cd /d "%~dp0chatapp_backend"

echo.
echo Step 1: Making migrations...
python manage.py makemigrations

echo.
echo Step 2: Applying migrations...
python manage.py migrate

echo.
echo Step 3: Creating superuser (optional)...
echo You can create an admin user to access /admin/
set /p create_superuser="Do you want to create a superuser? (y/n): "
if /i "%create_superuser%"=="y" (
    python manage.py createsuperuser
)

echo.
echo Database setup complete!
echo You can now start the server with start_backend.bat
pause
