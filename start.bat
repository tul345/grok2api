@echo off
title Grok2API Launcher

echo Starting backend...
start "Grok2API Server" D:\grok2api\server.bat

echo Waiting for server to be ready...
timeout /t 5 /nobreak >nul

echo Opening WebUI...
start http://localhost:9000/webui/login

exit
