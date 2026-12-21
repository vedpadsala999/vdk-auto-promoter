@echo off
title VDK Devlopers - Push to GitHub
cd /d "%~dp0"
echo.
echo === VDK Auto Promoter: 1-Click GitHub Setup ===
echo.
set /p REPO_URL=Apna GitHub Repo URL paste karo (e.g. https://github.com/username/vdk-auto-promoter.git): 
if "%REPO_URL%"=="" (
  echo URL empty hai. Cancel kar rahe hain.
  pause
  exit /b 1
)
git remote remove origin >nul 2>&1
git remote add origin "%REPO_URL%"
git branch -M main
git add -A
git commit -m "chore: initial VDK auto-promoter setup" >nul 2>&1
git push -u origin main
echo.
echo Done! Ab GitHub Repo -> Settings -> Pages me Source: GitHub Actions select karo.
pause
