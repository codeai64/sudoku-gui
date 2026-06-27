#!/usr/bin/env bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PY="$PROJECT_DIR/.venv/bin/python"

if [[ ! -x "$VENV_PY" ]]; then
  echo "No se encontró el intérprete virtual en $VENV_PY"
  exit 1
fi

cd "$PROJECT_DIR"
"$VENV_PY" -m sudoku_core.cli
