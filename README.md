# Sudoku GUI

## Entorno recomendado

Selecciona el intérprete Python del entorno virtual del proyecto:

- `/home/gabriel/proyectos/sudoku-gui/.venv/bin/python`

Si no tienes el entorno virtual activado, ejecuta:

```bash
cd /home/gabriel/proyectos/sudoku-gui
source .venv/bin/activate
```

## Dependencias del sistema para Linux

En Ubuntu/Debian es importante tener instalados los paquetes de desarrollo que permiten compilar Python y las dependencias de Buildozer/p4a, especialmente OpenSSL para que `pip` pueda usar HTTPS.

Instala estos paquetes antes de ejecutar Buildozer:

```bash
sudo apt-get update
sudo apt-get install -y \
    build-essential pkg-config \
    libssl-dev libffi-dev \
    zlib1g-dev libbz2-dev \
    libsqlite3-dev libreadline-dev \
    libncurses-dev libncursesw5-dev \
    git
```

Si faltan estos paquetes, Buildozer puede fallar con errores como:

- `ssl support is missing`
- `pip is configured with locations that require TLS/SSL`
- `Could not find a version that satisfies the requirement setuptools`
- `autoreconf: not found`

## Ejecutar en escritorio (Tkinter)

```bash
cd /home/gabriel/proyectos/sudoku-gui
python3 -m sudoku_core.cli
```

O con el virtualenv:

```bash
cd /home/gabriel/proyectos/sudoku-gui
.venv/bin/python3 -m sudoku_core.cli
```

## Ejecutar la app Kivy localmente

```bash
cd /home/gabriel/proyectos/sudoku-gui
.venv/bin/python3 -m sudoku_gui.kivy_app
```

## Empaquetar para Android con Buildozer

1. Instala Buildozer en el entorno virtual:

```bash
cd /home/gabriel/proyectos/sudoku-gui
.venv/bin/python3 -m pip install buildozer
```

2. Compila la APK:

```bash
cd /home/gabriel/proyectos/sudoku-gui
.venv/bin/buildozer android debug
```

3. Conecta el celular con depuración USB activada.

4. Instala y ejecuta en el dispositivo:

```bash
cd /home/gabriel/proyectos/sudoku-gui
.venv/bin/buildozer android debug deploy run
```

## Notas

- El archivo `buildozer.spec` ya está configurado con `python3` y `kivy`.
- Si falta `kivy`, Buildozer descargará e instalará la dependencia durante la compilación.
- Para usar Cython en la compilación Android, `cython` ya está incluido en `requirements`.
- Buildozer también requiere `git` para descargar paquetes. Instala `git` con `sudo apt-get install git` si aún no lo tienes.
- En caso de errores, revisa que `adb` esté instalado y que el celular esté autorizado.
