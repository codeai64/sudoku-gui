[app]
# (str) Title of your application
title = Sudoku GUI

# (str) Package name
package.name = sudoku_gui

# (str) Package domain (unique identifier reverse domain notation)
package.domain = org.sudokugui

# (str) Source code where the main.py is located
source.dir = .

# (list) Source file patterns to include (comma-separated)
source.include_exts = py,kv

# (list) Application requirements
requirements = python3,kivy,cython

# (str) The main .py file to use as the entry point
# buildozer already uses main.py by default

# (str) Supported orientation (portrait, landscape or sensor)
orientation = portrait

# (str) Android API level
android.api = 33
android.minapi = 21
android.sdk = 33

# (str) Android NDK version to use (recommended for buildozer 1.4+)
android.ndk = 25b

# (str) Application versioning
version = 0.1

# (bool) Include source code in the final APK
# If you want a smaller APK set to False, but keep it True for debugging.
android.add_src = False

[buildozer]
# (str) Path to buildozer package cache
build_dir = .buildozer

# (bool) Use a built-in p4a source if available
p4a.source_dir = .buildozer/android/platform/python-for-android
