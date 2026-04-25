import tkinter as tk
from tkinter import colorchooser, ttk
import json
import os
import math
import random

# ==========================================
# 🎨 SYSTEM THEME DETECTION
# ==========================================
def get_win_theme():
    try:
        import winreg
        registry = winreg.ConnectRegistry(None, winreg.HKEY_CURRENT_USER)
        key = winreg.OpenKey(registry, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        return "light" if value == 1 else "dark"
    except:
        return "light"

WIN_MODE = get_win_theme()

# ==========================================
# 🎨 DEFAULT THEMES
# ==========================================
DEFAULT_THEMES = {
    "0": {
        "name": "Classic Pill",
        "width": 22, "height": 16, "radius": 8, "alpha": 0.9, "shape": "pill",
        "bg": "#1c1c1c" if WIN_MODE == "dark" else "#fefefe",
        "text": "#ffffff" if WIN_MODE == "dark" else "#1a1a1a",
        "border": "#444444" if WIN_MODE == "dark" else "#d1d1d1",
        "count": "#00e5ff" if WIN_MODE == "dark" else "#1a73e8",
        "anim": "pulse", "border_width": 1,
        "menu_bg": "#1c1c1c" if WIN_MODE == "dark" else "#fefefe",
        "menu_hover": "#333333" if WIN_MODE == "dark" else "#f0f0f0",
        "menu_border": "#444444" if WIN_MODE == "dark" else "#d1d1d1",
        "font_family": "Arial", "font_weight": "normal", "ripple": True,
        "count_size": 9, "count_style": "brackets"
    },
    "1": {
        "name": "Neon Square",
        "width": 26, "height": 26, "radius": 4, "alpha": 1.0, "shape": "square",
        "bg": "#050a15", "text": "#00f2ff", "border": "#00f2ff", "count": "#ff007f",
        "anim": "neon_glow", "border_width": 2,
        "menu_bg": "#050a15", "menu_hover": "#0a1f33", "menu_border": "#00f2ff",
        "font_family": "Segoe UI", "font_weight": "bold", "ripple": True
    },
    "2": {
        "name": "Liquid Gold",
        "width": 28, "height": 28, "radius": 14, "alpha": 0.95, "shape": "circle",
        "bg": "#111111", "text": "#ffcc00", "border": "#ffcc00", "count": "#ffffff",
        "anim": "liquid_pulse", "border_width": 1,
        "menu_bg": "#111111", "menu_hover": "#222222", "menu_border": "#ffcc00",
        "font_family": "Georgia", "font_weight": "normal", "ripple": False
    },
    "3": {
        "name": "Cyber Phantom",
        "width": 24, "height": 24, "radius": 0, "alpha": 0.85, "shape": "diamond",
        "bg": "#000000", "text": "#ff00ff", "border": "#00ffff", "count": "#00ffff",
        "anim": "glitch", "border_width": 1,
        "menu_bg": "#000000", "menu_hover": "#1a001a", "menu_border": "#ff00ff",
        "font_family": "Courier", "font_weight": "bold", "ripple": True
    },
    "4": {
        "name": "Snow White",
        "width": 24, "height": 18, "radius": 9, "alpha": 0.95, "shape": "pill",
        "bg": "#ffffff", "text": "#333333", "border": "#eeeeee", "count": "#1a73e8",
        "anim": "pulse", "border_width": 1,
        "menu_bg": "#ffffff", "menu_hover": "#f8f9fa", "menu_border": "#dee2e6",
        "font_family": "Inter", "font_weight": "normal", "ripple": True
    },
    "5": {
        "name": "Soft Minimal",
        "width": 22, "height": 22, "radius": 11, "alpha": 0.9, "shape": "circle",
        "bg": "#f0f0f0", "text": "#555555", "border": "#cccccc", "count": "#ff4444",
        "anim": "pulse", "border_width": 1,
        "menu_bg": "#f0f0f0", "menu_hover": "#e0e0e0", "menu_border": "#cccccc",
        "font_family": "Arial", "font_weight": "normal", "ripple": False
    },
    "6": {
        "name": "Business Blue",
        "width": 26, "height": 20, "radius": 4, "alpha": 1.0, "shape": "square",
        "bg": "#1a73e8", "text": "#ffffff", "border": "#174ea6", "count": "#ffffff",
        "anim": "pulse", "border_width": 1,
        "menu_bg": "#1a73e8", "menu_hover": "#174ea6", "menu_border": "#ffffff",
        "font_family": "Segoe UI", "font_weight": "bold", "ripple": True
    },
    "7": {
        "name": "Matrix Green",
        "width": 22, "height": 22, "radius": 0, "alpha": 0.8, "shape": "square",
        "bg": "#000000", "text": "#00ff00", "border": "#00ff00", "count": "#00ff00",
        "anim": "glitch", "border_width": 1,
        "menu_bg": "#000000", "menu_hover": "#003300", "menu_border": "#00ff00",
        "font_family": "Courier", "font_weight": "normal", "ripple": True
    }
}

THEME_FILE = "themes.json"

def load_themes():
    themes = DEFAULT_THEMES.copy()
    if os.path.exists(THEME_FILE):
        try:
            with open(THEME_FILE, 'r') as f:
                saved = json.load(f)
                # Merge saved data with defaults to ensure new keys exist
                for k, v in saved.items():
                    if k in themes:
                        themes[k].update(v)
                    else:
                        themes[k] = v
        except: pass
    return themes

def save_themes(themes):
    with open(THEME_FILE, 'w') as f:
        json.dump(themes, f, indent=4)

# ==========================================
# 🛠️ THEME EDITOR GUI
# ==========================================
class ThemeEditor:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Typer Theme Studio")
        self.root.geometry("800x600")
        self.root.configure(bg="#121212")
        
        self.themes = load_themes()
        self.current_theme_id = "1"
        self.current_data = self.themes[self.current_theme_id].copy()
        
        self.setup_ui()
        self.update_preview()
        self.animate()

    def setup_ui(self):
        # Left Panel (Controls)
        left_wrapper = tk.Frame(self.root, bg="#1e1e1e", width=420)
        left_wrapper.pack(side="left", fill="y", padx=10, pady=10)
        left_wrapper.pack_propagate(False)

        # Scrollbar & Canvas for Scrolling
        self.controls_canvas = tk.Canvas(left_wrapper, bg="#1e1e1e", highlightthickness=0, width=400)
        self.scrollbar = ttk.Scrollbar(left_wrapper, orient="vertical", command=self.controls_canvas.yview)
        self.scrollable_frame = tk.Frame(self.controls_canvas, bg="#1e1e1e", width=380)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.controls_canvas.configure(
                scrollregion=self.controls_canvas.bbox("all")
            )
        )

        self.controls_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.controls_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.controls_canvas.pack(side="left", fill="both", expand=True)

        # Mouse wheel support
        def _on_mousewheel(event):
            self.controls_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.controls_canvas.bind_all("<MouseWheel>", _on_mousewheel)

        tk.Label(self.scrollable_frame, text="THEME CONTROLS", font=("Arial", 14, "bold"), bg="#1e1e1e", fg="#00f2ff").pack(pady=10)

        # Theme Selector
        tk.Label(self.scrollable_frame, text="Select Theme Slot:", bg="#1e1e1e", fg="white").pack(anchor="w", padx=20)
        self.theme_selector = ttk.Combobox(self.scrollable_frame, values=list(self.themes.keys()))
        self.theme_selector.set(self.current_theme_id)
        self.theme_selector.pack(fill="x", padx=20, pady=5)
        self.theme_selector.bind("<<ComboboxSelected>>", self.on_theme_change)

        # Content Frame
        content_frame = tk.Frame(self.scrollable_frame, bg="#1e1e1e")
        content_frame.pack(fill="both", expand=True, padx=10)

        # Bubble Settings
        bubble_frame = tk.LabelFrame(content_frame, text=" BUBBLE STYLE ", bg="#1e1e1e", fg="#555")
        bubble_frame.pack(fill="x", pady=10)
        
        self.create_slider(scroll_panel=bubble_frame, label="Width", key="width", min_v=10, max_v=100)
        self.create_slider(scroll_panel=bubble_frame, label="Height", key="height", min_v=10, max_v=100)
        self.create_slider(scroll_panel=bubble_frame, label="Corner Softness", key="radius", min_v=0, max_v=50)
        self.create_slider(scroll_panel=bubble_frame, label="Opacity (Alpha)", key="alpha", min_v=0.1, max_v=1.0, resolution=0.05)
        self.create_slider(scroll_panel=bubble_frame, label="Border Weight", key="border_width", min_v=0, max_v=10)

        # Color Buttons (Bubble)
        color_frame = tk.Frame(bubble_frame, bg="#1e1e1e")
        color_frame.pack(fill="x", pady=10)
        self.btn_bg = tk.Button(color_frame, text="Ball BG", command=lambda: self.pick_color("bg"), bg=self.current_data["bg"], fg=self.get_contrast_col(self.current_data["bg"]))
        self.btn_bg.pack(side="left", expand=True, padx=2)
        self.btn_border = tk.Button(color_frame, text="Ball Border", command=lambda: self.pick_color("border"), bg=self.current_data["border"], fg=self.get_contrast_col(self.current_data["border"]))
        self.btn_border.pack(side="left", expand=True, padx=2)

        # Dropdowns
        tk.Label(bubble_frame, text="Shape:", bg="#1e1e1e", fg="white").pack(anchor="w")
        self.shape_var = tk.StringVar(value=self.current_data["shape"])
        shape_menu = ttk.Combobox(bubble_frame, textvariable=self.shape_var, values=["pill", "square", "circle", "diamond"])
        shape_menu.pack(fill="x", pady=5)
        shape_menu.bind("<<ComboboxSelected>>", lambda e: self.update_data("shape", self.shape_var.get()))

        tk.Label(bubble_frame, text="Animation Style:", bg="#1e1e1e", fg="white").pack(anchor="w")
        self.anim_var = tk.StringVar(value=self.current_data["anim"])
        anim_menu = ttk.Combobox(bubble_frame, textvariable=self.anim_var, values=["pulse", "neon_glow", "liquid_pulse", "glitch"])
        anim_menu.pack(fill="x", pady=5)
        anim_menu.bind("<<ComboboxSelected>>", lambda e: self.update_data("anim", self.anim_var.get()))

        # Menu Settings
        menu_frame = tk.LabelFrame(content_frame, text=" MENU STYLE ", bg="#1e1e1e", fg="#555")
        menu_frame.pack(fill="x", pady=10)

        # Color Buttons (Menu)
        m_color_frame = tk.Frame(menu_frame, bg="#1e1e1e")
        m_color_frame.pack(fill="x", pady=10)
        self.btn_m_bg = tk.Button(m_color_frame, text="Menu BG", command=lambda: self.pick_color("menu_bg"), bg=self.current_data["menu_bg"], fg=self.get_contrast_col(self.current_data["menu_bg"]))
        self.btn_m_bg.pack(side="left", expand=True, padx=2)
        self.btn_m_border = tk.Button(m_color_frame, text="Menu Border", command=lambda: self.pick_color("menu_border"), bg=self.current_data["menu_border"], fg=self.get_contrast_col(self.current_data["menu_border"]))
        self.btn_m_border.pack(side="left", expand=True, padx=2)
        self.btn_m_hover = tk.Button(m_color_frame, text="Hover Color", command=lambda: self.pick_color("menu_hover"), bg=self.current_data["menu_hover"], fg=self.get_contrast_col(self.current_data["menu_hover"]))
        self.btn_m_hover.pack(side="left", expand=True, padx=2)
        self.btn_m_count = tk.Button(m_color_frame, text="Count Col", command=lambda: self.pick_color("count"), bg=self.current_data["count"], fg=self.get_contrast_col(self.current_data["count"]))
        self.btn_m_count.pack(side="left", expand=True, padx=2)

        # Font & Text
        tk.Label(menu_frame, text="Font Family:", bg="#1e1e1e", fg="white").pack(anchor="w")
        self.font_var = tk.StringVar(value=self.current_data.get("font_family", "Arial"))
        font_menu = ttk.Combobox(menu_frame, textvariable=self.font_var, values=["Arial", "Segoe UI", "Inter", "Verdana", "Courier", "Georgia"])
        font_menu.pack(fill="x", pady=5)
        font_menu.bind("<<ComboboxSelected>>", lambda e: self.update_data("font_family", self.font_var.get()))

        tk.Label(menu_frame, text="Font Weight:", bg="#1e1e1e", fg="white").pack(anchor="w")
        self.weight_var = tk.StringVar(value=self.current_data.get("font_weight", "normal"))
        weight_menu = ttk.Combobox(menu_frame, textvariable=self.weight_var, values=["normal", "bold"])
        weight_menu.pack(fill="x", pady=5)
        weight_menu.bind("<<ComboboxSelected>>", lambda e: self.update_data("font_weight", self.weight_var.get()))

        # Count Indicator Styling
        tk.Label(menu_frame, text="Count Number Style:", bg="#1e1e1e", fg="white").pack(anchor="w")
        self.count_style_var = tk.StringVar(value=self.current_data.get("count_style", "brackets"))
        count_style_menu = ttk.Combobox(menu_frame, textvariable=self.count_style_var, values=["brackets", "circle", "none"])
        count_style_menu.pack(fill="x", pady=5)
        count_style_menu.bind("<<ComboboxSelected>>", lambda e: self.update_data("count_style", self.count_style_var.get()))

        self.create_slider(scroll_panel=menu_frame, label="Count Font Size", key="count_size", min_v=6, max_v=14)

        # Ripple Toggle
        self.ripple_var = tk.BooleanVar(value=self.current_data.get("ripple", True))
        tk.Checkbutton(menu_frame, text="Enable Click Ripple Effect", variable=self.ripple_var, 
                       command=lambda: self.update_data("ripple", self.ripple_var.get()),
                       bg="#1e1e1e", fg="white", selectcolor="#333", activebackground="#1e1e1e").pack(anchor="w", pady=5)


        # Save & Reset Buttons
        btn_frame = tk.Frame(self.scrollable_frame, bg="#1e1e1e")
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Button(btn_frame, text="SAVE THEME", command=self.save_current_theme, bg="#00f2ff", fg="black", font=("Arial", 9, "bold")).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(btn_frame, text="RESET", command=self.reset_to_default, bg="#444", fg="white", font=("Arial", 9)).pack(side="left", expand=True, fill="x", padx=2)

        # Right Panel (Preview)
        right_panel = tk.Frame(self.root, bg="#0a0a0a")
        right_panel.pack(side="right", fill="both", expand=True)

        tk.Label(right_panel, text="LIVE PREVIEW", font=("Arial", 14, "bold"), bg="#0a0a0a", fg="#ff007f").pack(pady=10)
        
        self.preview_canvas = tk.Canvas(right_panel, width=300, height=300, bg="#0a0a0a", highlightthickness=0)
        self.preview_canvas.place(relx=0.5, rely=0.5, anchor="center")
        
        self.preview_ball = None
        self.pulse_val = 0

    def create_slider(self, scroll_panel, label, key, min_v, max_v, resolution=1):
        frame = tk.Frame(scroll_panel, bg="#1e1e1e")
        frame.pack(fill="x", pady=5)
        tk.Label(frame, text=label, bg="#1e1e1e", fg="#ccc", font=("Arial", 9)).pack(anchor="w")
        s = tk.Scale(frame, from_=min_v, to=max_v, orient="horizontal", bg="#1e1e1e", fg="white", 
                     highlightthickness=0, troughcolor="#333", resolution=resolution,
                     command=lambda v: self.update_data(key, float(v)))
        s.set(self.current_data.get(key, min_v))
        s.pack(fill="x")
        setattr(self, f"slider_{key}", s)

    def on_theme_change(self, event):
        self.current_theme_id = self.theme_selector.get()
        self.current_data = self.themes[self.current_theme_id].copy()
        # Update all sliders and menus
        self.slider_width.set(self.current_data["width"])
        self.slider_height.set(self.current_data["height"])
        self.slider_radius.set(self.current_data["radius"])
        self.slider_alpha.set(self.current_data["alpha"])
        self.slider_border_width.set(self.current_data.get("border_width", 1))
        self.shape_var.set(self.current_data["shape"])
        self.anim_var.set(self.current_data["anim"])
        self.font_var.set(self.current_data.get("font_family", "Arial"))
        self.weight_var.set(self.current_data.get("font_weight", "normal"))
        self.count_style_var.set(self.current_data.get("count_style", "brackets"))
        self.slider_count_size.set(self.current_data.get("count_size", 9))
        self.ripple_var.set(self.current_data.get("ripple", True))
        self.update_button_colors()
        self.update_preview()

    def update_data(self, key, value):
        self.current_data[key] = value
        self.update_preview()

    def pick_color(self, key):
        color = colorchooser.askcolor(title=f"Choose {key} color", initialcolor=self.current_data[key])
        if color[1]:
            self.current_data[key] = color[1]
            self.update_preview()
            self.update_button_colors()

    def get_contrast_col(self, hex_col):
        """Returns white or black based on hex color luminance."""
        try:
            hex_col = hex_col.lstrip('#')
            r, g, b = tuple(int(hex_col[i:i+2], 16) for i in (0, 2, 4))
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
            return "white" if lum < 0.5 else "black"
        except: return "white"

    def update_button_colors(self):
        """Updates the background color of the pickers to show current color."""
        self.btn_bg.config(bg=self.current_data["bg"], fg=self.get_contrast_col(self.current_data["bg"]))
        self.btn_border.config(bg=self.current_data["border"], fg=self.get_contrast_col(self.current_data["border"]))
        self.btn_m_bg.config(bg=self.current_data["menu_bg"], fg=self.get_contrast_col(self.current_data["menu_bg"]))
        self.btn_m_border.config(bg=self.current_data["menu_border"], fg=self.get_contrast_col(self.current_data["menu_border"]))
        self.btn_m_hover.config(bg=self.current_data["menu_hover"], fg=self.get_contrast_col(self.current_data["menu_hover"]))
        self.btn_m_count.config(bg=self.current_data["count"], fg=self.get_contrast_col(self.current_data["count"]))

    def update_preview(self):
        self.preview_canvas.delete("all")
        
        # --- BUBBLE PREVIEW ---
        w, h = self.current_data["width"] * 3, self.current_data["height"] * 3
        cx, cy = 60, 60 # Move bubble to top left of preview
        x1, y1 = cx - w//2, cy - h//2
        x2, y2 = cx + w//2, cy + h//2
        r = self.current_data["radius"] * 3
        
        shape = self.current_data["shape"]
        bw = self.current_data.get("border_width", 1) * 2
        bg = self.current_data["bg"]
        bc = self.current_data["border"]
        
        if shape == "pill":
            pts = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2, x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
            self.preview_ball = self.preview_canvas.create_polygon(pts, fill=bg, outline=bc, width=bw, smooth=True)
        elif shape == "square":
            self.preview_ball = self.preview_canvas.create_rectangle(x1, y1, x2, y2, fill=bg, outline=bc, width=bw)
        elif shape == "circle":
            self.preview_ball = self.preview_canvas.create_oval(x1, y1, x2, y2, fill=bg, outline=bc, width=bw)
        elif shape == "diamond":
            pts = [cx, y1, x2, cy, cx, y2, x1, cy]
            self.preview_ball = self.preview_canvas.create_polygon(pts, fill=bg, outline=bc, width=bw)

        # Typing dots in bubble
        for i in range(3):
            self.preview_canvas.create_oval(cx-10+(i*10), cy-2, cx-10+(i*10)+4, cy+2, fill=self.current_data["text"], outline="", tags="wave_dots")

        # --- MENU PREVIEW ---
        # Drawing a small mock menu
        mx, my = 40, 120 # Menu top position
        mw, mh = 180, 110 # Menu size
        mr = 10
        
        m_bg = self.current_data.get("menu_bg", "#1c1c1c")
        m_bc = self.current_data.get("menu_border", "#444444")
        m_hover = self.current_data.get("menu_hover", "#333333")
        m_font = self.current_data.get("font_family", "Arial")
        m_weight = self.current_data.get("font_weight", "normal")
        m_text_col = self.current_data["text"]
        
        # Menu Backdrop
        pts_m = [mx+mr, my, mx+mw-mr, my, mx+mw, my, mx+mw, my+mr, mx+mw, my+mh-mr, mx+mw, my+mh, mx+mw-mr, my+mh, mx+mr, my+mh, mx, my+mh, mx, my+mh-mr, mx, my+mr, mx, my]
        self.preview_canvas.create_polygon(pts_m, fill=m_bg, outline=m_bc, width=1, smooth=True)
        
        # Items
        items = ["⚡ My Vault", "Direct Message", "Phrases"]
        c_style = self.current_data.get("count_style", "brackets")
        c_size = self.current_data.get("count_size", 9)
        c_col = self.current_data["count"]
        
        for i, itm in enumerate(items):
            iy = my + 15 + (i * 30)
            if i == 1: # Simulated Hover
                self.preview_canvas.create_rectangle(mx+10, iy-12, mx+mw-10, iy+15, fill=m_hover, outline="")
            
            self.preview_canvas.create_text(mx+20, iy, text=itm, anchor="w", fill=m_text_col, font=(m_font, 9, m_weight))
            if i == 1:
                self.preview_canvas.create_text(mx+mw-20, iy, text="›", anchor="e", fill="#999")
            if i == 0: # With count
                 txt = "[5]"
                 if c_style == "circle": txt = "(5)"
                 elif c_style == "none": txt = "5"
                 self.preview_canvas.create_text(mx+mw-40, iy, text=txt, anchor="e", fill=c_col, font=(m_font, int(c_size), "bold"))

    def animate(self):
        self.pulse_val += 0.1
        anim = self.current_data["anim"]
        
        if self.preview_ball:
            if anim == "neon_glow":
                glow = 0.5 + 0.5 * math.sin(self.pulse_val * 4)
                # Just flickering the outline for preview
                self.preview_canvas.itemconfig(self.preview_ball, outline=self.current_data["border"] if glow > 0.5 else "#000")
            elif anim == "glitch":
                if random.random() < 0.1:
                    dx, dy = random.randint(-3, 3), random.randint(-3, 3)
                    self.preview_canvas.move(self.preview_ball, dx, dy)
                    self.root.after(50, lambda: self.preview_canvas.move(self.preview_ball, -dx, -dy))
        
        self.root.after(50, self.animate)

    def reset_to_default(self):
        if self.current_theme_id in DEFAULT_THEMES:
            if tk.messagebox.askyesno("Reset", f"Are you sure you want to reset Theme {self.current_theme_id} to defaults?"):
                self.current_data = DEFAULT_THEMES[self.current_theme_id].copy()
                self.on_theme_change(None) # Refresh UI

    def save_current_theme(self):
        self.themes[self.current_theme_id] = self.current_data
        save_themes(self.themes)
        tk.messagebox.showinfo("Success", f"Theme {self.current_theme_id} saved successfully!\nRestart human_typer.py to see changes.")

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    from tkinter import messagebox
    editor = ThemeEditor()
    editor.run()
