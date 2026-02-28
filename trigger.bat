@echo off
REM Visa Bulletin Monitor - Manual Trigger Script (Windows)
REM Triggers the Lambda function for testing

echo ============================================
echo Visa Bulletin Monitor - Manual Trigger
echo ============================================
echo.

REM Get the API endpoint from Terraform
FOR /F "tokens=*" %%i IN ('terraform output -raw api_endpoint 2^>nul') DO SET API_ENDPOINT=%%i

if "%API_ENDPOINT%"=="" (
    echo [91m❌ Error: Could not get API endpoint from Terraform[0m
    echo    Make sure you've run 'terraform apply' first
    pause
    exit /b 1
)

echo [94m🔗 API Endpoint: %API_ENDPOINT%[0m
echo.
echo Triggering Lambda function...
echo.

REM Trigger the Lambda via API Gateway
curl -s "%API_ENDPOINT%"

echo.
echo.
echo [92m✅ Success! Lambda triggered.[0m
echo.
echo [93m📧 Check your email for notification![0m
echo [93m📊 View logs: aws logs tail /aws/lambda/Visa-Bulletin-Monitor --since 5m[0m
echo.
echo ============================================
echo.

pause
