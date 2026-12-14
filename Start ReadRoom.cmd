@echo off
rem Double-click to start ReadRoom. Keep this window open while you use the site.
cd /d "%~dp0"
start "" http://127.0.0.1:5178
npm run dev -- --host 127.0.0.1 --port 5178
