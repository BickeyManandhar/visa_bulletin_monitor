@echo off
REM Visa Bulletin Monitor - Build Script (Windows)

echo ============================================
echo Building Visa Bulletin Monitor
echo ============================================
echo.

REM Clean up
echo Cleaning up old builds...
if exist lambda_function.zip del lambda_function.zip
if exist lambda_layer.zip del lambda_layer.zip
if exist python rmdir /s /q python

REM Build Lambda Layer
echo.
echo Building Lambda Layer...
mkdir python
python -m pip install -r requirements.txt --target python --upgrade --no-user --no-warn-script-location
powershell Compress-Archive -Path python -DestinationPath lambda_layer.zip -Force
rmdir /s /q python
echo [92m√ Lambda Layer created: lambda_layer.zip[0m

REM Build Lambda Function
echo.
echo Building Lambda Function...
powershell Compress-Archive -Path lambda_function.py -DestinationPath lambda_function.zip -Force
echo [92m√ Lambda Function created: lambda_function.zip[0m

echo.
echo ============================================
echo Build completed successfully!
echo ============================================
echo.
echo Next steps:
echo   1. terraform init
echo   2. terraform apply
echo.

pause