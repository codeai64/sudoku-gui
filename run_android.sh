#!/usr/bin/env bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PY="$PROJECT_DIR/.venv/bin/python"
export VIRTUAL_ENV="$PROJECT_DIR/.venv"
export PATH="$PROJECT_DIR/.venv/bin:$PATH"
VENV_BUILD="$PROJECT_DIR/.venv/bin/buildozer"

if [[ ! -x "$VENV_PY" ]]; then
  echo "No se encontró el intérprete virtual en $VENV_PY"
  echo "Asegúrate de crear un entorno virtual y activar el proyecto." 
  exit 1
fi

if [[ ! -x "$VENV_BUILD" ]]; then
  echo "Buildozer no está instalado en el entorno virtual. Instalando ahora..."
  PIP_ARGS=('--disable-pip-version-check' '--no-python-version-warning')
  "$VENV_PY" -m pip install "${PIP_ARGS[@]}" buildozer
fi

if ! command -v git >/dev/null 2>&1; then
  echo "Error: git no está instalado. Buildozer lo necesita para descargar dependencias."
  echo "Instálalo con: sudo apt-get install git"
  exit 1
fi

if ! command -v cython >/dev/null 2>&1; then
  echo "No se encontró el ejecutable cython. Instalando Cython en el virtualenv..."
  PIP_ARGS=('--disable-pip-version-check' '--no-python-version-warning')
  "$VENV_PY" -m pip install "${PIP_ARGS[@]}" cython
fi

cd "$PROJECT_DIR"

export PYTHONNOUSERSITE=0
export PIP_NO_USER=1
export PIP_CONFIG_FILE=/dev/null
export PIP_DISABLE_PIP_VERSION_CHECK=1

echo "Generando APK de Android..."
PIP_NO_USER=1 PYTHONNOUSERSITE=0 PIP_CONFIG_FILE=/dev/null "$VENV_BUILD" android debug

echo "Instalando APK en dispositivo conectado..."
"$VENV_BUILD" android debug deploy run
