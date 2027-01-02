"""ModMason Studio - native desktop application (Tkinter).

Uses the same modmason core as the web app. No third-party packages.
Run:  pythonw desktop.py   or   python desktop.py
"""
import os
import re
import sys
import subprocess
import threading
import queue
import ctypes

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modmason import studio, scaffold  # noqa: E402
from modmason import __version__ as APP_VERSION  # noqa: E402

PRESET_KEYS = list(scaffold.codegen.PRESETS.keys())
PRESET_LABELS = scaffold.codegen.PRESET_RU

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass
try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("modmason.studio.1")
except Exception:
    pass

import tkinter as tk  # noqa: E402
from tkinter import ttk, colorchooser, messagebox, scrolledtext, filedialog  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))


def _resource(rel: str) -> str:
    # PyInstaller onefile extracts data into sys._MEIPASS.
    base = getattr(sys, "_MEIPASS", ROOT)
    return os.path.join(base, rel)


ICON = _resource(os.path.join("assets", "modmason.ico"))
WS = studio.default_workspace()

BG = "#0e1016"
PANEL = "#171a24"
PANEL2 = "#1e2230"
LINE = "#2a2f42"
TXT = "#e8ebf5"
MUT = "#9aa3bd"
ACC = "#7c5cff"
ACC2 = "#37d0c0"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"ModMason Studio v{APP_VERSION} — Fabric Mod Factory")
        self.geometry("1120x760")
        self.minsize(960, 640)
        self.configure(bg=BG)
        if os.path.exists(ICON):
            try:
                self.iconbitmap(default=ICON)
            except Exception:
                pass

        self.projects = studio.list_mods(WS)
        self.name_to_path = {p["name"]: p["path"] for p in self.projects}
        self.build_q = queue.Queue()
        self.building = False
        self._preview_img = None

        self._setup_style()
        self._setup_menu()
        self._setup_statusbar()

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=14, pady=(12, 6))
        self.tab_env = ttk.Frame(self.nb)
        self.tab_tex = ttk.Frame(self.nb)
        self.tab_new = ttk.Frame(self.nb)
        self.tab_build = ttk.Frame(self.nb)
        self.nb.add(self.tab_env, text="  Окружение  ")
        self.nb.add(self.tab_tex, text="  Текстуры  ")
        self.nb.add(self.tab_new, text="  Новый мод  ")
        self.nb.add(self.tab_build, text="  Сборка  ")

        self._build_env_tab()
        self._build_tex_tab()
        self._build_new_tab()
        self._build_build_tab()

        self.set_status("Готово. Рабочая папка: " + WS)
        self.after(120, self.refresh_doctor)

    # ---------- style / menu / status ----------
    def _setup_style(self):
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except Exception:
            pass
        st.configure(".", background=BG, foreground=TXT, fieldbackground="#0f121b",
                     bordercolor=LINE, lightcolor=LINE, darkcolor=LINE, font=("Segoe UI", 10))
        st.configure("TFrame", background=BG)
        st.configure("Card.TFrame", background=BG, relief="solid", borderwidth=1, bordercolor=LINE)
        st.configure("TLabel", background=BG, foreground=TXT)
        st.configure("Muted.TLabel", background=BG, foreground=MUT, font=("Segoe UI", 9))
        st.configure("Card.TLabel", background=BG, foreground=TXT)
        st.configure("Title.TLabel", background=BG, foreground=TXT, font=("Segoe UI Semibold", 15))
        st.configure("H2.TLabel", background=BG, foreground=TXT, font=("Segoe UI Semibold", 12))
        st.configure("TButton", background=PANEL2, foreground=TXT, bordercolor=LINE,
                     focusthickness=0, padding=(12, 7), font=("Segoe UI Semibold", 9))
        st.map("TButton", background=[("active", ACC), ("disabled", PANEL2)],
               foreground=[("disabled", MUT)])
        st.configure("Accent.TButton", background=ACC, foreground="#ffffff", padding=(16, 9))
        st.map("Accent.TButton", background=[("active", "#8f74ff"), ("disabled", "#3a3550")])
        st.configure("TEntry", fieldbackground="#0f121b", foreground=TXT, insertcolor=TXT)
        st.configure("TCombobox", fieldbackground="#0f121b", background=PANEL2,
                     foreground=TXT, arrowcolor=TXT)
        st.map("TCombobox", fieldbackground=[("readonly", "#0f121b")],
               foreground=[("readonly", TXT)])
        st.configure("TNotebook", background=BG, borderwidth=0)
        st.configure("TNotebook.Tab", background=PANEL, foreground=MUT, padding=(18, 9),
                     font=("Segoe UI Semibold", 10))
        st.map("TNotebook.Tab", background=[("selected", PANEL2)], foreground=[("selected", TXT)])
        st.configure("Treeview", background="#0f121b", fieldbackground="#0f121b",
                     foreground=TXT, rowheight=26, bordercolor=LINE)
        st.configure("Treeview.Heading", background=PANEL2, foreground=TXT,
                     font=("Segoe UI Semibold", 9))
        st.map("Treeview", background=[("selected", ACC)], foreground=[("selected", "#fff")])
        st.configure("TCheckbutton", background=BG, foreground=TXT)

    def _setup_menu(self):
        m = tk.Menu(self, bg=PANEL, fg=TXT, activebackground=ACC, activeforeground="#fff",
                    relief="flat", borderwidth=0)
        fm = tk.Menu(m, tearoff=0, bg=PANEL, fg=TXT, activebackground=ACC, activeforeground="#fff")
        fm.add_command(label="Открыть рабочую папку", command=lambda: os.startfile(WS))
        fm.add_separator()
        fm.add_command(label="Выход", command=self.destroy)
        m.add_cascade(label="Файл", menu=fm)
        hm = tk.Menu(m, tearoff=0, bg=PANEL, fg=TXT, activebackground=ACC, activeforeground="#fff")
        hm.add_command(label="О ModMason Studio", command=lambda: messagebox.showinfo(
            "О программе", f"ModMason Studio {APP_VERSION}\nЛокальная фабрика Fabric-модов (1.21.1).\n"
                           "Пресеты: меч, еда, жезл, броня, моб, функциональный блок.\n"
                           "Текстуры, скаффолд, сборка, диагностика."))
        m.add_cascade(label="Помощь", menu=hm)
        self.config(menu=m)

    def _setup_statusbar(self):
        self.status = ttk.Label(self, text="", anchor="w", style="Muted.TLabel",
                                padding=(14, 4))
        self.status.pack(fill="x", side="bottom")

    def set_status(self, text):
        self.status.config(text=text)

    # ---------- helpers ----------
    def project_names(self):
        return [p["name"] for p in self.projects]

    def selected_project_path(self, combo):
        name = combo.get()
        return self.name_to_path.get(name)

    def refresh_projects(self):
        self.projects = studio.list_mods(WS)
        self.name_to_path = {p["name"]: p["path"] for p in self.projects}
        for cb in (self.tex_project, self.build_project):
            cb["values"] = self.project_names()
        if self.projects and not self.tex_project.get():
            self.tex_project.current(0)
        if self.projects and not self.build_project.get():
            self.build_project.current(0)
        self._fill_tree()

    def color_row(self, parent, row, label, default):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 8))
        var = tk.StringVar(value=default)
        ent = ttk.Entry(parent, textvariable=var, width=12)
        ent.grid(row=row, column=1, sticky="w")
        swatch = tk.Label(parent, width=2, bg=default, relief="solid", borderwidth=1)
        swatch.grid(row=row, column=2, padx=6)

        def pick():
            c = colorchooser.askcolor(color=var.get(), parent=self)[1]
            if c:
                var.set(c)
                swatch.config(bg=c)
        ttk.Button(parent, text="…", width=3, command=pick).grid(row=row, column=3, padx=2)

        def on_type(*_):
            c = var.get().strip()
            if re.fullmatch(r"#?[0-9a-fA-F]{6}", c):
                swatch.config(bg=c if c.startswith("#") else "#" + c)
        var.trace_add("write", on_type)
        return var

    # ---------- ENV TAB ----------
    def _build_env_tab(self):
        top = ttk.Frame(self.tab_env)
        top.pack(fill="x", pady=(4, 10))
        ttk.Label(top, text="Окружение и проекты", style="Title.TLabel").pack(side="left")
        ttk.Button(top, text="Обновить", command=self.refresh_doctor).pack(side="right")
        ttk.Button(top, text="Папка модов…", command=self.choose_workspace).pack(side="right", padx=(0, 8))
        self.env_info = ttk.Label(self.tab_env, text="Проверяю…", style="Muted.TLabel", justify="left")
        self.env_info.pack(anchor="w")
        ttk.Label(self.tab_env, text="Найденные Fabric-проекты", style="H2.TLabel").pack(anchor="w", pady=(14, 6))

        wrap = ttk.Frame(self.tab_env)
        wrap.pack(fill="both", expand=True)
        cols = ("name", "path", "jar")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings")
        for c, t, w in (("name", "Мод", 180), ("path", "Путь", 430), ("jar", "Jar", 300)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w")
        vs = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vs.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vs.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda e: self.env_build_selected())

        btns = ttk.Frame(self.tab_env)
        btns.pack(fill="x", pady=10)
        ttk.Button(btns, text="Собрать выбранный", style="Accent.TButton",
                   command=self.env_build_selected).pack(side="left")
        ttk.Button(btns, text="Открыть папку проекта", command=self.env_open_folder).pack(side="left", padx=8)
        ttk.Button(btns, text="Открыть папку jar", command=self.env_open_jar).pack(side="left")

    def _fill_tree(self):
        if not hasattr(self, "tree"):
            return
        for i in self.tree.get_children():
            self.tree.delete(i)
        for p in self.projects:
            jar = os.path.basename(p["jar"]) if p.get("jar") else "—"
            self.tree.insert("", "end", values=(p["name"], p["path"], jar))

    def choose_workspace(self):
        global WS
        d = filedialog.askdirectory(initialdir=WS, title="Выбери папку, где лежат Fabric-моды")
        if not d:
            return
        WS = os.path.normpath(d)
        self.projects = studio.list_mods(WS)
        self.name_to_path = {p["name"]: p["path"] for p in self.projects}
        self._fill_tree()
        names = self.project_names()
        for cb in (getattr(self, "tex_project", None), getattr(self, "build_project", None)):
            if cb is not None:
                cb["values"] = names
        if names:
            if hasattr(self, "tex_project"):
                self.tex_project.current(0)
            if hasattr(self, "build_project"):
                self.build_project.current(0)
        self.set_status("Рабочая папка: " + WS)
        self.refresh_doctor()

    def refresh_doctor(self):
        def work():
            try:
                d = studio.doctor(WS)
            except Exception as e:
                d = {"error": str(e)}
            try:
                self.after(0, lambda: self._render_doctor(d))
            except RuntimeError:
                pass
        threading.Thread(target=work, daemon=True).start()

    def _render_doctor(self, d):
        if "error" in d:
            self.env_info.config(text="Ошибка диагностики: " + d["error"])
        else:
            ff = str(d.get("ffmpeg", ""))
            self.env_info.config(text=(
                f"Java: {d.get('java','?')}\n"
                f"javac: {d.get('javac','?')}\n"
                f"Git: {d.get('git','?')}\n"
                f"FFmpeg: {os.path.basename(ff) if ff and 'не найден' not in ff else 'не найден (не обязателен)'}\n"
                f"Рабочая папка: {d.get('workspace', WS)}"))
        self.projects = studio.list_mods(WS)
        self.name_to_path = {p["name"]: p["path"] for p in self.projects}
        self._fill_tree()
        for cb in (getattr(self, "tex_project", None), getattr(self, "build_project", None)):
            if cb is not None:
                cb["values"] = self.project_names()

    def _selected_tree_project(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Выбор", "Выбери проект в таблице.")
            return None
        vals = self.tree.item(sel[0], "values")
        return vals[1]

    def env_build_selected(self):
        path = self._selected_tree_project()
        if not path:
            return
        self.nb.select(self.tab_build)
        self.build_project.set(os.path.basename(path))
        self.start_build()

    def env_open_folder(self):
        path = self._selected_tree_project()
        if path:
            os.startfile(path)

    def env_open_jar(self):
        path = self._selected_tree_project()
        if not path:
            return
        libs = os.path.join(path, "build", "libs")
        os.startfile(libs if os.path.isdir(libs) else path)

    # ---------- TEXTURE TAB ----------
    def _build_tex_tab(self):
        left = ttk.Frame(self.tab_tex)
        left.pack(side="left", fill="both", expand=True, padx=(2, 12), pady=4)
        card = ttk.Frame(left, style="Card.TFrame", padding=18)
        card.pack(fill="x")
        ttk.Label(card, text="Генератор текстур", style="H2.TLabel").grid(row=0, column=0, columnspan=4, sticky="w")
        ttk.Label(card, text="PNG + модели + lang (+ лут для блока).", style="Muted.TLabel").grid(
            row=1, column=0, columnspan=4, sticky="w", pady=(0, 8))

        ttk.Label(card, text="Проект").grid(row=2, column=0, sticky="w", pady=5)
        self.tex_project = ttk.Combobox(card, values=self.project_names(), width=34, state="readonly")
        self.tex_project.grid(row=2, column=1, columnspan=3, sticky="we", pady=5)
        if self.projects:
            self.tex_project.current(0)

        ttk.Label(card, text="Тип").grid(row=3, column=0, sticky="w", pady=5)
        self.tex_kind = ttk.Combobox(card, state="readonly", width=20, values=[
            "Предмет 16×16", "Блок 16×16", "Моб 64×64"])
        self.tex_kind.current(0)
        self.tex_kind.grid(row=3, column=1, sticky="w", pady=5)
        ttk.Label(card, text="Имя (id)").grid(row=4, column=0, sticky="w", pady=5)
        self.tex_name = ttk.Entry(card, width=22)
        self.tex_name.insert(0, "my_gem")
        self.tex_name.grid(row=4, column=1, columnspan=3, sticky="w", pady=5)

        self.c_primary = self.color_row(card, 5, "Основной", "#7c5cff")
        self.c_secondary = self.color_row(card, 6, "Тёмный/контур", "#2a2150")
        self.c_accent = self.color_row(card, 7, "Акцент/ядро", "#37d0c0")
        self.c_eye = self.color_row(card, 8, "Глаза (моб)", "#ff5050")

        ttk.Label(card, text="Название RU").grid(row=9, column=0, sticky="w", pady=5)
        self.tex_ru = ttk.Entry(card, width=22)
        self.tex_ru.grid(row=9, column=1, columnspan=3, sticky="we", pady=5)
        ttk.Label(card, text="Название EN").grid(row=10, column=0, sticky="w", pady=5)
        self.tex_en = ttk.Entry(card, width=22)
        self.tex_en.grid(row=10, column=1, columnspan=3, sticky="we", pady=5)

        self.tex_status = ttk.Label(card, text="", style="Muted.TLabel", wraplength=420)
        self.tex_status.grid(row=12, column=0, columnspan=4, sticky="w", pady=(10, 4))
        ttk.Button(card, text="Создать в моде", style="Accent.TButton",
                   command=self.generate_texture).grid(row=11, column=0, columnspan=4, sticky="we", pady=(12, 0))
        card.columnconfigure(1, weight=1)

        right = ttk.Frame(self.tab_tex)
        right.pack(side="left", fill="y", pady=4)
        prev = ttk.Frame(right, style="Card.TFrame", padding=18)
        prev.pack(fill="y")
        ttk.Label(prev, text="Превью", style="H2.TLabel").pack(anchor="w")
        self.preview = ttk.Label(prev, background="#0a0c12", relief="solid", borderwidth=1)
        self.preview.pack(pady=12)
        self.preview.configure(text="\n\nТекстура\nпоявится\nпосле создания\n\n", width=18, anchor="center")
        self.preview_info = ttk.Label(prev, text="16×16 → ×8, 64×64 → ×2", style="Muted.TLabel",
                                      wraplength=220, justify="left")
        self.preview_info.pack(anchor="w")

    def generate_texture(self):
        path = self.selected_project_path(self.tex_project)
        if not path:
            messagebox.showwarning("Проект", "Сначала выбери проект (или создай мод).")
            return
        kind = ["item", "block", "mob"][self.tex_kind.current()]
        try:
            r = studio.export_texture(
                path, kind, self.tex_name.get(),
                self.c_primary.get(), self.c_secondary.get(), self.c_accent.get(),
                self.c_eye.get(), self.tex_ru.get(), self.tex_en.get())
        except Exception as e:
            messagebox.showerror("Ошибка", f"{e.__class__.__name__}: {e}")
            return
        first = r["written"][0]
        self.tex_status.config(text="Готово: " + first)
        try:
            img = tk.PhotoImage(file=first)
            factor = 8 if kind != "mob" else 2
            img = img.zoom(factor)
            self._preview_img = img
            self.preview.configure(image=img, text="")
            self.preview_info.config(text=f"{kind} · {self.tex_name.get()}\n{len(r['written'])} файлов записано.")
        except Exception as e:
            self.preview_info.config(text="Файлы созданы, но превью недоступно: " + str(e))
        self.set_status("Текстура создана: " + first)

    # ---------- NEW MOD TAB ----------
    def _build_new_tab(self):
        wrap = ttk.Frame(self.tab_new)
        wrap.pack(fill="both", expand=True)
        card = ttk.Frame(wrap, style="Card.TFrame", padding=22)
        card.pack(fill="x")
        ttk.Label(card, text="Создать новый Fabric-мод 1.21.1", style="H2.TLabel").grid(
            row=0, column=0, columnspan=4, sticky="w")
        ttk.Label(card, text="Рабочий каркас + выбранный пресет: код, текстуры, модели, рецепты, лут, Gradle Wrapper.",
                  style="Muted.TLabel").grid(row=1, column=0, columnspan=4, sticky="w", pady=(0, 10))

        ttk.Label(card, text="Пресет").grid(row=2, column=0, sticky="w", pady=5, padx=(0, 8))
        self.n_preset = ttk.Combobox(card, state="readonly", width=42, values=[
            PRESET_LABELS[k] for k in PRESET_KEYS])
        self.n_preset.current(0)
        self.n_preset.grid(row=2, column=1, columnspan=3, sticky="we", pady=5)
        self.n_preset.bind("<<ComboboxSelected>>", lambda _e: self._preset_hint())
        self.n_preset_hint = ttk.Label(card, text="", style="Muted.TLabel", wraplength=640, justify="left")
        self.n_preset_hint.grid(row=3, column=0, columnspan=4, sticky="w", pady=(0, 6))

        self.n_id = self._entry(card, 4, "Mod ID", "crystalcraft")
        self.n_name = self._entry(card, 5, "Название", "Crystal Craft")
        self.n_pkg = self._entry(card, 6, "Java-пакет", "com.crystalcraft")
        self.n_target = self._entry(card, 7, "Папка (пусто = рядом)", "")
        self.n_item = self._entry(card, 8, "Предмет id", "crystal")
        self.n_block = self._entry(card, 9, "Блок id", "crystal_block")
        self.n_ic = self.color_row(card, 10, "Цвет предмета", "#e040fb")
        self.n_bc = self.color_row(card, 11, "Цвет блока", "#7b1fa2")

        btns = ttk.Frame(card)
        btns.grid(row=12, column=0, columnspan=4, sticky="we", pady=(14, 0))
        ttk.Button(btns, text="Создать проект", style="Accent.TButton",
                   command=lambda: self.create_mod(False)).pack(side="left")
        ttk.Button(btns, text="Создать и собрать",
                   command=lambda: self.create_mod(True)).pack(side="left", padx=8)
        ttk.Button(btns, text="Открыть папку", command=self.open_new_folder).pack(side="left")
        card.columnconfigure(1, weight=1)
        self._preset_hint()

        out = ttk.Frame(wrap)
        out.pack(fill="both", expand=True, pady=(12, 0))
        self.new_log = scrolledtext.ScrolledText(out, height=10, bg="#0a0c12", fg="#cdd6f4",
                                                 insertbackground=TXT, relief="solid", borderwidth=1,
                                                 font=("Consolas", 9))
        self.new_log.pack(fill="both", expand=True)

    def _preset_key(self) -> str:
        try:
            return PRESET_KEYS[self.n_preset.current()]
        except Exception:
            return "classic"

    def _preset_hint(self):
        key = self._preset_key()
        feats = scaffold.codegen.PRESETS.get(key, [])
        if not feats:
            txt = "Базовый мод: один предмет и один блок с текстурами, рецептами и креативной вкладкой."
        else:
            names = {"sword": "клинок", "food": "еда", "magic": "жезл",
                     "armor": "броня", "mob": "кастомный моб", "funcblock": "функциональный блок"}
            txt = "В набор входят: " + ", ".join(names.get(f, f) for f in feats) + "."
        self.n_preset_hint.config(text=txt)

    def open_new_folder(self):
        target = self.n_target.get().strip() or os.path.join(WS, self.n_id.get().strip() + "-mod")
        path = target if os.path.isdir(target) else WS
        try:
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("Папка", str(e))

    def _entry(self, parent, row, label, default):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 8))
        v = tk.StringVar(value=default)
        ttk.Entry(parent, textvariable=v).grid(row=row, column=1, columnspan=3, sticky="we", pady=5)
        return v

    def create_mod(self, then_build: bool = False):
        mod_id = self.n_id.get().strip().lower()
        if not re.fullmatch(r"[a-z0-9_]+", mod_id or ""):
            messagebox.showwarning("Mod ID", "Mod ID: только строчные буквы, цифры и подчёркивание.")
            return None
        pkg = self.n_pkg.get().strip() or f"com.{mod_id}"
        target = self.n_target.get().strip() or os.path.join(WS, mod_id + "-mod")
        donor = None
        for cand in ("echo-hunt-mod", "abyss-elevator-mod"):
            p = os.path.join(WS, cand)
            if os.path.exists(os.path.join(p, "gradlew.bat")):
                donor = p
                break
        preset = self._preset_key()
        self.new_log.delete("1.0", "end")
        self.new_log.insert("end", f"Создаю проект ({preset}) в {target} ...\n")
        self.update_idletasks()
        try:
            info = scaffold.scaffold(
                target, mod_id, self.n_name.get().strip() or mod_id,
                pkg, self.n_item.get().strip() or "ruby",
                self.n_block.get().strip() or "ruby_block",
                self.n_ic.get(), self.n_bc.get(), donor, preset=preset)
        except Exception as e:
            self.new_log.insert("end", f"ОШИБКА: {e.__class__.__name__}: {e}\n")
            messagebox.showerror("Создание мода", str(e))
            return None
        feats = ", ".join(info.get("features", [])) or "base"
        self.new_log.insert("end", "Готово! Пресет: " + preset + f" [{feats}]\n" +
                            "Wrapper: " + str(info.get("wrapper")) + "\n")
        self.set_status("Мод создан: " + target)
        self.refresh_projects()
        if then_build:
            name = os.path.basename(target)
            if name in self.project_names():
                self.nb.select(self.tab_build)
                self.build_project.set(name)
                self.start_build()
            else:
                messagebox.showinfo("Готово", "Проект создан, но не найден списком для сборки:\n" + target)
        else:
            messagebox.showinfo("Готово", "Проект создан:\n" + target +
                                "\n\nДальше: вкладка «Сборка» → Собрать (или «Создать и собрать»).")
        return target

    # ---------- BUILD TAB ----------
    def _build_build_tab(self):
        top = ttk.Frame(self.tab_build)
        top.pack(fill="x", pady=(4, 10))
        ttk.Label(top, text="Сборка Gradle", style="Title.TLabel").pack(side="left")
        bar = ttk.Frame(self.tab_build)
        bar.pack(fill="x")
        self.build_project = ttk.Combobox(bar, values=self.project_names(), state="readonly", width=44)
        self.build_project.pack(side="left")
        if self.projects:
            self.build_project.current(0)
        self.build_btn = ttk.Button(bar, text="Собрать", style="Accent.TButton", command=self.start_build)
        self.build_btn.pack(side="left", padx=10)
        ttk.Button(bar, text="Папка jar", command=self.open_build_jar).pack(side="left")

        self.build_log = scrolledtext.ScrolledText(self.tab_build, bg="#0a0c12", fg="#cdd6f4",
                                                  insertbackground=TXT, relief="solid", borderwidth=1,
                                                  font=("Consolas", 9))
        self.build_log.pack(fill="both", expand=True, pady=(12, 0))
        self.build_log.insert("end", "Лог сборки появится здесь.\n")

    def open_build_jar(self):
        path = self.selected_project_path(self.build_project)
        if not path:
            return
        libs = os.path.join(path, "build", "libs")
        os.startfile(libs if os.path.isdir(libs) else path)

    def start_build(self):
        if self.building:
            return
        path = self.selected_project_path(self.build_project)
        if not path:
            messagebox.showwarning("Проект", "Выбери проект.")
            return
        self.building = True
        self.build_btn.config(state="disabled", text="Сборка…")
        self.build_log.delete("1.0", "end")
        self.set_status("Сборка " + os.path.basename(path) + " …")
        q = self.build_q

        def work():
            try:
                proc = subprocess.Popen(
                    ["cmd", "/c", "gradlew.bat", "build", "--console=plain"],
                    cwd=path, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding="utf-8", errors="replace", bufsize=1)
                for line in proc.stdout:
                    q.put(line)
                proc.wait()
                q.put(("__EXIT__", proc.returncode, path))
            except Exception as e:
                q.put(("__EXIT__", -1, f"{e.__class__.__name__}: {e}"))

        threading.Thread(target=work, daemon=True).start()
        self.after(120, self._drain_build)

    def _drain_build(self):
        try:
            while True:
                item = self.build_q.get_nowait()
                if isinstance(item, tuple) and item and item[0] == "__EXIT__":
                    code = item[1]
                    path = item[2]
                    text = self.build_log.get("1.0", "end")
                    ok = code == 0 and "BUILD SUCCESSFUL" in text
                    self.build_log.insert("end", "\n" + ("BUILD SUCCESSFUL" if ok else f"BUILD FAILED (code {code})") + "\n")
                    self.build_log.see("end")
                    self.building = False
                    self.build_btn.config(state="normal", text="Собрать")
                    self.set_status(("Сборка успешна: " if ok else "Сборка не удалась: ") + str(path))
                    self.refresh_projects()
                    if ok:
                        messagebox.showinfo("Сборка", "BUILD SUCCESSFUL\nJar в build/libs.")
                    return
                self.build_log.insert("end", item if item.endswith("\n") else item + "\n")
                # keep log bounded
                if int(self.build_log.index("end-1c").split(".")[0]) > 4000:
                    self.build_log.delete("1.0", "500.0")
                self.build_log.see("end")
        except queue.Empty:
            pass
        if self.building:
            self.after(140, self._drain_build)


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
