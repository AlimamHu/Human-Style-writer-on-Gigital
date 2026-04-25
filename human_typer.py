import time
from datetime import datetime
import random
import threading
import os
import math
import json
import pyautogui
import pyperclip
import tkinter as tk
import re
import argparse
from pynput import keyboard, mouse

# ==========================================
# 📊 DATA PERSISTENCE
# ==========================================
def load_messages():
    """Loads messages from external JSON file."""
    path = "messages.json"
    default = {
        "Direct 1": {
            "en": "Hey 👋 are you open to getting more customers online?",
            "hi_en": "Hey 👋 kya aap online aur customers lana chahte ho?",
            "hi": "नमस्ते 👋 क्या आप ऑनलाइन और ग्राहक पाना चाहते हैं?"
        }
    }
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(default, f, indent=4, ensure_ascii=False)
        return default
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return default

def save_messages():
    """Saves updated message counts to JSON."""
    try:
        with open("messages.json", 'w', encoding='utf-8') as f:
            json.dump(MESSAGES, f, indent=4, ensure_ascii=False)
    except:
        pass

MESSAGES = load_messages()

# ==========================================
# 📋 HISTORY PERSISTENCE
# ==========================================
def load_history():
    """Loads copy history from JSON."""
    path = "history.json"
    if not os.path.exists(path):
        return []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_history(history):
    """Saves copy history to JSON, capped at 40 items."""
    try:
        with open("history.json", 'w', encoding='utf-8') as f:
            json.dump(history[:40], f, indent=4, ensure_ascii=False)
    except:
        pass

HISTORY = load_history()

# ==========================================
# 🎨 SYSTEM THEME DETECTION
# ==========================================
def get_win_theme():
    """Detects if Windows is in Light or Dark mode."""
    try:
        import winreg
        registry = winreg.ConnectRegistry(None, winreg.HKEY_CURRENT_USER)
        key = winreg.OpenKey(registry, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        return "light" if value == 1 else "dark"
    except:
        return "light"

# ==========================================
# 🎨 THEME CONFIGURATION
# ==========================================
parser = argparse.ArgumentParser()
parser.add_argument("--theme", type=int, default=0, help="Theme index (0-3)")
args, unknown = parser.parse_known_args()

SELECTED_THEME_ID = args.theme
WIN_THEME = get_win_theme()

# ==========================================
# 🛡️ STEALTH CONFIGURATION
# ==========================================
HOTKEY = '<ctrl>+<alt>+h'       # Trigger key
STOP_HOTKEY = '<esc>'          # Emergency stop key

# Timing & Speed
CHAR_DELAY_BASE = (0.02, 0.05)   # Base delay between letters
BURST_CHANCE = 0.3               # Chance to enter a "fast typing" burst
FATIGUE_FACTOR = 0.001           # Delay increase per typed character

# Mistake Logic
MISTAKE_CHANCE = 0.015           # 1.5% chance of a typo
ADJACENCY_MAP = {
    'q': 'was', 'w': 'qeasd', 'e': 'wsdrf', 'r': 'edftg', 't': 'rfghy', 
    'y': 'tghju', 'u': 'yhjki', 'i': 'ujklo', 'o': 'iklp', 'p': 'ol',
    'a': 'qwsz', 's': 'qwedaxz', 'd': 'werfsxc', 'f': 'ertdgcv', 'g': 'rtyfhvb',
    'h': 'tyugjbn', 'j': 'yuihknm', 'k': 'uiojl m', 'l': 'iopk',
    'z': 'asx', 'x': 'zsdc', 'c': 'xdfv', 'v': 'cfgb', 'b': 'vghn', 'n': 'bhjm', 'm': 'njk'
}

# ==========================================
# 🎨 GUI CONFIGURATION (Dynamic Theme)
# ==========================================
FONT_MAIN = ("Inter", "Segoe UI Variable Display", "Segoe UI", "Arial")

# Theme Definitions & Persistence
def load_external_themes():
    # Base defaults
    themes = {
        0: { # Classic Pill (Default)
            "width": 22, "height": 16, "radius": 8, "alpha": 0.9, "shape": "pill",
            "bg": "#1c1c1c" if WIN_THEME == "dark" else "#fefefe",
            "text": "#ffffff" if WIN_THEME == "dark" else "#1a1a1a",
            "border": "#444444" if WIN_THEME == "dark" else "#d1d1d1",
            "count": "#00e5ff" if WIN_THEME == "dark" else "#1a73e8",
            "anim": "pulse", "border_width": 1,
            "menu_bg": "#1c1c1c" if WIN_THEME == "dark" else "#fefefe",
            "menu_hover": "#333333" if WIN_THEME == "dark" else "#f0f0f0",
            "menu_border": "#444444" if WIN_THEME == "dark" else "#d1d1d1",
            "font_family": "Arial", "font_weight": "normal", "ripple": True
        }
    }
    
    path = "themes.json"
    if os.path.exists(path):
        try:
            with open(path, 'r') as f:
                saved = json.load(f)
                for k, v in saved.items():
                    kid = int(k)
                    if kid in themes:
                        themes[kid].update(v)
                    else:
                        themes[kid] = v
        except: pass
    
    # Ensure all slots are filled if not present in saved
    return themes

THEMES = load_external_themes()
T = THEMES.get(SELECTED_THEME_ID, THEMES[0])

GUI_WIDTH = T["width"]
GUI_HEIGHT = T["height"]
GUI_RADIUS = T["radius"]
GUI_Y_OFFSET = 30
GUI_ALPHA = float(T["alpha"])

COLOR_BG = T["bg"]
COLOR_TEXT = T["text"]
COLOR_BORDER = T["border"]
COLOR_COUNT = T["count"]
BORDER_WEIGHT = T.get("border_width", 1)

# Menu Specifics from Theme
M_BG = T.get("menu_bg", "#1c1c1c" if WIN_THEME == "dark" else "#fefefe")
M_HOVER = T.get("menu_hover", "#333333" if WIN_THEME == "dark" else "#f0f0f0")
M_BORDER = T.get("menu_border", "#444444" if WIN_THEME == "dark" else "#d1d1d1")
M_FONT = T.get("font_family", FONT_MAIN[0])
M_WEIGHT = T.get("font_weight", "normal")
RIPPLE_ON = T.get("ripple", True)
C_STYLE = T.get("count_style", "brackets")
C_SIZE = int(T.get("count_size", 9))

COLOR_HOVER_BG = M_HOVER
COLOR_SUB_BG = T.get("menu_bg", "#252525" if WIN_THEME == "dark" else "#f9f9f9")
COLOR_READY = "#8e9c93"        
COLOR_ARMED = "#fbbf24"        
COLOR_TYPING = "#f87171"       
COLOR_OUTLINE = COLOR_BORDER

# ==========================================
# 🖱️ HUMAN MOUSE ENGINE (Bezier Curves)
# ==========================================
def move_mouse_human(tx, ty, speed=0.5):
    """Moves mouse to (tx, ty) using natural Bezier curves."""
    x1, y1 = pyautogui.position()
    # Random control point for curve
    cx = x1 + (tx - x1) * random.uniform(0.1, 0.4) + random.randint(-50, 50)
    cy = y1 + (ty - y1) * random.uniform(0.6, 0.9) + random.randint(-50, 50)
    
    steps = random.randint(15, 30)
    for i in range(steps + 1):
        t = i / steps
        # Quadratic Bezier Formula
        nx = (1-t)**2 * x1 + 2*(1-t)*t * cx + t**2 * tx
        ny = (1-t)**2 * y1 + 2*(1-t)*t * cy + t**2 * ty
        pyautogui.moveTo(nx, ny)
        time.sleep(random.uniform(0.001, 0.01))

# ==========================================
# 🎭 AI VARIATION GENERATOR (Local Engine)
# ==========================================
VAR_MAP = {
    "Hey": ["Hi", "Hello", "Hey there", "Hii"],
    "Hi": ["Hey", "Hello", "Greetings"],
    "quick": ["short", "small", "small", "fast"],
    "question": ["ask", "thought", "query"],
    "website": ["site", "page", "online presence"],
    "business": ["work", "company", "setup"],
    "customers": ["leads", "clients", "people"],
    "growing": ["increasing", "scaling", "boosting"],
}

def ai_variate(text):
    """Slightly mutates text to avoid pattern detection."""
    words = text.split()
    new_words = []
    for w in words:
        clean_w = w.strip("?,.!")
        if clean_w in VAR_MAP and random.random() < 0.4:
            varied = random.choice(VAR_MAP[clean_w])
            new_words.append(w.replace(clean_w, varied))
        else:
            new_words.append(w)
    
    result = " ".join(new_words)
    # Randomly shuffle emojis if present
    if "👋" in result and random.random() < 0.3:
        result = result.replace("👋", "") + " 👋"
    return result

# ==========================================
# ⚙️ HUMAN ENGINE
# ==========================================
stop_typing = False
is_active = False
kb_controller = keyboard.Controller() # Unicode-aware typing

def get_typo(char):
    """Returns a keyboard-adjacent character if available."""
    char = char.lower()
    if char in ADJACENCY_MAP:
        return random.choice(ADJACENCY_MAP[char])
    return random.choice('abcdefghijklmnopqrstuvwxyz')

def wait_for_click():
    """Blocks until the user clicks anywhere on the screen."""
    clicked = threading.Event()
    def on_click(x, y, button, pressed):
        if pressed:
            clicked.set()
            return False # Stop listener
    with mouse.Listener(on_click=on_click) as listener:
        listener.join()

def human_type(text, update_ui_cb):
    """Types text with advanced stealth and fatigue simulation (Unicode Support)."""
    global stop_typing, is_active
    
    update_ui_cb(COLOR_ARMED)
    wait_for_click()
    
    time.sleep(0.3)
    is_active = True
    stop_typing = False
    update_ui_cb(COLOR_TYPING)
    
    typed_count = 0
    in_burst = False
    burst_remaining = 0
    time.sleep(random.uniform(0.5, 1.5))

    for char in text:
        if stop_typing: break
        
        # Typos (Only for ASCII to keep it realistic)
        if random.random() < MISTAKE_CHANCE and char.isascii() and char.isalpha():
            wrong_char = get_typo(char)
            kb_controller.type(wrong_char)
            time.sleep(random.uniform(0.1, 0.25))
            pyautogui.press('backspace')
            time.sleep(random.uniform(0.05, 0.15))

        # Core Unicode Typing
        kb_controller.type(char)
        typed_count += 1

        if not in_burst and random.random() < BURST_CHANCE:
            in_burst = True
            burst_remaining = random.randint(3, 8)
        
        if in_burst:
            delay = random.uniform(0.01, 0.03)
            burst_remaining -= 1
            if burst_remaining <= 0: in_burst = False
        else:
            delay = random.uniform(*CHAR_DELAY_BASE)
        
        delay += (typed_count * FATIGUE_FACTOR)
        if char in '.,!?': delay += random.uniform(0.3, 0.7)
        elif char == ' ': delay += random.uniform(0.05, 0.12)
        elif char == '\n': delay += random.uniform(0.5, 1.2)
        time.sleep(delay)
    
    is_active = False
    update_ui_cb(COLOR_READY)
    
    # Human Flourish: Move mouse slightly after finishing
    try:
        mx, my = pyautogui.position()
        move_mouse_human(mx + random.randint(-15, 15), my + random.randint(-15, 15))
    except:
        pass

def start_typing_thread(update_ui_cb, custom_text=None):
    """Triggers the typing logic."""
    global is_active
    if is_active: return

    text = custom_text if custom_text else pyperclip.paste()
    if text:
        threading.Thread(target=human_type, args=(text, update_ui_cb), daemon=True).start()

# ==========================================
# 💡 TOOLTIP SYSTEM
# ==========================================
class Tooltip:
    def __init__(self, widget, target_id=None):
        self.widget = widget
        self.target_id = target_id
        self.msg = ""
        self.tip_window = None
        
        if target_id: # Canvas tag
            self.widget.tag_bind(self.target_id, "<Enter>", self.show_tip, add="+")
            self.widget.tag_bind(self.target_id, "<Leave>", self.hide_tip, add="+")
        else: # Standard widget
            self.widget.bind("<Enter>", self.show_tip, add="+")
            self.widget.bind("<Leave>", self.hide_tip, add="+")

    def show_tip(self, event=None):
        if self.tip_window or not self.msg: return
        
        if self.target_id:
            bbox = self.widget.bbox(self.target_id)
        else:
            bbox = (0, 0, self.widget.winfo_width(), self.widget.winfo_height())
            
        if not bbox: return
        
        # Position right of the menu item
        root_x = self.widget.winfo_rootx()
        root_y = self.widget.winfo_rooty()
        x = bbox[2] + root_x + 25
        y = bbox[1] + root_y - 5
        
        # Fast Creation
        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.attributes("-topmost", True)
        tw.config(bg="black")
        tw.wm_attributes("-transparentcolor", "black")

        pad_x, pad_y = 12, 8
        max_w = 200
        
        # Speed measurement: Use a hidden label just once
        lbl = tk.Label(tw, text=self.msg, font=(FONT_MAIN[0], 9), wraplength=max_w, justify="left")
        w = lbl.winfo_reqwidth() + (pad_x * 2)
        h = lbl.winfo_reqheight() + (pad_y * 2)
        lbl.destroy()

        tw.wm_geometry(f"{w}x{h}+{x}+{y}")
        
        canvas = tk.Canvas(tw, width=w, height=h, bg="black", highlightthickness=0)
        canvas.pack()
        
        # Smooth Rounded Background
        r = 10
        pts = [2+r, 2, 2+r, 2, w-2-r, 2, w-2-r, 2, w-2, 2, w-2, 2+r, w-2, 2+r, w-2, h-2-r, w-2, h-2-r, w-2, h-2, w-2-r, h-2, w-2-r, h-2, 2+r, h-2, 2+r, h-2, 2, h-2, 2, h-2-r, 2, h-2-r, 2, 2+r, 2, 2+r, 2, 2]
        canvas.create_polygon(pts, fill=COLOR_BG, outline=COLOR_BORDER, smooth=True)
        
        canvas.create_text(pad_x, pad_y, text=self.msg, anchor="nw", 
                          fill=COLOR_TEXT, font=(FONT_MAIN[0], 9), width=max_w)

    def hide_tip(self, event=None):
        if self.tip_window:
            try:
                self.tip_window.destroy()
            except:
                pass
            self.tip_window = None

# ==========================================
# 🎨 PREMIUM FLOAT GUI
# ==========================================
class FloatingTrigger:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Typer")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", GUI_ALPHA)
        self.root.config(bg='black')
        self.root.wm_attributes("-transparentcolor", "black")

        # Menu Window (Container)
        self.menu_visible = False
        self.menu_win = tk.Toplevel(self.root)
        self.menu_win.overrideredirect(True)
        self.menu_win.attributes("-topmost", True)
        self.menu_win.attributes("-alpha", 0.0) # Hidden initially
        self.menu_win.config(bg=M_BG)

        self.setup_menu()

        # Ball Window
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.pad = 20
        c_width = int(GUI_WIDTH + self.pad)
        c_height = int(GUI_HEIGHT + self.pad)
        self.x = int((screen_width // 2) - (c_width // 2))
        self.y = int(screen_height - c_height - GUI_Y_OFFSET)
        self.root.geometry(f"{c_width}x{c_height}+{self.x}+{self.y}")

        self.canvas = tk.Canvas(self.root, width=c_width, height=c_height, bg='black', 
                               highlightthickness=0, cursor="hand2")
        self.canvas.pack()

        self.ball = self.draw_theme_shape(self.pad//2, self.pad//2, 
                                        self.pad//2 + GUI_WIDTH, self.pad//2 + GUI_HEIGHT, 
                                        GUI_RADIUS, fill=COLOR_READY, outline=COLOR_OUTLINE, width=BORDER_WEIGHT)
        
        self.typing_text = self.canvas.create_text(c_width//2, c_height//2 + 15, 
                                                 text="", fill=COLOR_TYPING, font=("Arial", 8))
        
        self.canvas.bind("<Enter>", self.show_menu)
        self.canvas.bind("<Leave>", self.hide_menu_delayed)
        self.canvas.bind("<Button-1>", lambda e: self.on_ball_click())

        self.pulse_val = 0
        self.dot_count = 0
        self.hide_job = None  # Initialize timer state
        self.animate()

    def setup_menu(self):
        """Initializes the top-level menu with a scrollable Recent section."""
        self.menu_items = []
        self.all_submenus = []
        
        self.menu_win.config(bg="black")
        self.menu_win.wm_attributes("-transparentcolor", "black")

        mw = 240
        recent_h = 130 if HISTORY else 0
        
        outreach_data = MESSAGES.get('outreach', {})
        my_custom_vault = outreach_data.get('message', {})
        standard_outreach = {k: v for k, v in outreach_data.items() if k != "message"}
        
        top_groups = [
            ("📅 Current Date & Time", "__DATETIME__"),
            ("⚡ My Custom Vault", my_custom_vault),
            ("Direct Message Writer", standard_outreach)
        ]
        for cat_name, phrases in MESSAGES.get('phrases', {}).items():
            top_groups.append((cat_name, phrases))
            
        main_menu_h = (len(top_groups) * 40) + 20
        total_h = main_menu_h + (recent_h + 40 if HISTORY else 0)
        
        self.menu_bg = tk.Canvas(self.menu_win, width=mw, height=total_h, bg=M_BG, highlightthickness=0)
        self.menu_bg.pack()
        self.draw_pill(2, 2, mw-2, total_h-2, 12, fill=M_BG, outline=M_BORDER, canvas=self.menu_bg)

        curr_y = 10
        
        if HISTORY:
            self.menu_bg.create_text(20, curr_y + 10, text="🕒 RECENT (Scroll for more)", 
                                   fill=COLOR_COUNT, font=(M_FONT, 8, "bold"), anchor="w")
            curr_y += 25
            
            # Recent items container
            self.recent_canvas = tk.Canvas(self.menu_bg, width=mw-20, height=recent_h, 
                                          bg=M_BG, highlightthickness=0)
            self.menu_bg.create_window(10, curr_y, window=self.recent_canvas, anchor="nw")
            
            self.recent_inner = tk.Frame(self.recent_canvas, bg=M_BG)
            self.recent_canvas.create_window(0, 0, window=self.recent_inner, anchor="nw", width=mw-20)
            
            for item_text in HISTORY:
                short_text = (item_text[:28] + '...') if len(item_text) > 28 else item_text
                f = tk.Frame(self.recent_inner, bg=M_BG, height=30)
                f.pack_propagate(False)
                f.pack(fill="x", pady=1)
                
                lbl = tk.Label(f, text=short_text, bg=M_BG, fg=COLOR_TEXT, 
                               font=(M_FONT, 9), anchor="w", padx=10)
                lbl.pack(fill="both", expand=True)
                
                def on_e(e, flap=f, lab=lbl):
                    self.cancel_hide()
                    flap.config(bg=M_HOVER)
                    lab.config(bg=M_HOVER)
                def on_l(e, flap=f, lab=lbl):
                    flap.config(bg=M_BG)
                    lab.config(bg=M_BG)
                
                lbl.bind("<Enter>", on_e)
                lbl.bind("<Leave>", on_l)
                lbl.bind("<Button-1>", lambda e, txt=item_text: self.select_msg(txt))
                
                tip = Tooltip(lbl)
                tip.msg = item_text
            
            self.recent_inner.update_idletasks()
            self.recent_canvas.config(scrollregion=self.recent_canvas.bbox("all"))
            
            def _on_mw(event):
                self.recent_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            
            self.recent_canvas.bind("<Enter>", lambda e: self.recent_canvas.bind_all("<MouseWheel>", _on_mw))
            self.recent_canvas.bind("<Leave>", lambda e: (self.recent_canvas.unbind_all("<MouseWheel>"), self.hide_menu_delayed()))
            
            curr_y += recent_h + 10
            self.menu_bg.create_line(20, curr_y, mw-20, curr_y, fill=M_BORDER)
            curr_y += 10

        self.menu_bg.bind("<Enter>", lambda e: self.cancel_hide())
        self.menu_bg.bind("<Leave>", self.hide_menu_delayed)

        for i, (name, data) in enumerate(top_groups):
            self._add_menu_item(self.menu_bg, name, data, i, 1, self.menu_win, start_y=curr_y)

    def _ripple(self, canvas, x, y, color):
        """Creates a smooth ripple expansion animation."""
        if not RIPPLE_ON: return
        r = 2
        circle = canvas.create_oval(x-r, y-r, x+r, y+r, outline=color, width=2)
        def expand(radius):
            if radius > 100:
                canvas.delete(circle)
                return
            canvas.coords(circle, x-radius, y-radius, x+radius, y+radius)
            # Fade out
            alpha = max(0, 255 - int(radius * 2.5))
            # Tkinter doesn't support alpha per-object easily, so we just expand and delete
            self.root.after(10, lambda: expand(radius + 4))
        expand(r)

    def _add_menu_item(self, canvas, label, content, index, level, current_win, start_y=10):
        mw = canvas.winfo_reqwidth()
        oy = start_y + (index * 40)
        
        h = self.draw_pill(8, oy-2, mw-8, oy+32, 8, fill=M_BG, outline="", canvas=canvas)
        t = canvas.create_text(20, oy+15, text=label, anchor="w", fill=COLOR_TEXT, 
                              font=(M_FONT, 10, M_WEIGHT))
        
        # Display Count if exists
        count_val = None
        if isinstance(content, dict) and "count" in content:
            count_val = content["count"]
            txt = f"[{count_val}]"
            if C_STYLE == "circle": txt = f"({count_val})"
            elif C_STYLE == "none": txt = f"{count_val}"
            
            canvas.create_text(mw-55, oy+15, text=txt, anchor="e", fill=COLOR_COUNT, font=(M_FONT, C_SIZE, "bold"), tags=f"cnt_{label}")

        is_template = False
        if isinstance(content, str) and "[" in content and "]" in content:
            is_template = True
            
        # Smart Logic for Vault: Check if it's a standard outreach OR a custom flat list
        std_langs = {"en", "hi", "hi_en"}
        is_dict = isinstance(content, dict)
        is_std_outreach = is_dict and all(k in std_langs or k == "count" for k in content.keys())
        is_custom_vault = is_dict and any(k not in std_langs and k != "count" for k in content.keys())

        if is_template or (is_dict and not (is_std_outreach or is_custom_vault)):
            # Deep Category (has submenus)
            canvas.create_text(mw-20, oy+15, text="›", anchor="e", fill="#999", font=(FONT_MAIN[0], 10))
            
            sub_data = {}
            if is_template:
                sub_data = {cat: {s: re.sub(r"\[.*?\]", s, content) for s in s_list} 
                            for cat, s_list in MESSAGES.get('services', {}).items()}
            else:
                sub_data = content

            sub_win = self._create_submenu(sub_data, level + 1, label)
            item_info = {'level': level, 'h': h, 's': sub_win, 'c': canvas}
            
            def on_e(e, d=item_info, w=current_win):
                self.cancel_hide()
                self._show_submenu(d, w)
            canvas.tag_bind(h, "<Enter>", on_e)
            canvas.tag_bind(t, "<Enter>", on_e)
            self.menu_items.append(item_info)
        else:
            # Leaf Node (Outreach languages, Custom Vault items, or string)
            if is_std_outreach:
                # Traditional Outreach Sub-options
                sub_data = {"English": content["en"], "Hinglish": content.get("hi_en", ""), "Hindi": content.get("hi", "")}
                sub_win = self._create_submenu(sub_data, level + 1, label)
                item_info = {'level': level, 'h': h, 's': sub_win, 'c': canvas}
                def on_e(e, d=item_info, w=current_win):
                    self.cancel_hide()
                    self._show_submenu(d, w)
                canvas.tag_bind(h, "<Enter>", on_e)
                canvas.tag_bind(t, "<Enter>", on_e)
                self.menu_items.append(item_info)
            elif is_custom_vault:
                # New Vault Logic: List every custom variate (en1, en2, pitch, etc)
                sub_data = {k: v for k, v in content.items() if k != "count"}
                sub_win = self._create_submenu(sub_data, level + 1, label)
                item_info = {'level': level, 'h': h, 's': sub_win, 'c': canvas}
                def on_e(e, d=item_info, w=current_win):
                    self.cancel_hide()
                    self._show_submenu(d, w)
                canvas.tag_bind(h, "<Enter>", on_e)
                canvas.tag_bind(t, "<Enter>", on_e)
                self.menu_items.append(item_info)
            else:
                # Absolute Final Point
                final_text = content
                def on_ent(e, h_id=h, c=canvas):
                    self.cancel_hide()
                    for item in self.menu_items:
                        if item['level'] >= level: item['s'].attributes("-alpha", 0.0)
                    c.itemconfig(h_id, fill=COLOR_HOVER_BG)
                def on_lv(e, h_id=h, c=canvas): c.itemconfig(h_id, fill=COLOR_BG)
                
                canvas.tag_bind(h, "<Enter>", on_ent)
                canvas.tag_bind(t, "<Enter>", on_ent)
                canvas.tag_bind(h, "<Leave>", on_lv)
                canvas.tag_bind(t, "<Leave>", on_lv)
                
                tip = Tooltip(canvas, t)
                if final_text == "__DATETIME__":
                    tip.msg = "Click to type current: " + datetime.now().strftime("%d %b, %I:%M %p")
                else:
                    tip.msg = final_text
                
                def on_click_action(e, txt=final_text, l=label, c=canvas):
                    self._ripple(c, e.x, e.y, COLOR_COUNT)
                    self.select_msg(txt, l)
                    
                canvas.tag_bind(h, "<Button-1>", on_click_action)
                canvas.tag_bind(t, "<Button-1>", on_click_action)

    def _create_submenu(self, data, level, parent_label):
        if not isinstance(data, dict): return None 
        
        valid_items = {k: v for k, v in data.items() if k != "count"}
        count = len(valid_items)
        sw, sh = 220, (count * 40) + 20
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True, "-alpha", 0.0)
        win.config(bg="black")
        win.wm_attributes("-transparentcolor", "black")
        self.all_submenus.append(win)
        
        can = tk.Canvas(win, width=sw, height=sh, bg=M_BG, highlightthickness=0)
        can.pack()
        self.draw_pill(2, 2, sw-2, sh-2, 12, fill=M_BG, outline=M_BORDER, canvas=can)
        can.bind("<Enter>", lambda e: self.cancel_hide())
        can.bind("<Leave>", self.hide_menu_delayed)

        for i, (name, content) in enumerate(valid_items.items()):
            self._add_menu_item(can, name, content, i, level, win)
            
        return win

    def _show_submenu(self, data, parent_win):
        for item in self.menu_items:
            if item['level'] >= data['level']:
                item['c'].itemconfig(item['h'], fill=COLOR_BG)
                if item['s'] != data['s']:
                    try: item['s'].attributes("-alpha", 0.0)
                    except: pass
        
        data['c'].itemconfig(data['h'], fill=COLOR_HOVER_BG)
        data['s'].update_idletasks()
        mw, mh = data['s'].winfo_reqwidth(), data['s'].winfo_reqheight()
        parent_win.update_idletasks()
        px, pw = parent_win.winfo_rootx(), parent_win.winfo_width()
        bbox = data['c'].bbox(data['h'])
        py = parent_win.winfo_rooty() + bbox[1]
        
        screen_h = self.root.winfo_screenheight()
        if py + mh > screen_h - 50: py = max(10, screen_h - mh - 50)
        screen_w = self.root.winfo_screenwidth()
        fx = px + pw - 5
        if fx + mw > screen_w: fx = px - mw + 5
            
        data['s'].geometry(f"+{int(fx)}+{int(py)}")
        data['s'].attributes("-alpha", 1.0)

    def select_msg(self, text, item_label=None):
        """Final message selection, count increment, and typing trigger."""
        if text == "__DATETIME__":
            text = datetime.now().strftime("%B %d, %Y %I:%M %p")
            item_label = None # Skip count update
            varied_text = text
        else:
            varied_text = ai_variate(text) if random.random() < 0.5 else text
        
        pyperclip.copy(varied_text)
        
        # Increment Count (Search recursively for the category/item name)
        def update_count(d):
            if isinstance(d, dict):
                for k, v in d.items():
                    if k == item_label and isinstance(v, dict):
                        v['count'] = v.get('count', 0) + 1
                        return True
                    if update_count(v): return True
            return False
        
        if item_label:
            update_count(MESSAGES)
            save_messages()
            # Note: UI refresh on count happens on next menu open since labels are dynamic

        # Update History
        global HISTORY
        if text in HISTORY:
            HISTORY.remove(text)
        HISTORY.insert(0, text)
        HISTORY = HISTORY[:40]
        save_history(HISTORY)

        self.menu_win.attributes("-alpha", 0.0)
        for s in self.all_submenus:
            try: s.attributes("-alpha", 0.0)
            except: pass
        
        # DESTROY and REBUILD the main menu to reflect new history
        self.menu_bg.destroy()
        self.setup_menu()

        start_typing_thread(self.update_ui, varied_text)

    def show_menu(self, event=None):
        self.cancel_hide()
        self.menu_win.update_idletasks()
        mw = self.menu_win.winfo_reqwidth()
        mh = self.menu_win.winfo_reqheight()
        bx = int(self.x - (mw // 2) + (GUI_WIDTH // 2) + 10)
        by = int(max(10, self.y - mh - 15))
        self.menu_win.geometry(f"+{bx}+{by}")
        self.menu_win.attributes("-alpha", 1.0)

    def hide_menu_delayed(self, event=None):
        def hide():
            self.menu_win.attributes("-alpha", 0.0)
            for s in self.all_submenus:
                try: s.attributes("-alpha", 0.0)
                except: pass
        self.hide_job = self.root.after(500, hide) 

    def cancel_hide(self):
        """Safely stops the hide timer."""
        if self.hide_job is not None:
            try:
                self.root.after_cancel(self.hide_job)
            except:
                pass
            self.hide_job = None

    def on_ball_click(self):
        start_typing_thread(self.update_ui)

    def update_ui(self, color):
        self.root.after(0, lambda: self.canvas.itemconfig(self.ball, fill=color))

    def animate(self):
        """Premium animation loop for pulsing and typing indicator."""
        self.pulse_val += 0.1
        anim_type = T.get("anim", "pulse")
        
        # Theme Specific Animation
        if anim_type == "neon_glow":
            glow_intensity = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(self.pulse_val * 4))
            # Simulating glow by changing border color intensity
            colors = ["#004444", "#008888", "#00aaaa", "#00f2ff"]
            idx = int(glow_intensity * (len(colors) - 1))
            self.canvas.itemconfig(self.ball, outline=colors[idx])
            
        elif anim_type == "liquid_pulse":
            alpha = 0.8 + 0.15 * math.sin(self.pulse_val * 2)
            self.root.attributes("-alpha", alpha)
            # Subtle rotation effect (diamond/circle doesn't rotate well without coords, so we use shift)
            if math.sin(self.pulse_val) > 0.9:
                self.canvas.itemconfig(self.ball, width=2)
            else:
                self.canvas.itemconfig(self.ball, width=1)
                
        elif anim_type == "glitch":
            if random.random() < 0.08:
                dx, dy = random.randint(-2, 2), random.randint(-2, 2)
                self.canvas.move(self.ball, dx, dy)
                self.root.after(40, lambda: self.canvas.move(self.ball, -dx, -dy))
                if random.random() < 0.5:
                    self.canvas.itemconfig(self.ball, outline="#ff00ff" if random.random() > 0.5 else "#00ffff")

        # Default Pulse
        if anim_type == "pulse":
            alpha = 0.75 + 0.15 * math.sin(self.pulse_val)
            self.root.attributes("-alpha", alpha)
        
        # Typing Indicator Wave dots
        self.canvas.delete("wave_dots")
        if is_active:
            # 3 Dots performing a sine wave
            for i in range(3):
                # Sine wave offset for each dot to create 'flow'
                wave_offset = (self.pulse_val * 2) + (i * 1.2)
                dy = math.sin(wave_offset) * 3  # Up/Down 3px
                
                # Target positions inside the small pill
                x = (GUI_WIDTH // 2) + self.pad//2 - 10 + (i * 10)
                y = (GUI_HEIGHT // 2) + self.pad//2 + dy
                
                self.canvas.create_oval(x-2, y-2, x+2, y+2, 
                                       fill=COLOR_TEXT, outline="", tags="wave_dots")
        
        self.root.after(30, self.animate)

    def draw_theme_shape(self, x1, y1, x2, y2, r, canvas=None, **kwargs):
        c = canvas if canvas else self.canvas
        shape = T.get("shape", "pill")
        
        if shape == "pill":
            points = [x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2, x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1]
            return c.create_polygon(points, **kwargs, smooth=True)
        elif shape == "square":
            return c.create_rectangle(x1, y1, x2, y2, **kwargs)
        elif shape == "circle":
            return c.create_oval(x1, y1, x2, y2, **kwargs)
        elif shape == "diamond":
            mx, my = (x1+x2)/2, (y1+y2)/2
            points = [mx, y1, x2, my, mx, y2, x1, my]
            return c.create_polygon(points, **kwargs)
        
        return self.draw_pill(x1, y1, x2, y2, r, canvas, **kwargs)

    def draw_pill(self, x1, y1, x2, y2, r, canvas=None, **kwargs):
        c = canvas if canvas else self.canvas
        points = [x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2, x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1]
        return c.create_polygon(points, **kwargs, smooth=True)

    def run(self, hotkey_thread_fn):
        threading.Thread(target=hotkey_thread_fn, args=(self.update_ui,), daemon=True).start()
        self.root.mainloop()

# ==========================================
# ⌨️ LISTENERS
# ==========================================
def hotkey_listener(update_ui_cb):
    with keyboard.GlobalHotKeys({
        HOTKEY: lambda: start_typing_thread(update_ui_cb),
        STOP_HOTKEY: lambda: os._exit(0)
    }) as h:
        h.join()

if __name__ == "__main__":
    app = FloatingTrigger()
    app.run(hotkey_listener)


