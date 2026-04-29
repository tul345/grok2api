@echo off
echo Starting FlareSolverr...
docker run -d ^
  --name=flaresolverr ^
  -p 8191:8191 ^
  -e LOG_LEVEL=info ^
  --restart unless-stopped ^
  ghcr.io/flaresolverr/flaresolverr:latest

echo.
echo FlareSolverr started on http://localhost:8191
echo.
pause
