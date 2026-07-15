import os
import sys
import json
import datetime
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import pygame

# --- ГЛОБАЛЬНІ КОНСТАНТИ ---
app_name = "PhilarPro"
email = "philarpro@ukr.net"
version = "1.0.7"

# --- СИСТЕМА ПЕРЕКЛАДІВ (i18n) ---
LOCALES = {
    "uk": {
        "scenario_settings_title": "Налаштування сценарію",
        "start_block": " ПОЧАТОК ",
        "current_schedule": "--- ПОТОЧНИЙ РОЗКЛАД ---",
        "btn_add": "+ Додати",
        "btn_save": "ЗБЕРЕГТИ",
        "no_file_chosen": "Файл не обрано...",
        "menu_scenario": "Сценарій",
        "menu_edit": "📝 Редагувати сценарій",
        "menu_save_preset": "💾 Зберегти пресет",
        "menu_load_preset": "📂 Завантажити пресет",
        "menu_view": "Вигляд",
        "menu_help": "Довідка",
        "menu_about": "Про програму",
        "about_title": f"Про {app_name}",
        "about_desc": "Створено спеціально для звукорежисерів\nтеатрів та концертних майданчиків.",
        "btn_close": "ЗАКРИТИ",
        "btn_reset": "Скинути ↺",
        "reset_title": "Скидання",
        "reset_prompt": "Скинути всі налаштування?",
        "start_time_label": "ПОЧАТКОВИЙ ЧАС",
        "offset_label": "ПЕРЕНЕСТИ ПОЧАТОК НА (ХВ):",
        "btn_start": "ЗАПУСТИТИ",
        "btn_stop": "ЗУПИНИТИ (STOP)",
        "status_ready": "READY",
        "status_start": "START!",
        "start_flag": "🏁 ПОЧАТОК:",
        "file_types_audio": "Audio files",
        "file_types_json": "JSON files",
        "err_title": "Помилка",
        "err_time_format": "Перевірте формат часу! Використовуйте формат ГГ:ХХ (наприклад, 19:00).",
        "err_save": "Не вдалося зберегти файл:\n{}",
        "err_load": "Не вдалося завантажити файл:\n{}",
        "success_title": "Успіх",
        "success_save": "Пресет успішно збережено!",
        "info_about": f"Версія: {version}\n\nЗв'язатись із розробником:\nIHOR DROZD\n{email}\n\n© 2026 {app_name}"
    },
    "en": {
        "scenario_settings_title": "Scenario Settings",
        "start_block": " START ",
        "current_schedule": "--- CURRENT SCHEDULE ---",
        "btn_add": "+ Add",
        "btn_save": "SAVE",
        "no_file_chosen": "No file chosen...",
        "menu_scenario": "Scenario",
        "menu_edit": "📝 Edit Scenario",
        "menu_save_preset": "💾 Save Preset",
        "menu_load_preset": "📂 Load Preset",
        "menu_view": "View",
        "menu_help": "Help",
        "menu_about": "About",
        "about_title": f"About {app_name}",
        "about_desc": "Created specifically for sound engineers\nin theaters and concert venues.",
        "btn_close": "CLOSE",
        "btn_reset": "Reset ↺",
        "reset_title": "Reset",
        "reset_prompt": "Reset all settings?",
        "start_time_label": "START TIME",
        "offset_label": "DELAY START BY (MIN):",
        "btn_start": "START",
        "btn_stop": "STOP",
        "status_ready": "READY",
        "status_start": "START!",
        "start_flag": "🏁 START:",
        "file_types_audio": "Audio files",
        "file_types_json": "JSON files",
        "err_title": "Error",
        "err_time_format": "Check time format! Use HH:MM format (e.g., 19:00).",
        "err_save": "Failed to save file:\n{}",
        "err_load": "Failed to load file:\n{}",
        "success_title": "Success",
        "success_save": "Preset saved successfully!",
        "info_about": f"Version: {version}\n\nContact Developer:\nIHOR DROZD\n{email}\n\n© 2026 {app_name}"
    }
}

CURRENT_LANG = "uk"


def _(key, *args):
    """Отримання локалізованого тексту"""
    text = LOCALES.get(CURRENT_LANG, {}).get(key, key)
    if args:
        return text.format(*args)
    return text


def resource_path(relative_path):
    """Шлях до ресурсів (необхідно для збірки через PyInstaller)"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# --- БІЗНЕС-ЛОГІКА ---

class AudioEngine:
    def __init__(self):
        pygame.mixer.init()

    # Додано параметр loops для зациклювання (loops=-1 грає нескінченно)
    def play(self, path: str, loops=0) -> bool:
        if not path or not os.path.exists(path):
            return False
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play(loops=loops)
            return True
        except pygame.error as e:
            print(f"Audio error: {e}")
            return False

    def stop(self):
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()


# --- ІНТЕРФЕЙС: РЕДАКТОР СЦЕНАРІЮ ---

class ScenarioEditor(tk.Toplevel):
    def __init__(self, parent, current_reminders, current_start_file, on_save_callback, theme):
        super().__init__(parent)
        self.title(_("scenario_settings_title"))
        self.geometry("450x400")
        self.minsize(450, 400)

        self.theme = theme
        self.configure(bg=self.theme["bg_light"])
        self.on_save = on_save_callback
        self.rows = []

        self._build_ui(current_start_file)

        for item in current_reminders:
            self.add_row(item.get("min", "5"), item.get("file", ""))

        self.update_scroll_visibility()

    def _build_ui(self, current_start_file):
        start_frame = tk.LabelFrame(
            self, text=_("start_block"), bg=self.theme["bg_light"], fg=self.theme["cyan"],
            font=("Arial", 10, "bold"), padx=10, pady=10
        )
        start_frame.pack(fill="x", padx=15, pady=10)

        self.start_file_var = tk.StringVar(value=current_start_file)
        tk.Entry(
            start_frame, textvariable=self.start_file_var, state="readonly", font=("Arial", 9)
        ).pack(side="left", fill="x", expand=True, padx=5)

        tk.Button(start_frame, text="📁", command=self.browse_start, bg="#444", fg="white").pack(side="left")

        tk.Label(
            self, text=_("current_schedule"), bg=self.theme["bg_light"],
            fg="white", font=("Arial", 10, "bold")
        ).pack(pady=(10, 0))

        container = tk.Frame(self, bg=self.theme["bg_light"])
        container.pack(fill="x", padx=15, pady=5)

        self.canvas = tk.Canvas(container, bg=self.theme["bg_light"], highlightthickness=0, height=150)
        self.scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview,
                                       style="Vertical.TScrollbar")
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.theme["bg_light"])

        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", _on_mousewheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)

        bottom_bar = tk.Frame(self, bg=self.theme["bg_light"], pady=15)
        bottom_bar.pack(fill="x", side="bottom")

        tk.Button(
            bottom_bar, text=_("btn_add"), command=self.add_row,
            bg=self.theme["pink"], fg="#555", highlightbackground=self.theme["bg_light"], relief="flat"
        ).pack(side="left", padx=20)

        tk.Button(
            bottom_bar, text=_("btn_save"), command=self.save_and_close,
            bg=self.theme["pink"], fg="#555", highlightbackground=self.theme["bg_light"], width=15,
            font=("Arial", 10, "bold")
        ).pack(side="right", padx=20)

    def update_scroll_visibility(self):
        if len(self.rows) > 5:
            self.scrollbar.pack(side="right", fill="y")
        else:
            self.scrollbar.pack_forget()

    def browse_start(self):
        file_path = filedialog.askopenfilename(filetypes=[(_("file_types_audio"), "*.mp3 *.wav")])
        if file_path:
            self.start_file_var.set(file_path)

    def add_row(self, mins="5", path=""):
        row_frame = tk.Frame(self.scrollable_frame, bg=self.theme["bg_light"], pady=5)
        row_frame.pack(fill="x", expand=True)

        minutes_entry = tk.Entry(row_frame, width=5, bg=self.theme["entry_bg"], fg=self.theme["yellow"],
                                 font=("Consolas", 12))
        minutes_entry.insert(0, mins)
        minutes_entry.pack(side="left", padx=5)

        path_var = tk.StringVar(value=path if path else _("no_file_chosen"))
        tk.Entry(row_frame, textvariable=path_var, state="readonly", font=("Arial", 9)).pack(side="left", fill="x",
                                                                                             expand=True, padx=5)

        tk.Button(row_frame, text="📁", command=lambda: self.browse_row(path_var)).pack(side="left", padx=2)

        tk.Button(
            row_frame, text="✖", fg="#C3073F", bg=self.theme["bg_light"], relief="flat",
            command=lambda: self.remove_row(row_frame, minutes_entry)
        ).pack(side="left", padx=5)

        self.rows.append((minutes_entry, path_var, row_frame))
        self.update_scroll_visibility()
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def remove_row(self, frame, entry_widget):
        frame.destroy()
        self.rows = [row for row in self.rows if row[0] != entry_widget]
        self.update_scroll_visibility()

    def browse_row(self, path_var):
        file_path = filedialog.askopenfilename(filetypes=[(_("file_types_audio"), "*.mp3 *.wav")])
        if file_path:
            path_var.set(file_path)

    def save_and_close(self):
        reminders = [{"min": row[0].get(), "file": row[1].get()} for row in self.rows]
        self.on_save(reminders, self.start_file_var.get())
        self.destroy()


# --- ІНТЕРФЕЙС: ГОЛОВНИЙ ДОДАТОК ---

class PhilaraApp:
    def __init__(self, main_root):
        self.root = main_root
        self.audio = AudioEngine()
        self.root.title(app_name)
        self.root.geometry("450x750")
        self.root.minsize(450, 700)

        self.themes = {
            "Philara Red": {"bg": "#121212", "bg_light": "#1E1E26", "entry_bg": "#2A2A2E", "accent": "#C3073F",
                            "pink": "#950740", "yellow": "#F2EB13", "cyan": "#66FCF1"},
            "Matrix Green": {"bg": "#000000", "bg_light": "#0D1117", "entry_bg": "#161B22", "accent": "#00FF41",
                             "pink": "#008F11", "yellow": "#ADFF2F", "cyan": "#00FF41"},
            "Cyber Blue": {"bg": "#0B0E14", "bg_light": "#151921", "entry_bg": "#1C212B", "accent": "#00D4FF",
                           "pink": "#005678", "yellow": "#FFE600", "cyan": "#00FFF0"}
        }

        self.current_theme_name = "Philara Red"
        self.theme = self.themes[self.current_theme_name]
        self.style = ttk.Style()
        self.style.theme_use('alt')

        self.reminders_data = []
        self.start_file_path = ""
        self.is_running = False
        self.is_test_playing = False  # Стан тестового звуку
        self.base_time = None
        self.cues = []

        self.current_scale = 1.0
        self.new_scale = 1.0

        self.root.bind("<Configure>", self._on_window_resize)

        self._create_menu()
        self.change_theme(self.current_theme_name)

    def _create_menu(self):
        self.menubar = tk.Menu(self.root)

        menu_scenario = tk.Menu(self.menubar, tearoff=0)
        menu_scenario.add_command(label=_("menu_edit"), command=self.open_editor)
        menu_scenario.add_separator()
        menu_scenario.add_command(label=_("menu_save_preset"), command=self.save_to_disk)
        menu_scenario.add_command(label=_("menu_load_preset"), command=self.load_from_disk)
        self.menubar.add_cascade(label=_("menu_scenario"), menu=menu_scenario)

        menu_view = tk.Menu(self.menubar, tearoff=0)
        for theme_name in self.themes.keys():
            menu_view.add_command(label=theme_name, command=lambda name=theme_name: self.change_theme(name))
        self.menubar.add_cascade(label=_("menu_view"), menu=menu_view)

        menu_help = tk.Menu(self.menubar, tearoff=0)
        menu_help.add_command(label=_("menu_about"), command=self.show_about)
        self.menubar.add_cascade(label=_("menu_help"), menu=menu_help)

        self.root.config(menu=self.menubar)

    def show_about(self):
        about_win = tk.Toplevel(self.root)
        about_win.title(_("about_title"))
        about_win.geometry("350x250")
        about_win.configure(bg=self.theme["bg_light"])

        tk.Label(about_win, text=app_name, font=("Arial Black", 20), bg=self.theme["bg_light"],
                 fg=self.theme["accent"]).pack(pady=(20, 5))
        tk.Label(about_win, text=_("about_desc"), font=("Arial", 10, "italic"), bg=self.theme["bg_light"],
                 fg="white").pack()

        tk.Label(about_win, text=_("info_about"), font=("Arial", 9), bg=self.theme["bg_light"], fg="#AAA",
                 justify="center").pack(pady=10)
        tk.Button(about_win, text=_("btn_close"), command=about_win.destroy, bg="#333", fg="#555", relief="flat",
                  width=10).pack()

    def change_theme(self, name: str):
        saved_time = "19:00"
        saved_offset = "0"

        if hasattr(self, 'time_entry'):
            saved_time = self.time_entry.get()
        if hasattr(self, 'offset_var'):
            saved_offset = self.offset_var.get()

        self.current_theme_name = name
        self.theme = self.themes[name]
        self.style.configure("Vertical.TScrollbar", troughcolor=self.theme["bg"], background=self.theme["accent"],
                             arrowcolor=self.theme["cyan"], bordercolor=self.theme["bg"])
        self.root.configure(bg=self.theme["bg"])

        for widget in self.root.winfo_children():
            if not isinstance(widget, tk.Menu):
                widget.destroy()

        self._build_dashboard()

        self.time_entry.delete(0, tk.END)
        self.time_entry.insert(0, saved_time)
        self.offset_var.set(saved_offset)

        self.refresh_display()
        self.update_expected_time()

        if self.is_running:
            self.btn_main.config(text=_("btn_stop"), bg="#444")

        self.is_test_playing = False  # Скидаємо стан кнопки при зміні теми

    def reset_to_defaults(self):
        if messagebox.askyesno(_("reset_title"), _("reset_prompt")):
            self.reminders_data = []
            self.start_file_path = ""
            self.audio.stop()
            self.is_test_playing = False
            self.change_theme("Philara Red")

    def play_test_tone(self):
        """Toggle (ввімкнути/вимкнути) тестового сигналу"""
        if self.is_test_playing:
            self.audio.stop()
            self.is_test_playing = False
            self.btn_test.config(bg=self.theme["accent"], fg=self.theme["bg"])
            if not self.is_running:
                self.status_label.config(text=_("status_ready"), fg=self.theme["pink"])
        else:
            test_file = resource_path("test_pink_-18db.mp3")
            if os.path.exists(test_file):
                # Запускаємо з loops=-1, щоб грало нескінченно, поки не вимкнуть
                self.audio.play(test_file, loops=-1)
                self.is_test_playing = True

                # Індикація: робимо кнопку жовтою
                self.btn_test.config(bg=self.theme["yellow"], fg="black")
                if not self.is_running:
                    self.status_label.config(text="TEST", fg=self.theme["yellow"])
            else:
                messagebox.showerror(_("err_title"), f"Файл тестового тону не знайдено:\n{test_file}")

    def _build_dashboard(self):
        self.reset_btn = tk.Button(self.root, text=_("btn_reset"), font=("Arial", int(8 * self.current_scale)),
                                   bg=self.theme["bg_light"], fg="#555", command=self.reset_to_defaults, relief="flat",
                                   padx=5)
        self.reset_btn.place(x=10, y=10)

        self.btn_test = tk.Button(self.root, text="🔊 TEST -18dB", font=("Arial", int(8 * self.current_scale), "bold"),
                                  bg=self.theme["accent"], fg=self.theme["bg"], command=self.play_test_tone,
                                  relief="flat",
                                  padx=5)
        self.btn_test.place(x=90, y=10)

        self.top_frame = tk.Frame(self.root, bg=self.theme["bg"])
        self.top_frame.pack(fill="x", pady=(40, 20))

        self.lbl_start_time = tk.Label(self.top_frame, text=_("start_time_label"),
                                       font=("Arial Black", int(10 * self.current_scale)), bg=self.theme["bg"],
                                       fg=self.theme["accent"])
        self.lbl_start_time.pack()

        self.time_entry = tk.Entry(self.top_frame, font=("Consolas", int(40 * self.current_scale)), justify="center",
                                   width=6,
                                   bg=self.theme["entry_bg"], fg=self.theme["cyan"], borderwidth=0)
        self.time_entry.pack()
        self.time_entry.insert(0, "19:00")
        self.time_entry.bind("<KeyRelease>", lambda e: self.update_expected_time())

        mid_frame = tk.Frame(self.root, bg=self.theme["bg"])
        mid_frame.pack(fill="x", padx=40, pady=15)

        self.lbl_current_schedule = tk.Label(mid_frame, text=_("current_schedule"),
                                             font=("Arial", int(9 * self.current_scale), "bold"), bg=self.theme["bg"],
                                             fg="#555")
        self.lbl_current_schedule.pack(pady=5)

        self.canvas = tk.Canvas(mid_frame, bg=self.theme["bg"], highlightthickness=0, height=150)
        self.scrollbar = ttk.Scrollbar(mid_frame, orient="vertical", command=self.canvas.yview,
                                       style="Vertical.TScrollbar")
        self.display_frame = tk.Frame(self.canvas, bg=self.theme["bg"])

        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", _on_mousewheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

        self.display_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_window = self.canvas.create_window((0, 0), window=self.display_frame, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)

        self.bot_frame = tk.Frame(self.root, bg=self.theme["bg_light"], pady=20)
        self.bot_frame.pack(fill="x", side="bottom")

        self.lbl_offset = tk.Label(self.bot_frame, text=_("offset_label"),
                                   font=("Arial Black", int(10 * self.current_scale)), bg=self.theme["bg_light"],
                                   fg=self.theme["yellow"])
        self.lbl_offset.pack()

        self.offset_var = tk.StringVar()
        self.offset_var.trace_add("write", lambda *args: self.update_expected_time())

        self.offset_entry = tk.Entry(self.bot_frame, textvariable=self.offset_var,
                                     font=("Consolas", int(24 * self.current_scale)),
                                     width=5, justify="center", bg=self.theme["entry_bg"], fg=self.theme["yellow"])
        self.offset_entry.pack(pady=5)

        self.expected_label = tk.Label(self.bot_frame, text="➔ 19:00",
                                       font=("Arial Black", int(20 * self.current_scale)), bg=self.theme["bg_light"],
                                       fg=self.theme["yellow"])
        self.expected_label.pack(pady=10)

        self.btn_main = tk.Label(
            self.bot_frame, text=_("btn_start"), font=("Arial Black", int(16 * self.current_scale)),
            bg=self.theme["pink"], fg="white", padx=60, pady=10, cursor="hand2"
        )
        self.btn_main.bind("<Button-1>", lambda e: self.toggle_playback())
        self.btn_main.pack(pady=10)

        self.status_label = tk.Label(
            self.bot_frame, text=_("status_ready"), font=("Arial Black", int(80 * self.current_scale)),
            bg=self.theme["bg_light"], fg=self.theme["pink"]
        )
        self.status_label.pack(pady=10)

        self.update_expected_time()

    def _on_window_resize(self, event):
        if event.widget == self.root:
            width = event.width
            height = event.height
            scale = min(width / 450.0, height / 750.0)
            self.new_scale = max(0.6, min(scale, 2.5))

            if hasattr(self, '_resize_timer'):
                self.root.after_cancel(self._resize_timer)
            self._resize_timer = self.root.after(100, self._apply_scale)

    def _apply_scale(self):
        if self.current_scale == self.new_scale:
            return
        self.current_scale = self.new_scale

        if hasattr(self, 'status_label') and self.status_label.winfo_exists():
            self.status_label.config(font=("Arial Black", int(80 * self.current_scale)))
            self.time_entry.config(font=("Consolas", int(40 * self.current_scale)))
            self.offset_entry.config(font=("Consolas", int(24 * self.current_scale)))
            self.expected_label.config(font=("Arial Black", int(20 * self.current_scale)))
            self.btn_main.config(font=("Arial Black", int(16 * self.current_scale)))
            self.lbl_start_time.config(font=("Arial Black", int(10 * self.current_scale)))
            self.lbl_current_schedule.config(font=("Arial", int(9 * self.current_scale), "bold"))
            self.lbl_offset.config(font=("Arial Black", int(10 * self.current_scale)))
            self.reset_btn.config(font=("Arial", int(8 * self.current_scale)))

            if hasattr(self, 'btn_test') and self.btn_test.winfo_exists():
                self.btn_test.config(font=("Arial", int(8 * self.current_scale), "bold"))

            self.refresh_display()

    def update_expected_time(self):
        try:
            raw_time = self.time_entry.get().strip()
            base = datetime.datetime.strptime(raw_time, "%H:%M")
            raw_off = self.offset_var.get().replace(',', '.').strip()
            off = float(raw_off) if raw_off else 0.0
            final_time = base + datetime.timedelta(minutes=off)
            self.expected_label.config(text=f"➔ {final_time.strftime('%H:%M')}", fg=self.theme["yellow"])
        except ValueError:
            self.expected_label.config(text="➔ --:--", fg="#555")

    def open_editor(self):
        ScenarioEditor(self.root, self.reminders_data, self.start_file_path, self.update_data, self.theme)

    def update_data(self, new_reminders: list, new_start_file: str):
        self.reminders_data = new_reminders
        self.start_file_path = new_start_file
        self.refresh_display()

    def refresh_display(self):
        for widget in self.display_frame.winfo_children():
            widget.destroy()

        start_frame = tk.Frame(self.display_frame, bg=self.theme["bg_light"], pady=5, padx=10)
        start_frame.pack(fill="x", pady=(0, 10))

        display_name = os.path.basename(self.start_file_path) if self.start_file_path else _("no_file_chosen")

        tk.Label(start_frame, text=_("start_flag"), font=("Arial", int(10 * self.current_scale), "bold"),
                 bg=self.theme["bg_light"], fg=self.theme["cyan"]).pack(side="left")
        tk.Label(start_frame, text=display_name, font=("Arial", int(10 * self.current_scale)),
                 bg=self.theme["bg_light"], fg="white").pack(side="left", padx=5)

        for item in self.reminders_data:
            item_frame = tk.Frame(self.display_frame, bg=self.theme["bg_light"], pady=8, padx=15)
            item_frame.pack(fill="x", pady=2)

            file_name = os.path.basename(item["file"]) if item["file"] and item["file"] != _(
                "no_file_chosen") else "---"

            tk.Label(item_frame, text=f"🔔 {item['min']}", font=("Arial", int(11 * self.current_scale), "bold"),
                     bg=self.theme["bg_light"], fg=self.theme["yellow"]).pack(side="left")
            tk.Label(item_frame, text=file_name, font=("Arial", int(10 * self.current_scale)),
                     bg=self.theme["bg_light"], fg="white").pack(side="left", padx=10)

        self.root.update_idletasks()
        if self.display_frame.winfo_reqheight() > self.canvas.winfo_height():
            self.scrollbar.pack(side="right", fill="y")
        else:
            self.scrollbar.pack_forget()

    def toggle_playback(self):
        if not self.is_running:
            self.start_countdown()
        else:
            self.stop_countdown()

    def start_countdown(self):
        try:
            now = datetime.datetime.now()
            raw_time = self.time_entry.get().strip()
            parsed_time = datetime.datetime.strptime(raw_time, "%H:%M").time()
            self.base_time = datetime.datetime.combine(now.date(), parsed_time)

            if self.base_time < now:
                self.base_time += datetime.timedelta(days=1)

            self.cues = []
            for item in self.reminders_data:
                if item["file"] and os.path.exists(item["file"]):
                    try:
                        m = float(item["min"].replace(',', '.'))
                        cue_time = self.base_time - datetime.timedelta(minutes=m)
                        self.cues.append({"time": cue_time, "file": item["file"], "done": False})
                    except ValueError:
                        continue

            self.is_running = True
            self.btn_main.config(text=_("btn_stop"), bg="#444")
            self.tick()
        except ValueError:
            messagebox.showerror(_("err_title"), _("err_time_format"))

    def stop_countdown(self):
        self.is_running = False
        self.audio.stop()
        self.btn_main.config(text=_("btn_start"), bg=self.theme["pink"])
        self.status_label.config(text=_("status_ready"), fg=self.theme["pink"])

        # Скидаємо індикацію тесту при зупинці сценарію
        self.is_test_playing = False
        if hasattr(self, 'btn_test') and self.btn_test.winfo_exists():
            self.btn_test.config(bg=self.theme["accent"], fg=self.theme["bg"])

    def tick(self):
        if not self.is_running:
            return

        now = datetime.datetime.now()
        for cue in self.cues:
            if not cue["done"] and now >= cue["time"]:
                self.audio.play(cue["file"])
                cue["done"] = True

                # Якщо грав тест, перебиваємо його і скидаємо колір кнопки
                self.is_test_playing = False
                if hasattr(self, 'btn_test') and self.btn_test.winfo_exists():
                    self.btn_test.config(bg=self.theme["accent"], fg=self.theme["bg"])

        try:
            off_str = self.offset_var.get().replace(',', '.').strip().replace(' ', '')
            off = float(off_str) if off_str else 0.0
        except ValueError:
            off = 0.0

        target_time = self.base_time + datetime.timedelta(minutes=off)
        time_diff = (target_time - now).total_seconds()

        if time_diff > 0:
            minutes, seconds = divmod(int(time_diff), 60)
            self.status_label.config(text=f"{minutes:02d}:{seconds:02d}", fg=self.theme["cyan"])
            self.root.after(1000, self.tick)
        else:
            self.status_label.config(text=_("status_start"), fg=self.theme["accent"])
            if self.start_file_path:
                self.audio.play(self.start_file_path)
            self.is_running = False
            self.btn_main.config(text=_("btn_start"), bg=self.theme["pink"])

            # Скидаємо кнопку тесту, коли спрацьовує фінал
            self.is_test_playing = False
            if hasattr(self, 'btn_test') and self.btn_test.winfo_exists():
                self.btn_test.config(bg=self.theme["accent"], fg=self.theme["bg"])

    def save_to_disk(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[(_("file_types_json"), "*.json")])
        if file_path:
            data = {"reminders": self.reminders_data, "start_file": self.start_file_path,
                    "theme": self.current_theme_name}
            try:
                with open(file_path, 'w', encoding='utf-8') as file:
                    json.dump(data, file, ensure_ascii=False, indent=4)
                messagebox.showinfo(_("success_title"), _("success_save"))
            except Exception as e:
                messagebox.showerror(_("err_title"), _("err_save", e))

    def load_from_disk(self):
        file_path = filedialog.askopenfilename(filetypes=[(_("file_types_json"), "*.json")])
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                self.update_data(data.get("reminders", []), data.get("start_file", ""))
                if "theme" in data and data["theme"] in self.themes:
                    self.change_theme(data["theme"])
            except Exception as e:
                messagebox.showerror(_("err_title"), _("err_load", e))


