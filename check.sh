#!/bin/sh
# Todo lo que tiene que pasar antes de publicar: ./check.sh
set -eu
cd "$(dirname "$0")"

for python in 3.12 3.14; do
    echo "== Python $python"
    uv run --locked --isolated --python "$python" sh -c '
        ruff check . && ruff format --check . && mypy &&
        pytest -q --cov --cov-fail-under=90
    '
done

echo "== Página"
cd web
npm ci --no-audit --no-fund
npm run lint
npm test
npm run build
echo "Todo bien"
