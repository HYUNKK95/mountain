#!/usr/bin/env bash
# 로컬 개발 실행 스크립트.
# 사용: ./scripts/run_dev.sh [backend|frontend|seed|all]
set -euo pipefail

cd "$(dirname "$0")/.."

cmd="${1:-all}"

run_backend() {
  echo "[backend] FastAPI on 127.0.0.1:8000"
  uvicorn wuxia_engine.main:app --host 127.0.0.1 --port 8000 --reload
}

run_seed() {
  echo "[seed] 시드 데이터 로드"
  python -m wuxia_engine.seed.loader
}

run_frontend() {
  echo "[frontend] Vite on 5173"
  ( cd web && npm install && npm run dev )
}

case "$cmd" in
  backend) run_backend ;;
  seed) run_seed ;;
  frontend) run_frontend ;;
  all)
    run_seed
    run_backend &
    BACK_PID=$!
    trap "kill $BACK_PID 2>/dev/null" EXIT
    run_frontend
    ;;
  *)
    echo "사용: $0 {backend|frontend|seed|all}" >&2
    exit 1
    ;;
esac
