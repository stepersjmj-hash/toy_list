@echo off
chcp 65001 >nul
title 우리 동네 보드
cd /d "%~dp0"

rem 8765 포트가 쓰이고 있으면: 새 서버(/keys.json 이 있음)면 브라우저만 열고, 예전 서버면 알려 준다
netstat -ano | findstr /c:"127.0.0.1:8765 " | findstr LISTENING >nul
if errorlevel 1 goto run
set CODE=
for /f %%c in ('curl -s -o nul -w "%%{http_code}" http://localhost:8765/keys.json') do set CODE=%%c
if "%CODE%"=="200" (
  echo 이미 실행 중입니다. 브라우저만 엽니다.
  start "" http://localhost:8765
  timeout /t 3 >nul
  exit /b
)
echo 8765 포트에 예전 서버가 떠 있습니다. 그 서버를 띄운 창을 닫은 뒤 다시 실행해 주세요.
pause
exit /b

:run
echo 우리 동네 보드를 시작합니다. 이 창을 닫으면 서버가 꺼집니다.
start "" /b cmd /c "timeout /t 2 >nul & start http://localhost:8765"

where mjkey >nul 2>nul
if errorlevel 1 (
  echo mjkey 가 없어 키 없이 실행합니다 ^(예시 데이터^).
  python server.py
) else (
  mjkey run -- python server.py
)
pause
