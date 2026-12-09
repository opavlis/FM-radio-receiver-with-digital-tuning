import os
import sys
import time

# Podstrčení MicroPython funkcí pro time, které velký Python na Windows nezná
time.ticks_ms = lambda: 0
time.ticks_diff = lambda a, b: 0

# Cesta o složku výš (..) a přímo do složky Libraries
sys.path.insert(0, os.path.abspath('../Libraries'))

project = 'FM Radio'
copyright = '2026'
author = 'Tonda'

extensions = [
    'sphinx.ext.autodoc',
]

# Ignorování modulů z Raspberry Pi Pico a configu
autodoc_mock_imports = ["machine", "framebuf", "utime", "micropython", "config"]

html_theme = 'sphinx_rtd_theme'