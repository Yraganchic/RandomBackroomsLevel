#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Random Backrooms Level
======================
Настольное приложение (Windows / macOS / Linux), которое выбирает
случайный уровень Закулисья (Backrooms), показывает:
  * название уровня;
  * класс/уровень опасности (с цветовой индикацией);
  * краткое описание;
  * изображение уровня, а если картинки нет — чёрный квадрат
    с красной надписью "No Image".

Уровни описаны в файле levels.json рядом со скриптом.

Запуск:  python random_backrooms_level.py
Требуется: Python 3.8+  (tkinter входит в стандартную поставку Python на Windows/macOS).
Опционально: Pillow (pip install pillow) — для красивого масштабирования картинок.
             Без Pillow приложение тоже работает (поддерживает PNG через tkinter).
"""

import json
import os
import random
import sys
import tkinter as tk
from tkinter import font as tkfont

# --- Pillow (необязательно, но желательно) ---------------------------------
try:
    from PIL import Image, ImageTk  # type: ignore
    HAS_PIL = True
except Exception:
    HAS_PIL = False


# --- Пути ------------------------------------------------------------------
def app_dir() -> str:
    """Папка с ресурсами (работает для .py и для .exe PyInstaller).

    В onefile-сборке PyInstaller распаковывает данные во временную папку
    sys._MEIPASS — используем её, если она есть.
    """
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


BASE_DIR = app_dir()
LEVELS_FILE = os.path.join(BASE_DIR, "levels.json")

# --- Тема оформления -------------------------------------------------------
BG = "#0d0d0d"
PANEL_BG = "#161616"
FG = "#e8e6d9"
ACCENT = "#d8c84a"        # жёлтый "Backrooms"
IMG_SIZE = 460            # сторона области изображения (квадрат)

# Цвета для уровней опасности
DANGER_COLORS = {
    "Безопасно": "#3fb54a",
    "Малая опасность": "#8bc34a",
    "Средняя опасность": "#f0a500",
    "Высокая опасность": "#e8641a",
    "Смертельная опасность": "#e02424",
}
DEFAULT_DANGER_COLOR = "#f0a500"


def load_levels():
    """Загружает список уровней из levels.json."""
    try:
        with open(LEVELS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list) and data:
            return data
    except FileNotFoundError:
        pass
    except Exception as e:
        print("Ошибка чтения levels.json:", e)
    # Резервный уровень, если файл отсутствует/битый
    return [{
        "id": "0",
        "name": "Level 0 — \"The Lobby\"",
        "danger": "Безопасно",
        "image": "",
        "description": "Файл levels.json не найден или повреждён. "
                       "Это резервный уровень.",
    }]


class BackroomsApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.levels = load_levels()
        self.current = None
        self._photo = None  # держим ссылку, чтобы картинку не собрал GC

        root.title("Random Backrooms Level")
        root.configure(bg=BG)
        root.minsize(900, 640)

        # Шрифты
        self.f_title = tkfont.Font(family="Segoe UI", size=22, weight="bold")
        self.f_danger = tkfont.Font(family="Segoe UI", size=13, weight="bold")
        self.f_body = tkfont.Font(family="Segoe UI", size=12)
        self.f_btn = tkfont.Font(family="Segoe UI", size=14, weight="bold")
        self.f_small = tkfont.Font(family="Segoe UI", size=9)

        self._build_ui()
        # Показать что-нибудь при старте
        self.pick_random_level()

    # ---------------------------------------------------------------- UI
    def _build_ui(self):
        # Заголовок сверху
        header = tk.Label(
            self.root, text="ЗАКУЛИСЬЕ · СЛУЧАЙНЫЙ УРОВЕНЬ",
            bg=BG, fg=ACCENT, font=tkfont.Font(family="Segoe UI", size=15, weight="bold"),
            pady=14,
        )
        header.pack(side=tk.TOP, fill=tk.X)

        # Основная область: слева картинка, справа текст
        body = tk.Frame(self.root, bg=BG)
        body.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))

        # --- Левая колонка: изображение ---
        left = tk.Frame(body, bg=BG)
        left.pack(side=tk.LEFT, padx=(0, 20), pady=4)

        self.img_canvas = tk.Canvas(
            left, width=IMG_SIZE, height=IMG_SIZE,
            bg="#000000", highlightthickness=2, highlightbackground="#333333",
        )
        self.img_canvas.pack()

        # --- Правая колонка: информация ---
        right = tk.Frame(body, bg=PANEL_BG)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        pad = tk.Frame(right, bg=PANEL_BG)
        pad.pack(fill=tk.BOTH, expand=True, padx=22, pady=22)

        self.lbl_name = tk.Label(
            pad, text="", bg=PANEL_BG, fg=FG, font=self.f_title,
            wraplength=360, justify=tk.LEFT, anchor="w",
        )
        self.lbl_name.pack(fill=tk.X, anchor="w")

        # Плашка опасности
        danger_row = tk.Frame(pad, bg=PANEL_BG)
        danger_row.pack(fill=tk.X, anchor="w", pady=(14, 6))
        tk.Label(danger_row, text="Уровень опасности:", bg=PANEL_BG,
                 fg="#9a988c", font=self.f_body).pack(side=tk.LEFT)
        self.lbl_danger = tk.Label(
            danger_row, text="", bg=DEFAULT_DANGER_COLOR, fg="#000000",
            font=self.f_danger, padx=10, pady=3,
        )
        self.lbl_danger.pack(side=tk.LEFT, padx=(10, 0))

        # Разделитель
        tk.Frame(pad, bg="#2a2a2a", height=1).pack(fill=tk.X, pady=14)

        tk.Label(pad, text="Описание", bg=PANEL_BG, fg="#9a988c",
                 font=self.f_small).pack(anchor="w")
        self.lbl_desc = tk.Label(
            pad, text="", bg=PANEL_BG, fg=FG, font=self.f_body,
            wraplength=360, justify=tk.LEFT, anchor="nw",
        )
        self.lbl_desc.pack(fill=tk.BOTH, expand=True, anchor="nw", pady=(6, 0))

        # Нижняя панель с кнопкой
        footer = tk.Frame(self.root, bg=BG)
        footer.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 18))

        self.btn = tk.Button(
            footer, text="🎲  ВЫБРАТЬ СЛУЧАЙНЫЙ УРОВЕНЬ",
            font=self.f_btn, bg=ACCENT, fg="#1a1a1a",
            activebackground="#efe06a", activeforeground="#1a1a1a",
            relief=tk.FLAT, padx=24, pady=12, cursor="hand2",
            command=self.pick_random_level,
        )
        self.btn.pack()

        self.lbl_status = tk.Label(
            footer, text="", bg=BG, fg="#666", font=self.f_small,
        )
        self.lbl_status.pack(pady=(8, 0))

        # Горячая клавиша: пробел / Enter
        self.root.bind("<space>", lambda e: self.pick_random_level())
        self.root.bind("<Return>", lambda e: self.pick_random_level())

    # ---------------------------------------------------------- Логика
    def pick_random_level(self):
        """Выбирает случайный уровень (по возможности не тот же, что был)."""
        if len(self.levels) > 1 and self.current is not None:
            choices = [lv for lv in self.levels if lv is not self.current]
        else:
            choices = self.levels
        self.current = random.choice(choices)
        self.show_level(self.current)

    def show_level(self, level: dict):
        name = level.get("name", "Неизвестный уровень")
        danger = level.get("danger", "Неизвестно")
        desc = level.get("description", "")
        image = level.get("image", "")

        self.lbl_name.config(text=name)
        self.lbl_desc.config(text=desc)

        color = DANGER_COLORS.get(danger, DEFAULT_DANGER_COLOR)
        self.lbl_danger.config(text=f"  {danger.upper()}  ", bg=color)

        self._render_image(image)

        total = len(self.levels)
        self.lbl_status.config(
            text=f"Уровней в базе: {total}   ·   Нажми Пробел / Enter для нового выбора"
        )

    def _render_image(self, image_path: str):
        """Рисует картинку или заглушку 'No Image'."""
        c = self.img_canvas
        c.delete("all")
        self._photo = None

        full = ""
        if image_path:
            full = image_path if os.path.isabs(image_path) else os.path.join(BASE_DIR, image_path)

        if image_path and os.path.isfile(full):
            try:
                self._photo = self._load_photo(full, IMG_SIZE)
                c.configure(bg="#000000")
                c.create_image(IMG_SIZE // 2, IMG_SIZE // 2, image=self._photo)
                return
            except Exception as e:
                print("Не удалось загрузить изображение:", full, e)

        # --- Заглушка: чёрный квадрат + красный текст "No Image" ---
        self._draw_no_image()

    def _draw_no_image(self):
        c = self.img_canvas
        c.configure(bg="#000000")
        c.create_rectangle(0, 0, IMG_SIZE, IMG_SIZE, fill="#000000", outline="")
        c.create_text(
            IMG_SIZE // 2, IMG_SIZE // 2,
            text="No Image",
            fill="#ff0000",
            font=tkfont.Font(family="Segoe UI", size=34, weight="bold"),
        )

    def _load_photo(self, path: str, size: int):
        """Загружает картинку и вписывает её в квадрат size×size."""
        if HAS_PIL:
            img = Image.open(path).convert("RGB")
            img.thumbnail((size, size), Image.LANCZOS)
            return ImageTk.PhotoImage(img)
        # Без Pillow: только форматы, понятные tkinter (PNG/GIF/PPM)
        photo = tk.PhotoImage(file=path)
        # Грубое уменьшение, если картинка больше области
        w, h = photo.width(), photo.height()
        factor = max(1, max(w // size, h // size))
        if factor > 1:
            photo = photo.subsample(factor, factor)
        return photo


def main():
    root = tk.Tk()
    BackroomsApp(root)
    # Центрируем окно
    root.update_idletasks()
    w, h = 940, 700
    x = (root.winfo_screenwidth() - w) // 2
    y = (root.winfo_screenheight() - h) // 2
    root.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")
    root.mainloop()


if __name__ == "__main__":
    main()
