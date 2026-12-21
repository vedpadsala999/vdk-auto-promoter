@echo off
title VDK Devlopers - Daily Auto Promoter
cd /d "%~dp0"
echo Syncing apps from Google Play Store...
python sync_apps.py
echo Generating website, RSS feed, and daily promo pack...
python promote.py
echo Done! Check site\index.html and output\today_posts.md
pause
