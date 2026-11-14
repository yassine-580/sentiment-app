@echo off
setlocal
set "APP_DIR=%~dp0"
"%APP_DIR%python\python.exe" -m sentiment_app.cli %*
exit /b %ERRORLEVEL%
