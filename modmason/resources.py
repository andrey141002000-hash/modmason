"""Поиск встроенных ресурсов (Gradle wrapper, шаблоны) в dev и в PyInstaller."""
import os
import sys


def templates_root() -> str:
    """Папка templates/wrapper и т.п."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
    candidates = [
        here,
        os.path.join(getattr(sys, "_MEIPASS", ""), "modmason", "templates"),
        os.path.join(getattr(sys, "_MEIPASS", ""), "templates"),
    ]
    for c in candidates:
        if c and os.path.isdir(c):
            return c
    return here


def wrapper_root() -> str:
    return os.path.join(templates_root(), "wrapper")
