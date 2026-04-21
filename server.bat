@echo off
title Grok2API Server
cd /d D:\grok2api
echo Starting Grok2API backend...
echo.
D:\Python\Scripts\uv.exe run granian --interface asgi --host 0.0.0.0 --port 9000 --workers 1 app.main:app
echo.
echo [!] Server stopped or failed to start.
pause
