@echo off
title VDK Devlopers - Push to GitHub
cd /d "%~dp0"
echo.
echo === VDK Auto Promoter: 1-Click GitHub Push ===
echo Repo: https://github.com/vedpadsala999/vdk-auto-promoter.git
echo.
git push -u origin main
if errorlevel 1 (
  echo.
  echo [!] Push fail hua. Check karo ki aapne GitHub login popup complete kiya hai.
  pause
  exit /b 1
)
echo.
echo Done! Saari files GitHub par upload ho gayi hain.
echo Ab bas ye 1 click karo:
echo   1. Kholo: https://github.com/vedpadsala999/vdk-auto-promoter/settings/pages
echo   2. Source me "GitHub Actions" select karo.
echo.
echo Live Website: https://vedpadsala999.github.io/vdk-auto-promoter/
echo Live RSS Feed: https://vedpadsala999.github.io/vdk-auto-promoter/feed.xml
echo.
pause
