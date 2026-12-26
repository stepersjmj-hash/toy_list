#!/bin/bash
# 우리 동네 보드 — macOS 바로실행 (Finder 에서 더블클릭)
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
printf '\033]0;우리 동네 보드\007'

PORT="${PORT:-8765}"
URL="http://localhost:$PORT"

# 포트가 쓰이고 있으면: 새 서버(/keys.json 이 있음)면 브라우저만 열고, 예전 서버면 알려 준다
if lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  CODE=$(curl -s -o /dev/null -m 3 -w '%{http_code}' "$URL/keys.json")
  if [ "$CODE" = "200" ]; then
    echo "이미 실행 중입니다. 브라우저만 엽니다."
    open "$URL"
    sleep 2
    exit 0
  fi
  echo "$PORT 포트를 다른 프로그램(또는 예전 서버)이 쓰고 있습니다. 그 창을 닫은 뒤 다시 실행해 주세요."
  read -r -p "엔터를 누르면 닫힙니다."
  exit 1
fi

PY=python3
command -v python3 >/dev/null 2>&1 || PY=python
if ! command -v "$PY" >/dev/null 2>&1; then
  echo "python3 가 없습니다. 먼저 설치해 주세요 (예: brew install python)."
  read -r -p "엔터를 누르면 닫힙니다."
  exit 1
fi

echo "우리 동네 보드를 시작합니다. 이 창을 닫으면 서버가 꺼집니다."
# 서버가 뜰 때까지(최대 15초) 기다렸다가 브라우저를 연다
(for _ in $(seq 30); do
   curl -s -o /dev/null -m 1 "$URL/keys.json" && { open "$URL"; break; }
   sleep 0.5
 done) &

if command -v mjkey >/dev/null 2>&1; then
  START=$SECONDS
  mjkey run -- "$PY" server.py
  # mjkey 가 바로 실패하면(이 Mac 의 keys 저장소에 키가 없을 때 등) 키 없이 띄운다
  if [ $? -ne 0 ] && [ $((SECONDS - START)) -lt 5 ]; then
    echo
    echo "mjkey 로 키를 넣지 못해 키 없이 실행합니다 (예시 데이터). 위 안내를 확인해 주세요."
    "$PY" server.py
  fi
else
  echo "mjkey 가 없어 키 없이 실행합니다 (예시 데이터)."
  "$PY" server.py
fi
read -r -p "서버가 꺼졌습니다. 엔터를 누르면 닫힙니다."
