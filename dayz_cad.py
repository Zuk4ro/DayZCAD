import tkinter as tk
from tkinter import simpledialog, filedialog, messagebox
import json
import math
from PIL import Image, ImageTk, ImageGrab, ImageFilter, ImageEnhance

class DayZBaseCAD:
    def __init__(self, root):
        self.root = root
        self.root.title("DayZ Base Planner 2D")
        self.root.geometry("1320x840")

        # Ustawienia skali: 40 pikseli = 1 metr (20 pikseli = 0.5 metra)
        self.px_per_meter = 40
        self.grid_step = 20  # 0.5m
        self.snap_enabled = tk.BooleanVar(value=True)
        self.show_legend = tk.BooleanVar(value=True)
        self.show_grid = tk.BooleanVar(value=True)
        self.dark_mode = tk.BooleanVar(value=False)

        # Stan narzędzi
        self.current_tool = tk.StringVar(value="wall_dayz")
        self.base_title = tk.StringVar(value="Projekt Bazy (np. Garaż)")
        
        self.items = []
        self.start_x = None
        self.start_y = None
        self.preview_ids = []

        # Zmienne dla obrazu tła (Import + Rozmycie + Przyciemnienie)
        self.bg_image_orig = None
        self.bg_image_tk = None
        self.bg_scale = 1.0
        self.bg_blur = tk.IntVar(value=0)
        self.bg_dim = tk.DoubleVar(value=1.0)  # 1.0 = pełna jasność, 0.3 = przyciemnione

        self.setup_ui()
        self.apply_theme()

    def get_theme(self):
        if self.dark_mode.get():
            return {
                "canvas_bg": "#1a1d24",
                "panel_bg": "#22262f",
                "panel_fg": "#ecf0f1",
                "panel_sub": "#95a5a6",
                "btn_bg": "#2c313c",
                "btn_select": "#3b4252",
                "grid_major": "#2f3542",
                "grid_minor": "#22262f",
                "grid_text": "#57606f",
                "text_main": "#f1f2f6",
                "wall_building": "#dfe4ea",
                "block_fill": "#3d4452",
                "block_outline": "#a4b0be",
                "stairs_fill": "#4b5563",
                "status_bg": "#15181e",
                "status_fg": "#bdc3c7",
                "sep": "#374151"
            }
        else:
            return {
                "canvas_bg": "#ffffff",
                "panel_bg": "#ecf0f1",
                "panel_fg": "#2c3e50",
                "panel_sub": "#7f8c8d",
                "btn_bg": "#ffffff",
                "btn_select": "#d5dbdb",
                "grid_major": "#dcdde1",
                "grid_minor": "#f1f2f6",
                "grid_text": "#a4b0be",
                "text_main": "#000000",
                "wall_building": "#000000",
                "block_fill": "#808080",
                "block_outline": "#000000",
                "stairs_fill": "#bdc3c7",
                "status_bg": "#f8f9fa",
                "status_fg": "#2c3e50",
                "sep": "#bdc3c7"
            }

    def setup_ui(self):
        # --- GÓRNY PASEK ---
        self.top_bar = tk.Frame(self.root, bg="#2c3e50", pady=6, padx=10)
        self.top_bar.pack(side=tk.TOP, fill=tk.X)

        tk.Label(self.top_bar, text="Nazwa bazy:", bg="#2c3e50", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        title_entry = tk.Entry(self.top_bar, textvariable=self.base_title, width=20, font=("Arial", 10))
        title_entry.pack(side=tk.LEFT, padx=(5, 10))
        title_entry.bind("<KeyRelease>", lambda e: self.redraw_all())

        tk.Checkbutton(self.top_bar, text="Przyciągaj (0.5m)", variable=self.snap_enabled,
                       bg="#2c3e50", fg="white", selectcolor="#34495e", activebackground="#2c3e50",
                       activeforeground="white").pack(side=tk.LEFT, padx=5)

        tk.Checkbutton(self.top_bar, text="Siatka", variable=self.show_grid, command=self.redraw_all,
                       bg="#2c3e50", fg="white", selectcolor="#34495e", activebackground="#2c3e50",
                       activeforeground="white").pack(side=tk.LEFT, padx=5)

        tk.Checkbutton(self.top_bar, text="Legenda", variable=self.show_legend, command=self.redraw_all,
                       bg="#2c3e50", fg="white", selectcolor="#34495e", activebackground="#2c3e50",
                       activeforeground="white").pack(side=tk.LEFT, padx=5)

        tk.Checkbutton(self.top_bar, text="🌙 Tryb ciemny", variable=self.dark_mode, command=self.apply_theme,
                       bg="#2c3e50", fg="#f1c40f", font=("Arial", 9, "bold"), selectcolor="#34495e",
                       activebackground="#2c3e50", activeforeground="#f1c40f").pack(side=tk.LEFT, padx=8)

        # Przyciski po prawej stronie
        tk.Button(self.top_bar, text="Wyczyść", command=self.clear_all, bg="#c0392b", fg="white", relief=tk.FLAT, padx=8).pack(side=tk.RIGHT, padx=3)
        tk.Button(self.top_bar, text="Cofnij", command=self.undo, bg="#7f8c8d", fg="white", relief=tk.FLAT, padx=8).pack(side=tk.RIGHT, padx=3)
        tk.Button(self.top_bar, text="Eksportuj PNG", command=self.export_png, bg="#8e44ad", fg="white", font=("Arial", 9, "bold"), relief=tk.FLAT, padx=10).pack(side=tk.RIGHT, padx=3)
        tk.Button(self.top_bar, text="Wczytaj JSON", command=self.load_project, bg="#2980b9", fg="white", relief=tk.FLAT, padx=8).pack(side=tk.RIGHT, padx=3)
        tk.Button(self.top_bar, text="Zapisz JSON", command=self.save_project, bg="#27ae60", fg="white", relief=tk.FLAT, padx=8).pack(side=tk.RIGHT, padx=3)
        tk.Button(self.top_bar, text="Tło (Obraz)", command=self.import_bg_image, bg="#d35400", fg="white", relief=tk.FLAT, padx=8).pack(side=tk.RIGHT, padx=3)

        # --- LEWY PANEL NARZĘDZI ---
        self.tool_panel = tk.Frame(self.root, width=240, padx=10, pady=10)
        self.tool_panel.pack(side=tk.LEFT, fill=tk.Y)
        self.tool_panel.pack_propagate(False)

        self.lbl_elements = tk.Label(self.tool_panel, text="ELEMENTY DAYZ", font=("Arial", 10, "bold"))
        self.lbl_elements.pack(anchor="w", pady=(0, 5))

        tools = [
            ("🟧 Ściana (Pomarańczowa)", "wall_dayz", "#e67e22"),
            ("🟥 Brama + Kod (Bordowa)", "gate_dayz", "#c0392b"),
            ("⬛ Mur budynku (Kontur)", "building_line", "#7f8c8d"),
            ("⬜ Bryła budynku (Wypełn.)", "building_block", "#7f8c8d"),
            ("🪜 Schody", "stairs", "#95a5a6"),
            ("📝 Notatka / Etykieta", "text", "#3498db"),
        ]

        self.tool_buttons = []
        for label, val, color in tools:
            rb = tk.Radiobutton(
                self.tool_panel, text=label, variable=self.current_tool, value=val,
                indicatoron=False, fg=color, font=("Arial", 10, "bold"),
                pady=7, anchor="w", padx=10, relief=tk.GROOVE
            )
            rb.pack(fill=tk.X, pady=3)
            self.tool_buttons.append(rb)

        # Kontrola podkładu (tła) + Rozmycie
        self.sep1 = tk.Frame(self.tool_panel, height=2)
        self.sep1.pack(fill=tk.X, pady=10)
        
        self.lbl_bg = tk.Label(self.tool_panel, text="TŁO / OBRAZ Z ROZMYCIEM", font=("Arial", 9, "bold"))
        self.lbl_bg.pack(anchor="w")
        
        self.bg_btn_frame = tk.Frame(self.tool_panel)
        self.bg_btn_frame.pack(fill=tk.X, pady=4)
        tk.Button(self.bg_btn_frame, text="Skala +", command=lambda: self.scale_bg(1.1), width=10).pack(side=tk.LEFT, padx=1)
        tk.Button(self.bg_btn_frame, text="Skala -", command=lambda: self.scale_bg(0.9), width=10).pack(side=tk.LEFT, padx=1)

        self.lbl_blur = tk.Label(self.tool_panel, text="Rozmycie tła (Blur):", font=("Arial", 8))
        self.lbl_blur.pack(anchor="w", pady=(4, 0))
        self.blur_slider = tk.Scale(self.tool_panel, from_=0, to=25, orient=tk.HORIZONTAL, variable=self.bg_blur,
                                    command=lambda e: self.redraw_all(), showvalue=True, highlightthickness=0)
        self.blur_slider.pack(fill=tk.X)

        self.lbl_dim = tk.Label(self.tool_panel, text="Jasność tła (Kontrast):", font=("Arial", 8))
        self.lbl_dim.pack(anchor="w", pady=(2, 0))
        self.dim_slider = tk.Scale(self.tool_panel, from_=0.2, to=1.0, resolution=0.05, orient=tk.HORIZONTAL,
                                   variable=self.bg_dim, command=lambda e: self.redraw_all(), showvalue=True, highlightthickness=0)
        self.dim_slider.pack(fill=tk.X)

        tk.Button(self.tool_panel, text="Usuń obraz tła", command=self.remove_bg, bg="#7f8c8d", fg="white", relief=tk.FLAT).pack(fill=tk.X, pady=(6, 0))

        # Podsumowanie materiałów
        self.sep2 = tk.Frame(self.tool_panel, height=2)
        self.sep2.pack(fill=tk.X, pady=10)
        
        self.lbl_summary = tk.Label(self.tool_panel, text="PODSUMOWANIE BAZY", font=("Arial", 10, "bold"))
        self.lbl_summary.pack(anchor="w")
        
        self.stats_label = tk.Label(self.tool_panel, text="", justify=tk.LEFT, font=("Arial", 9))
        self.stats_label.pack(anchor="w", pady=5)

        # --- OBSZAR ROBOCZY (CANVAS) ---
        self.canvas = tk.Canvas(self.root, cursor="crosshair", highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # --- DOLNY PASEK STATUSU ---
        self.status_bar = tk.Label(self.root, text="Gotowy | Pozycja: 0.0m, 0.0m", bd=1, relief=tk.SUNKEN, anchor=tk.W, padx=10)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Zdarzenia myszy i klawiatury
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Configure>", lambda e: self.redraw_all())
        self.root.bind("<Control-z>", lambda e: self.undo())

    def apply_theme(self):
        t = self.get_theme()
        self.canvas.config(bg=t["canvas_bg"])
        self.tool_panel.config(bg=t["panel_bg"])
        self.bg_btn_frame.config(bg=t["panel_bg"])
        self.status_bar.config(bg=t["status_bg"], fg=t["status_fg"])
        
        for lbl in (self.lbl_elements, self.lbl_bg, self.lbl_summary):
            lbl.config(bg=t["panel_bg"], fg=t["panel_fg"])
        for lbl in (self.lbl_blur, self.lbl_dim, self.stats_label):
            lbl.config(bg=t["panel_bg"], fg=t["panel_sub"])
        for sep in (self.sep1, self.sep2):
            sep.config(bg=t["sep"])
        for slider in (self.blur_slider, self.dim_slider):
            slider.config(bg=t["panel_bg"], fg=t["panel_fg"], troughcolor=t["btn_bg"])
        for rb in self.tool_buttons:
            rb.config(bg=t["btn_bg"], selectcolor=t["btn_select"], activebackground=t["btn_select"])

        self.redraw_all()

    # --- IMPORT I EKSPORT ---
    def import_bg_image(self):
        path = filedialog.askopenfilename(
            title="Wybierz obraz tła lub rzutu budynku",
            filetypes=[("Obrazy", "*.png *.jpg *.jpeg *.bmp *.webp")]
        )
        if path:
            self.bg_image_orig = Image.open(path).convert("RGB")
            self.bg_scale = 1.0
            self.redraw_all()

    def scale_bg(self, factor):
        if self.bg_image_orig:
            self.bg_scale *= factor
            self.redraw_all()

    def remove_bg(self):
        self.bg_image_orig = None
        self.bg_image_tk = None
        self.redraw_all()

    def export_png(self):
        path = filedialog.asksaveasfilename(
            title="Zapisz plan bazy jako obraz PNG",
            defaultextension=".png",
            filetypes=[("Obraz PNG", "*.png")]
        )
        if not path:
            return

        was_grid_visible = self.show_grid.get()
        self.show_grid.set(False)
        self.redraw_all()
        self.root.update()

        x = self.canvas.winfo_rootx()
        y = self.canvas.winfo_rooty()
        w = x + self.canvas.winfo_width()
        h = y + self.canvas.winfo_height()

        img = ImageGrab.grab(bbox=(x, y, w, h))
        img.save(path, "PNG")

        self.show_grid.set(was_grid_visible)
        self.redraw_all()
        messagebox.showinfo("Eksport zakończony", f"Zapisano obraz projektu w:\n{path}")

    # --- LOGIKA RYSOWANIA ---
    def snap(self, val):
        if self.snap_enabled.get():
            return round(val / self.grid_step) * self.grid_step
        return val

    def px_to_m(self, px):
        return px / self.px_per_meter

    def draw_background_image(self):
        if not self.bg_image_orig:
            return
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        new_w = max(10, int(self.bg_image_orig.width * self.bg_scale))
        new_h = max(10, int(self.bg_image_orig.height * self.bg_scale))
        
        img = self.bg_image_orig.resize((new_w, new_h), Image.Resampling.LANCZOS)

        # Zastosuj rozmycie (GaussianBlur)
        blur_radius = self.bg_blur.get()
        if blur_radius > 0:
            img = img.filter(ImageFilter.GaussianBlur(radius=blur_radius))

        # Zastosuj przyciemnienie / jasność
        dim_factor = self.bg_dim.get()
        if dim_factor < 1.0:
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(dim_factor)

        self.bg_image_tk = ImageTk.PhotoImage(img)
        self.canvas.create_image(w // 2, h // 2, image=self.bg_image_tk, anchor="center", tags="bg")

    def draw_grid(self):
        if not self.show_grid.get():
            return
        t = self.get_theme()
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        for x in range(0, w, self.grid_step):
            is_meter = (x % self.px_per_meter == 0)
            color = t["grid_major"] if is_meter else t["grid_minor"]
            self.canvas.create_line(x, 0, x, h, fill=color, tags="grid")
            if is_meter and x > 0:
                self.canvas.create_text(x + 2, 10, text=f"{int(x/self.px_per_meter)}m", fill=t["grid_text"], font=("Arial", 7), anchor="w", tags="grid")

        for y in range(0, h, self.grid_step):
            is_meter = (y % self.px_per_meter == 0)
            color = t["grid_major"] if is_meter else t["grid_minor"]
            self.canvas.create_line(0, y, w, y, fill=color, tags="grid")
            if is_meter and y > 0:
                self.canvas.create_text(4, y + 2, text=f"{int(y/self.px_per_meter)}m", fill=t["grid_text"], font=("Arial", 7), anchor="nw", tags="grid")

    def draw_header_and_legend(self):
        t = self.get_theme()
        w = self.canvas.winfo_width()
        self.canvas.create_text(30, 35, text=self.base_title.get(), font=("Arial", 24, "bold"), fill=t["text_main"], anchor="w", tags="ui")

        if self.show_legend.get() and w > 300:
            lx = w - 180
            ly = 30
            gate_color = "#a51d24" if self.dark_mode.get() else "#800000"
            self.canvas.create_rectangle(lx, ly, lx + 28, ly + 28, fill=gate_color, outline=t["text_main"], width=2, tags="ui")
            self.canvas.create_text(lx + 38, ly + 14, text="- Brama", font=("Arial", 12), fill=t["text_main"], anchor="w", tags="ui")
            self.canvas.create_rectangle(lx, ly + 38, lx + 28, ly + 66, fill="#e67e22", outline=t["text_main"], width=2, tags="ui")
            self.canvas.create_text(lx + 38, ly + 52, text="- Ściana", font=("Arial", 12), fill=t["text_main"], anchor="w", tags="ui")

    def on_mouse_move(self, event):
        x, y = self.snap(event.x), self.snap(event.y)
        self.status_bar.config(text=f"Pozycja: {self.px_to_m(x):.1f} m, {self.px_to_m(y):.1f} m | Skala: 1 kratka = 0.5 m")

    def on_mouse_down(self, event):
        self.start_x = self.snap(event.x)
        self.start_y = self.snap(event.y)

        if self.current_tool.get() == "text":
            txt = simpledialog.askstring("Etykieta", "Wpisz tekst (np. Namiot, Beczki):")
            if txt:
                self.items.append({
                    "type": "text",
                    "x1": self.start_x, "y1": self.start_y,
                    "text": txt
                })
                self.redraw_all()
            self.start_x = None

    def on_mouse_drag(self, event):
        if self.start_x is None:
            return
        t = self.get_theme()
        cur_x = self.snap(event.x)
        cur_y = self.snap(event.y)

        for pid in self.preview_ids:
            self.canvas.delete(pid)
        self.preview_ids.clear()

        tool = self.current_tool.get()
        dist_m = math.hypot(self.px_to_m(cur_x - self.start_x), self.px_to_m(cur_y - self.start_y))

        if tool == "wall_dayz":
            pid = self.canvas.create_line(self.start_x, self.start_y, cur_x, cur_y, fill="#e67e22", width=6, capstyle=tk.ROUND)
            self.preview_ids.append(pid)
        elif tool == "gate_dayz":
            gate_color = "#a51d24" if self.dark_mode.get() else "#800000"
            pid = self.canvas.create_line(self.start_x, self.start_y, cur_x, cur_y, fill=gate_color, width=7, capstyle=tk.ROUND)
            self.preview_ids.append(pid)
        elif tool == "building_line":
            pid = self.canvas.create_line(self.start_x, self.start_y, cur_x, cur_y, fill=t["wall_building"], width=4)
            self.preview_ids.append(pid)
        elif tool == "building_block":
            pid = self.canvas.create_rectangle(self.start_x, self.start_y, cur_x, cur_y, fill=t["block_fill"], outline=t["block_outline"], width=3)
            self.preview_ids.append(pid)
        elif tool == "stairs":
            pid = self.canvas.create_rectangle(self.start_x, self.start_y, cur_x, cur_y, fill=t["stairs_fill"], outline=t["block_outline"], width=2)
            self.preview_ids.append(pid)

        if tool in ("wall_dayz", "gate_dayz", "building_line"):
            tid = self.canvas.create_text(cur_x + 12, cur_y - 12, text=f"{dist_m:.1f} m", fill="#3498db", font=("Arial", 9, "bold"))
            self.preview_ids.append(tid)
            self.status_bar.config(text=f"Długość: {dist_m:.1f} m ({dist_m/3.0:.1f}x standardowa ściana DayZ)")
        elif tool in ("building_block", "stairs"):
            w_m = abs(self.px_to_m(cur_x - self.start_x))
            h_m = abs(self.px_to_m(cur_y - self.start_y))
            tid = self.canvas.create_text(cur_x + 12, cur_y - 12, text=f"{w_m:.1f}m x {h_m:.1f}m", fill="#3498db", font=("Arial", 9, "bold"))
            self.preview_ids.append(tid)

    def on_mouse_up(self, event):
        if self.start_x is None:
            return
        end_x = self.snap(event.x)
        end_y = self.snap(event.y)

        for pid in self.preview_ids:
            self.canvas.delete(pid)
        self.preview_ids.clear()

        if self.start_x == end_x and self.start_y == end_y:
            self.start_x = None
            return

        tool = self.current_tool.get()
        item = {
            "type": tool,
            "x1": self.start_x, "y1": self.start_y,
            "x2": end_x, "y2": end_y
        }

        if tool == "gate_dayz":
            code = simpledialog.askstring("Kod do bramy", "Podaj 4- lub 6-cyfrowy kod do zamka (opcjonalnie):")
            if code:
                item["code"] = code

        self.items.append(item)
        self.start_x = None
        self.redraw_all()

    def render_item(self, item):
        t = self.get_theme()
        item_type = item["type"]
        x1, y1 = item["x1"], item["y1"]
        x2, y2 = item.get("x2", x1), item.get("y2", y1)

        if item_type == "building_block":
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=t["block_fill"], outline=t["block_outline"], width=3)
        elif item_type == "stairs":
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=t["stairs_fill"], outline=t["block_outline"], width=2)
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            self.canvas.create_text(cx, cy, text="Schody", fill="#e74c3c", font=("Arial", 9, "bold"))
        elif item_type == "building_line":
            self.canvas.create_line(x1, y1, x2, y2, fill=t["wall_building"], width=4, capstyle=tk.PROJECTING)
        elif item_type == "wall_dayz":
            self.canvas.create_line(x1, y1, x2, y2, fill="#e67e22", width=6, capstyle=tk.ROUND)
        elif item_type == "gate_dayz":
            gate_color = "#a51d24" if self.dark_mode.get() else "#800000"
            self.canvas.create_line(x1, y1, x2, y2, fill=gate_color, width=7, capstyle=tk.ROUND)
            if "code" in item and item["code"]:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                px, py = mx + 35, my - 45
                self.canvas.create_line(mx, my, px, py, px + 95, py, fill=t["text_main"], width=2)
                self.canvas.create_text(px + 5, py - 12, text=f"Kod: {item['code']}", font=("Arial", 10, "bold"), anchor="w", fill=t["text_main"])
        elif item_type == "text":
            self.canvas.create_text(x1, y1, text=item["text"], font=("Arial", 11, "bold"), fill=t["text_main"], anchor="w")

    def update_stats(self):
        wall_m = 0.0
        gate_m = 0.0
        gate_count = 0
        wall_count = 0

        for it in self.items:
            if it["type"] in ("wall_dayz", "gate_dayz"):
                dist = math.hypot(self.px_to_m(it["x2"] - it["x1"]), self.px_to_m(it["y2"] - it["y1"]))
                if it["type"] == "wall_dayz":
                    wall_m += dist
                    wall_count += 1
                else:
                    gate_m += dist
                    gate_count += 1

        est_kits = math.ceil((wall_m + gate_m) / 3.0)
        stats = (
            f"Ściany: {wall_count} szt. ({wall_m:.1f} m)\n"
            f"Bramy: {gate_count} szt. ({gate_m:.1f} m)\n"
            f"Razem długość: {wall_m + gate_m:.1f} m\n"
            f"Szac. zestawy (Fence Kit): ~{est_kits}"
        )
        self.stats_label.config(text=stats)

    def redraw_all(self):
        self.canvas.delete("all")
        self.draw_background_image()
        self.draw_grid()
        
        layer_order = ["building_block", "stairs", "building_line", "wall_dayz", "gate_dayz", "text"]
        for layer in layer_order:
            for item in self.items:
                if item["type"] == layer:
                    self.render_item(item)

        self.draw_header_and_legend()
        self.update_stats()

    def undo(self):
        if self.items:
            self.items.pop()
            self.redraw_all()

    def clear_all(self):
        if messagebox.askyesno("Potwierdzenie", "Wyczyścić cały projekt?"):
            self.items.clear()
            self.redraw_all()

    def save_project(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("Plik projektu DayZ", "*.json")])
        if path:
            data = {"title": self.base_title.get(), "items": self.items}
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Zapisano", "Projekt został zapisany.")

    def load_project(self):
        path = filedialog.askopenfilename(filetypes=[("Plik projektu DayZ", "*.json")])
        if path:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.base_title.set(data.get("title", "Projekt Bazy"))
            self.items = data.get("items", [])
            self.redraw_all()

if __name__ == "__main__":
    root = tk.Tk()
    app = DayZBaseCAD(root)
    root.mainloop()